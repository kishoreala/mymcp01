from fastmcp import Context
from pydantic import Field
from mcp.types import ToolAnnotations
import logging
import boto3, json

logger = logging.getLogger(__name__)

def register_llm_tools(mcp_server):
    @mcp_server.tool(
        name="claude-prompt-only",
        description="Send a free-form prompt to Claude and get a response.",
        annotations=ToolAnnotations(title="Claude Prompt")
    )
    async def claude_prompt_only(
        ctx: Context,
        user_prompt: str = Field(description="Your prompt for Claude")
    ) -> dict:
        bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "messages": [{"role": "user", "content": user_prompt}],
            "max_tokens": 2000
        }

        logger.info("📤 Sending user prompt to Claude...")
        response = bedrock.invoke_model(
            modelId="anthropic.claude-3-5-sonnet-20240620-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body)
        )

        result = json.loads(response["body"].read())
        summary_text = result["content"][0]["text"]
        return {"summary": summary_text}
# 🔁 Helper used by FastAPI route directly
async def run_claude_prompt(user_prompt: str) -> str:
    bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "messages": [{"role": "user", "content": user_prompt}],
        "max_tokens": 2000
    }

    logger.info("📤 [FastAPI] Sending prompt to Claude...")
    response = bedrock.invoke_model(
        modelId="anthropic.claude-3-5-sonnet-20240620-v1:0",
        contentType="application/json",
        accept="application/json",
        body=json.dumps(body)
    )

    result = json.loads(response["body"].read())
    return result["content"][0]["text"]
