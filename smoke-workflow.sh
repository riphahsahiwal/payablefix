#!/usr/bin/env bash
# Live end-to-end workflow smoke test (Priority 3).
# API: http://127.0.0.1:8901 (uvicorn, DATABASE_URL=ap_invoice_dev)
set -u
BASE=http://127.0.0.1:8901/api/v1
SAMPLES=~/workspace/ap-invoice-exception-agent/eval/datasets/samples

login() { curl -s -X POST "$BASE/auth/login" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$1\",\"password\":\"demo1234\"}" | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])"; }

CLERK=$(login clerk@demo.test)
APPROVER=$(login approver@demo.test)
echo "== login: clerk + approver tokens obtained =="

echo "== 1. upload sample-03.pdf (clean PDF, vendor Alpha Steel Ltd, PO-2026-7158) as clerk =="
UPLOAD=$(curl -s -w '\n%{http_code}' -X POST "$BASE/invoices" \
  -H "Authorization: Bearer $CLERK" -F "file=@$SAMPLES/sample-03.pdf;type=application/pdf")
echo "$UPLOAD" | head -c 600; echo
INV=$(echo "$UPLOAD" | head -n1 | python3 -c "import sys,json;print(json.load(sys.stdin)['id'])")
echo "invoice id: $INV"

echo "== 2. detail after upload (extraction + match) =="
curl -s "$BASE/invoices/$INV" -H "Authorization: Bearer $CLERK" | python3 -m json.tool | head -60

echo "== 3. PATCH to seeded PO-2026-0001, clean line RB-100 x10 @ 1000 =="
curl -s -X PATCH "$BASE/invoices/$INV/fields" -H "Authorization: Bearer $CLERK" -H 'Content-Type: application/json' \
  -d '{"invoice_number":"AS-5687","po_number":"PO-2026-0001","currency":"PKR","subtotal":"10000.0000","tax_total":"1800.0000","total":"11800.0000","lines":[{"line_no":1,"sku":"RB-100","qty":"10","unit_price":"1000","amount":"10000.0000"}]}' \
  | python3 -c "import sys,json;d=json.load(sys.stdin);print('status:',d['status'],'| match:',d['match']['outcome'],'| findings:',d['match']['findings'])"

echo "== 4. PATCH price to 1150 (above contract 1000) -> rematch =="
curl -s -X PATCH "$BASE/invoices/$INV/fields" -H "Authorization: Bearer $CLERK" -H 'Content-Type: application/json' \
  -d '{"subtotal":"11500.0000","tax_total":"2070.0000","total":"13570.0000","lines":[{"line_no":1,"sku":"RB-100","qty":"10","unit_price":"1150","amount":"11500.0000"}]}' \
  | python3 -c "import sys,json;d=json.load(sys.stdin);print('status:',d['status'],'| match:',d['match']['outcome'],'| findings:',[f['reason_code'] for f in d['match']['findings']])"

echo "== 5. exception detail (evidence + LangGraph explanation) =="
EXC=$(curl -s "$BASE/exceptions?invoice_id=$INV" -H "Authorization: Bearer $CLERK" | python3 -c "import sys,json;items=json.load(sys.stdin)['items'];print(next(e['id'] for e in items if e['reason_code']=='PRICE_ABOVE_CONTRACT'))")
curl -s "$BASE/exceptions/$EXC" -H "Authorization: Bearer $CLERK" | python3 -m json.tool

echo "== 6a. SoD: uploader (clerk) tries to decide -> expect 403 =="
curl -s -o /dev/null -w '%{http_code}\n' -X POST "$BASE/exceptions/$EXC/decision" \
  -H "Authorization: Bearer $CLERK" -H 'Content-Type: application/json' -H 'Idempotency-Key: dec-clerk-1' \
  -d '{"decision":"approve","reason":"self approve"}'

echo "== 6b. approver approves ALL open exceptions for the invoice =="
for E in $(curl -s "$BASE/invoices/$INV" -H "Authorization: Bearer $APPROVER" | python3 -c "import sys,json;print(' '.join(e['id'] for e in json.load(sys.stdin)['exceptions'] if e['status']=='open'))"); do
  curl -s -X POST "$BASE/exceptions/$E/decision" \
    -H "Authorization: Bearer $APPROVER" -H 'Content-Type: application/json' -H "Idempotency-Key: dec-appr-$E" \
    -d '{"decision":"approve","reason":"Credit note agreed with vendor."}' | python3 -c "import sys,json;d=json.load(sys.stdin);print('approved',d['exception_id'][:8],'audit_event',d['audit_event_id'])"
done
curl -s "$BASE/invoices/$INV" -H "Authorization: Bearer $APPROVER" | python3 -c "import sys,json;print('invoice status after approvals:',json.load(sys.stdin)['status'])"

echo "== 7. ERP draft post (idempotent replay) =="
curl -s -X POST "$BASE/invoices/$INV/post" -H "Authorization: Bearer $APPROVER" -H 'Idempotency-Key: post-1' | python3 -m json.tool
curl -s -X POST "$BASE/invoices/$INV/post" -H "Authorization: Bearer $APPROVER" -H 'Idempotency-Key: post-1' | python3 -c "import sys,json;d=json.load(sys.stdin);print('replay:',d)"

echo "== 8. audit verify =="
curl -s -X POST "$BASE/audit/verify" -H "Authorization: Bearer $APPROVER" | python3 -m json.tool
