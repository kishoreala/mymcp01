from fastmcp import FastMCP

from devmcp.tools.llm_tools import register_llm_tools
from devmcp.tools.pdf_tools import register_pdf_tools
from devmcp.tools.dev_tools import register_dev_tools
from devmcp.tools.config_tools import register_config_tools
from devmcp.tools.doc_search_tools import register_doc_search_tools
from devmcp.tools.rag_tools import register_rag_tools
from devmcp.tools.real_rag_tools import register_real_rag_tools

# 🧠 Create MCP server (tool registry only)
mcp_server = FastMCP(
    name="DevOps Assistant MCP",
    instructions="Internal DevOps helper with intelligent document search and Q&A capabilities",
    version="0.2.0",  # Updated version with RAG
)

# 🔌 Register all tools
register_dev_tools(mcp_server)
register_config_tools(mcp_server)
register_llm_tools(mcp_server)
register_pdf_tools(mcp_server)

# 🆕 NEW: Document Search & RAG
register_doc_search_tools(mcp_server)
register_rag_tools(mcp_server)
register_real_rag_tools(mcp_server)


def get_all_registered_tools():
    """Collect all tools from all modules"""
    tools = []
    
    # Import tool lists from each module that tracks them
    try:
        from devmcp.tools.doc_search_tools import REGISTERED_TOOLS as doc_tools
        tools.extend(doc_tools)
    except (ImportError, AttributeError):
        pass
    
    try:
        from devmcp.tools.rag_tools import REGISTERED_TOOLS as rag_tools
        tools.extend(rag_tools)
    except (ImportError, AttributeError):
        pass
    
    try:
        from devmcp.tools.real_rag_tools import REGISTERED_TOOLS as real_rag_tools
        tools.extend(real_rag_tools)
    except (ImportError, AttributeError):
        pass
    
    # Add other tool categories
    tools.extend([
        {"name": "set-team-name", "description": "Store team name"},
        {"name": "get-team-name", "description": "Retrieve team name"},
        {"name": "set-env", "description": "Store environment"},
        {"name": "set-region", "description": "Store AWS region"},
        {"name": "generate-config-summary", "description": "Show all config"},
        {"name": "claude-prompt-only", "description": "Send prompt to Claude"},
        {"name": "extract-pdf", "description": "Extract text from PDF"},
        {"name": "set-temp-state", "description": "Store temporary value"},
        {"name": "get-temp-state", "description": "Retrieve temporary value"},
        {"name": "show-context", "description": "Display MCP context"},
    ])
    
    return tools

# ⚠️ IMPORTANT
# Do NOT call mcp_server.run()
# This file only DEFINES tools.
# Execution happens elsewhere (FastAPI / router).
# ⚠️ IMPORTANT
# Do NOT call mcp_server.run()
# This file only DEFINES tools.
# Execution happens elsewhere (FastAPI / router).
