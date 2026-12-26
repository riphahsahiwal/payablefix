"""Bounded, read-only downloads for the isolated synthetic workspace."""

from html import escape
from io import BytesIO
from threading import Lock
from zipfile import ZIP_DEFLATED, ZipFile

from ap_invoice.domain.accounting import Tables
from ap_invoice.domain.research import Invalid

_PDF_LOCK = Lock()
_SHEET = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PKG = "http://schemas.openxmlformats.org/package/2006/relationships"


def _workbook(title: str, grid: list[list[str]]) -> bytes:
    # Explicit inline strings preserve exact amounts and IDs, and never execute a formula.
    stream = BytesIO()
    with ZipFile(stream, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr(
            "[Content_Types].xml",
            """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
          <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
          <Default Extension="xml" ContentType="application/xml"/>
          <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
          <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
        </Types>""",
        )
        for name, kind, target in [
            ("_rels/.rels", "officeDocument", "xl/workbook.xml"),
            ("xl/_rels/workbook.xml.rels", "worksheet", "worksheets/sheet1.xml"),
        ]:
            archive.writestr(
                name,
                f'<Relationships xmlns="{_PKG}"><Relationship Id="rId1" Type="{_REL}/{kind}" Target="{target}"/></Relationships>',
            )
        archive.writestr(
            "xl/workbook.xml",
            f'<workbook xmlns="{_SHEET}" xmlns:r="{_REL}"><sheets><sheet name="{escape(title)}" sheetId="1" r:id="rId1"/></sheets></workbook>',
        )
        sheet = [
            f'<worksheet xmlns="{_SHEET}"><sheetViews><sheetView workbookViewId="0"><pane ySplit="2" topLeftCell="A3" state="frozen"/></sheetView></sheetViews><cols><col min="1" max="20" width="26" customWidth="1"/></cols><sheetData>'
        ]
        for index, row in enumerate(grid, 1):
            sheet.append(f'<row r="{index}">')
            for i, v in enumerate(row):
                safe = escape(v.replace("_x", "_x005F_x"))
                sheet.append(
                    f'<c r="{chr(65 + i)}{index}" t="inlineStr"><is><t xml:space="preserve">{safe}</t></is></c>'
                )
            sheet.append("</row>")
        sheet.append("</sheetData></worksheet>")
        archive.writestr("xl/worksheets/sheet1.xml", "".join(sheet))
    return stream.getvalue()


def _pdf(title: str, grid: list[list[str]]) -> bytes:
    import pymupdf

    with _PDF_LOCK, pymupdf.open() as doc:  # type: ignore[no-untyped-call]
        headers = grid[1]
        rows = grid[2:] or [["No records"]]
        for i, row in enumerate(rows):
            if i % 3 == 0:
                page = doc.new_page(width=595, height=842)
                page.insert_text(
                    (30, 36),
                    "PAYABLEFIX    /    SYNTHETIC REVIEW",
                    fontsize=10,
                    color=(0.02, 0.32, 0.31),
                )
                page.insert_text((30, 64), title, fontsize=20)
                page.insert_text(
                    (30, 84),
                    grid[0][1] + "   /   No financial action   /   Page " + str(i // 3 + 1),
                    fontsize=10,
                )
            top = 103 + (i % 3) * 235
            fields = "".join(
                f"<tr><td><b>{escape(k)}</b></td><td>{escape(v)}</td></tr>"
                for k, v in zip(headers, row, strict=True)
            )
            rect = pymupdf.Rect(30, top, 565, top + 226)  # type: ignore[no-untyped-call]
            page.draw_rect(rect, fill=(0.95, 0.97, 0.98), color=None)
            spare, _ = page.insert_htmlbox(
                rect,
                f"<table>{fields}</table>",
                css="body{font:10pt sans-serif;color:#132b33;margin:7pt}table{width:100%;border-spacing:1pt}td:first-child{width:32%;color:#185958}",
            )
            if spare < 0:
                raise Invalid("Report layout exceeded the page limit. Use Excel.")
        return bytes(doc.tobytes(garbage=3, deflate=True))


def export(kind: str, key: str, cutoff: str, reports: Tables) -> bytes:
    if key not in reports or kind not in ("xlsx", "pdf"):
        raise Invalid("Select an available report and PDF or Excel.")
    title = key.replace("_", " ").title()
    records = reports[key]
    headings = list(records[0]) if records else ["Report"]
    grid = [
        [title, cutoff, "Synthetic review only"],
        headings,
        *[[r[k] for k in headings] for r in records],
    ]
    return _workbook(title, grid) if kind == "xlsx" else _pdf(title, grid)
