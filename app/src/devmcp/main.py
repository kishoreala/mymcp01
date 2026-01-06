# devmcp/server.py
import os
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
# Use the RAG tool for intelligent answers with sources
from devmcp.tools.rag_tools import ask_with_docs_impl
from devmcp.tools.real_rag_tools import ask_with_kb_impl
import logging

from devmcp.main import mcp_server

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Mount MCP server (original way)
app.mount("/mcp", mcp_server.http_app(transport="streamable-http"))

# Templates directory (absolute)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

@app.get("/chat", response_class=HTMLResponse)
async def chat_ui(request: Request):
    """Display the chat interface"""
    return templates.TemplateResponse("chat.html", {"request": request, "response": None})

@app.post("/chat", response_class=HTMLResponse)
async def chat_submit(request: Request):
    """
    Handle chat submissions. Uses the RAG 'ask-with-docs' tool for intelligent Q&A.
    """
    form = await request.form()
    message = form.get("message", "").strip()

    if not message:
        return templates.TemplateResponse(
            "chat.html",
            {"request": request, "message": "", "response": {"answer": "⚠️ Please enter a question."}},
        )

    logger.info(f"🔍 User question: {message}")

    try:
        
        
        # Call the RAG function directly
        #response = await ask_with_docs_impl(message)
        response = await ask_with_kb_impl(message)
        
        logger.info(f"✅ RAG response: {response.get('confidence', 'unknown')} confidence")
        
    except Exception as e:
        logger.error(f"❌ Error processing question: {e}", exc_info=True)
        response = {
            "answer": f"Sorry, I encountered an error: {str(e)}",
            "sources": [],
            "confidence": "error"
        }

    return templates.TemplateResponse(
        "chat.html",
        {"request": request, "message": message, "response": response},
    )

@app.get("/debug-ping")
async def debug_ping():
    """Health check endpoint"""
    return {"message": "server is alive!", "version": "0.2.0-rag"}

@app.get("/debug-tools")
async def debug_tools():
    """List all registered MCP tools dynamically"""
    from devmcp.main import get_all_registered_tools
    
    tools = get_all_registered_tools()
    
    return {
        "status": "MCP server running",
        "version": "0.2.0-rag",
        "total_tools": len(tools),
        "tools": tools,
        "categories": {
            "rag": ["ask-with-docs", "quick-lookup"],
            "doc_search": ["search-docs", "list-available-docs", "get-full-doc"],
            "config": ["set-team-name", "get-team-name", "set-env", "set-region", "generate-config-summary"],
            "llm": ["claude-prompt-only"],
            "pdf": ["extract-pdf"],
            "dev": ["set-temp-state", "get-temp-state", "show-context"]
        }
    }
