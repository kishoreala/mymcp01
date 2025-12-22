from fastmcp import Context
from pydantic import Field
from mcp.types import ToolAnnotations
import fitz  # PyMuPDF

def register_pdf_tools(mcp_server):
    @mcp_server.tool(
        name="extract-pdf",
        description="Extracts text from a local PDF file.",
        annotations=ToolAnnotations(title="Extract PDF"),
        enabled=True
    )
    async def extract_pdf(
        ctx: Context,
        file_path: str = Field(description="Path to the PDF file")
    ) -> dict:
        doc = fitz.open(file_path)
        text = "".join(page.get_text() for page in doc)
        doc.close()
        return {"text": text[:1000]}
