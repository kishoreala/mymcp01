from fastmcp import Context
from pydantic import Field

def register_dev_tools(mcp_server):
    @mcp_server.tool(
        name="set-temp-state",
        description="Stores a temporary value in the session context."
    )
    async def set_state(ctx: Context, key: str = Field(...), value: str = Field(...)):
        ctx.state[key] = value
        return {"status": f"Saved key '{key}' with value '{value}'"}

    @mcp_server.tool(
        name="get-temp-state",
        description="Retrieves a value from session context."
    )
    async def get_state(ctx: Context, key: str = Field(...)):
        val = ctx.state.get(key, "Not set")
        return {"value": val}
    
    
    @mcp_server.tool(
        name="show-context",
        description="Displays contents of the MCP Context object"
    )
    async def show_context(ctx: Context) -> dict:
        return {
            "input_messages": [msg.dict() for msg in ctx.input_messages],
            "state": ctx.state,
            "has_fastmcp": bool(ctx.fastmcp)
        }

