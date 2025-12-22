# devmcp/server.py
import os
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import httpx

from devmcp.main import mcp_server

app = FastAPI()

# Mount MCP server HTTP
app.mount("/mcp", mcp_server.http_app(transport="http"))

# Templates directory (absolute)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

@app.get("/chat", response_class=HTMLResponse)
async def chat_ui(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request, "response": None})

from fastapi import Form, Request

@app.post("/chat", response_class=HTMLResponse)
async def chat_submit(request: Request):
    form = await request.form()
    message = form.get("message", "").strip()  # <-- ✅ default to empty string if None

    if not message:
        return templates.TemplateResponse(
            "chat.html",
            {"request": request, "message": "", "response": "⚠️ No input provided."},
        )

    response = await mcp_server.run_prompt(message)

    return templates.TemplateResponse(
        "chat.html",
        {"request": request, "message": message, "response": response.completion},
    )


@app.get("/debug-ping")
async def debug_ping():
    return {"message": "server is alive!"}
