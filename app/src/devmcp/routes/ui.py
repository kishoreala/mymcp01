from fastapi import Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path

from devmcp.tools.llm_tools import run_claude_prompt

 #Automatically resolve absolute path
TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

def setup_ui_routes(app, mcp_server):
    @app.get("/chat", response_class=HTMLResponse)
    async def chat_form(request: Request):
        return templates.TemplateResponse("chat.html", {"request": request, "response": None})

    @app.post("/chat", response_class=HTMLResponse)
    async def chat_submit(request: Request, user_prompt: str = Form(...)):
        response_text = await run_claude_prompt(user_prompt)
        return templates.TemplateResponse("chat.html", {
            "request": request,
            "response": response_text,
            "user_prompt": user_prompt
        })
