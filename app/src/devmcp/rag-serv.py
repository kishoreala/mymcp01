# ============= NEW: Setup templates for RAG web UI =============
TEMPLATES_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "rag", "templates"
)
templates = Jinja2Templates(directory=TEMPLATES_DIR)
# ================================================================

# ============= NEW: RAG Web UI Endpoints =============
@telemetry_span
@app.get("/chat", response_class=HTMLResponse)
async def chat_ui(request: Request):
    """Display the RAG chat interface"""
    return templates.TemplateResponse("chat.html", {"request": request, "response": None})

@telemetry_span
@app.post("/chat", response_class=HTMLResponse)
async def chat_submit(request: Request):
    """Handle chat submissions using Bedrock Knowledge Base RAG"""
    form = await request.form()
    message = form.get("message", "").strip()

    if not message:
        return templates.TemplateResponse(
            "chat.html",
            {"request": request, "message": "", "response": {"answer": "⚠️ Please enter a question."}},
        )

    logger.info(f"🔍 User question: {message}")

    try:
        # Call RAG system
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

@telemetry_span
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0.0-rag"}

