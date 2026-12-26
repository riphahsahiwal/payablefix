from io import BytesIO
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pymupdf
import pytest

from ap_invoice.domain.accounting import review, sample
from ap_invoice.domain.research import Invalid
from ap_invoice.services.report_files import export


def test_pdf_pages():
    files = sample()
    files["sales"] = (
        files["sales"].splitlines()[0]
        + "\n"
        + "\n".join(
            f"S{i},C1,PKR,K,2026-12-31,250,yes,gross,D{i}:60,R{i}:5,I{i}:40" for i in range(20)
        )
    )
    content = export("pdf", "billing", "2026-12-21", review("2026-12-21", files))
    with pymupdf.open(stream=content, filetype="pdf") as pdf:
        assert len(pdf) > 1
        text = " ".join(p.get_text() for p in pdf)
        assert "3750.00" in text and "S19" in text and "2026-12-21" in text
        assert all(not page.get_links() for page in pdf)


def test_xlsx_is_text_and_preserves_originals():
    tables = review("2026-12-21", sample())
    tables["language"][0]["Label"] = '=HYPERLINK("unsafe") & <tag>'
    content = export("xlsx", "language", "2026-12-21", tables)
    with ZipFile(BytesIO(content)) as z:
        assert z.testzip() is None
        for n in z.namelist():
            root = ET.fromstring(z.read(n))
            assert not root.findall(".//{*}f")
            assert b'TargetMode="External"' not in z.read(n)
        raw = z.read("xl/worksheets/sheet1.xml").decode()
        assert "۱۲٬۳۴۵٫۶۷" in raw and "&lt;tag&gt;" in raw and 't="inlineStr"' in raw


def test_empty_and_bad_reports():
    assert export("pdf", "cash", "2026-12-21", {"cash": []}).startswith(b"%PDF")
    for file, key in [("csv", "cash"), ("xlsx", "other")]:
        with pytest.raises(Invalid):
            export(file, key, "2026-12-21", {"cash": []})
