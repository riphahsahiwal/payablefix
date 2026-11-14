"""Product MCP server package (``ap-agent-mcp``).

Importing this package must stay side-effect free: ``server.py`` is the
entry point (``python -m ap_invoice.mcp_server.server``) and importing
it here would load the module twice under ``-m``.
"""
