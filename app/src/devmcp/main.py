from fastmcp import FastMCP

from devmcp.tools.llm_tools import register_llm_tools
from devmcp.tools.pdf_tools import register_pdf_tools
from devmcp.tools.dev_tools import register_dev_tools
from devmcp.tools.config_tools import register_config_tools

# 🧠 Create MCP server (tool registry only)
mcp_server = FastMCP(
    name="DevOps Assistant MCP",
    instructions="Internal DevOps helper",
    version="0.1.0",
)

# 🔌 Register all tools
register_dev_tools(mcp_server)
register_llm_tools(mcp_server)
register_pdf_tools(mcp_server)
register_config_tools(mcp_server)

# ⚠️ IMPORTANT
# Do NOT call mcp_server.run()
# This file only DEFINES tools.
# Execution happens elsewhere (FastAPI / router).
