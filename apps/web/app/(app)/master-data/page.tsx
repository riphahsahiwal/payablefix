"use client";

import { useQuery } from "@tanstack/react-query";
import { useState } from "react";

import {
  ApiError,
  formatMoney,
  listContracts,
  listGoodsReceipts,
  listPurchaseOrders,
  listVendors,
} from "../../../lib/api";
import { EmptyState } from "../../../components/EmptyState";
import { LoadingSkeleton } from "../../../components/LoadingSkeleton";
import { PageHeader } from "../../../components/PageHeader";

type Tab = "vendors" | "pos" | "grns" | "contracts";

/** Master data (DESIGN.md §6): read-only in MVP. Vendors, POs, GRNs,
 *  Contracts — the reference data the match engine checks against. */
export default function MasterDataPage() {
  const [tab, setTab] = useState<Tab>("vendors");

  return (
    <div>
      <PageHeader
        title="Master data"
        subtitle="Read-only reference data used by the match engine."
      />
      <div className="tabs" role="tablist" aria-label="Master data">
        {(
          [
            ["vendors", "Vendors"],
            ["pos", "Purchase orders"],
            ["grns", "Goods receipts"],
            ["contracts", "Contracts"],
          ] as [Tab, string][]
        ).map(([key, label]) => (
          <button key={key} role="tab" aria-selected={tab === key} onClick={() => setTab(key)}>
            {label}
          </button>
        ))}
      </div>
      {tab === "vendors" ? <VendorsTable /> : null}
      {tab === "pos" ? <PurchaseOrdersTable /> : null}
      {tab === "grns" ? <GoodsReceiptsTable /> : null}
      {tab === "contracts" ? <ContractsTable /> : null}
    </div>
  );
}

function ErrorBox({ error }: { error: unknown }) {
  return (
    <div className="error-box" role="alert">
      Data could not be loaded.
      {error instanceof ApiError && error.requestId ? ` Request ${error.requestId}.` : ""}
    </div>
  );
}

function VendorsTable() {
  const { data, isPending, isError, error } = useQuery({
    queryKey: ["vendors"],
    queryFn: listVendors,
  });
  if (isPending) return <LoadingSkeleton />;
  if (isError) return <ErrorBox error={error} />;
  if (data.items.length === 0) return <EmptyState message="No vendors recorded." />;
  return (
    <div className="table-wrap"><table>
      <thead>
        <tr>
          <th scope="col">Name</th>
          <th scope="col">Tax ID</th>
          <th scope="col">Currency</th>
        </tr>
      </thead>
      <tbody>
        {data.items.map((v) => (
          <tr key={v.id}>
            <td>{v.name}</td>
            <td className="mono">{v.tax_id ?? "—"}</td>
            <td>{v.currency ?? "—"}</td>
          </tr>
        ))}
      </tbody>
    </table></div>
  );
}

function PurchaseOrdersTable() {
  const { data, isPending, isError, error } = useQuery({
    queryKey: ["purchase-orders"],
    queryFn: listPurchaseOrders,
  });
  if (isPending) return <LoadingSkeleton />;
  if (isError) return <ErrorBox error={error} />;
  if (data.items.length === 0) return <EmptyState message="No purchase orders recorded." />;
  return (
    <div className="table-wrap"><table>
      <thead>
        <tr>
          <th scope="col">PO number</th>
          <th scope="col">Vendor</th>
          <th scope="col">Currency</th>
          <th scope="col">Status</th>
          <th scope="col">Total</th>
        </tr>
      </thead>
      <tbody>
        {data.items.map((po) => (
          <tr key={po.id}>
            <td className="mono">{po.po_number}</td>
            <td>{po.vendor_name ?? po.vendor_id ?? "—"}</td>
            <td>{po.currency ?? "—"}</td>
            <td>{po.status ?? "—"}</td>
            <td className="amount">{formatMoney(po.total, po.currency)}</td>
          </tr>
        ))}
      </tbody>
    </table></div>
  );
}

function GoodsReceiptsTable() {
  const { data, isPending, isError, error } = useQuery({
    queryKey: ["goods-receipts"],
    queryFn: listGoodsReceipts,
  });
  if (isPending) return <LoadingSkeleton />;
  if (isError) return <ErrorBox error={error} />;
  if (data.items.length === 0) return <EmptyState message="No goods receipts recorded." />;
  return (
    <div className="table-wrap"><table>
      <thead>
        <tr>
          <th scope="col">GRN</th>
          <th scope="col">PO</th>
          <th scope="col">Received</th>
          <th scope="col">Lines</th>
        </tr>
      </thead>
      <tbody>
        {data.items.map((grn) => (
          <tr key={grn.id}>
            <td className="mono">{grn.grn_number ?? grn.id}</td>
            <td className="mono">{grn.po_number ?? grn.po_id ?? "—"}</td>
            <td>{grn.received_date ?? "—"}</td>
            <td>{grn.lines?.length ?? "—"}</td>
          </tr>
        ))}
      </tbody>
    </table></div>
  );
}

function ContractsTable() {
  const { data, isPending, isError, error } = useQuery({
    queryKey: ["contracts"],
    queryFn: listContracts,
  });
  if (isPending) return <LoadingSkeleton />;
  if (isError) return <ErrorBox error={error} />;
  if (data.items.length === 0) return <EmptyState message="No contracts recorded." />;
  return (
    <div className="table-wrap"><table>
      <thead>
        <tr>
          <th scope="col">Contract</th>
          <th scope="col">Vendor</th>
          <th scope="col">Valid from</th>
          <th scope="col">Valid to</th>
          <th scope="col">Prices</th>
        </tr>
      </thead>
      <tbody>
        {data.items.map((c) => (
          <tr key={c.id}>
            <td className="mono">{c.contract_no ?? c.id}</td>
            <td>{c.vendor_name ?? c.vendor_id ?? "—"}</td>
            <td>{c.valid_from ?? "—"}</td>
            <td>{c.valid_to ?? "—"}</td>
            <td>{c.prices?.length ?? "—"}</td>
          </tr>
        ))}
      </tbody>
    </table></div>
  );
}
