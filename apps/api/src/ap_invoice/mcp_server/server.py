"""Product MCP server ``ap-agent-mcp`` — six read-only tools (API.md §10).

Transport: stdio. Run with::

    PYTHONPATH=src uv run python -m ap_invoice.mcp_server.server

Notes:

- The installed SDK is ``mcp`` 2.3.0, in which ``FastMCP`` was renamed
  to ``MCPServer`` (``mcp.server.mcpserver``). This module uses the
  ``MCPServer`` name; behaviour (stdio transport, ``@server.tool()``)
  is the same as the FastMCP described in the contract.
- All logging goes to stderr: stdout is the MCP channel.
- Tools are thin wrappers over ``store.py`` (read-only queries + one
  audit row per call). No write tools exist in this server.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

from mcp.server.mcpserver import MCPServer

from ap_invoice.mcp_server import store

logging.basicConfig(stream=sys.stderr, level=logging.INFO)
logger = logging.getLogger("ap-agent-mcp")

server = MCPServer(
    name="ap-agent-mcp",
    instructions=(
        "Read-only access to AP Invoice Exception Agent data. "
        "Every call is tenant-scoped and audited. No write tools exist."
    ),
)


@server.tool()
async def get_invoice(invoice_id: str) -> dict[str, Any]:
    """Get an invoice: extracted fields, lines, match result, exceptions."""
    return store.get_invoice_data(invoice_id)


@server.tool()
async def get_purchase_order(po_number: str) -> dict[str, Any]:
    """Get a purchase order and its lines by PO number."""
    return store.get_purchase_order_data(po_number)


@server.tool()
async def get_goods_receipts(po_number: str) -> dict[str, Any]:
    """Get goods receipts (GRNs) and received lines for a purchase order."""
    return store.get_goods_receipts_data(po_number)


@server.tool()
async def get_contract_price(vendor_id: str, sku: str, on_date: str) -> dict[str, Any]:
    """Get the agreed contract price for a vendor + SKU valid on a date (YYYY-MM-DD)."""
    return store.get_contract_price_data(vendor_id, sku, on_date)


@server.tool()
async def check_duplicate(vendor_id: str, invoice_number: str, total: str) -> dict[str, Any]:
    """Find candidate duplicate invoices for a vendor + invoice number + total."""
    return store.check_duplicate_data(vendor_id, invoice_number, total)


@server.tool()
async def get_exception_evidence(exception_id: str) -> dict[str, Any]:
    """Get the evidence bundle for one exception (row + invoice summary)."""
    return store.get_exception_evidence_data(exception_id)


def main() -> None:
    """Serve the MCP server over stdio."""
    logger.info("ap-agent-mcp starting (stdio transport)")
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
