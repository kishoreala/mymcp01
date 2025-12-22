from fastmcp import Context
from pydantic import Field
import logging

from devmcp.utils.state_store import (
    set_value,
    get_value,
    sync_ctx_from_file,
    sync_ctx_to_file,
)

logger = logging.getLogger(__name__)

def register_config_tools(mcp_server):
    # -------------------------
    # Tool: Set team name
    # -------------------------
    @mcp_server.tool(
        name="set-team-name",
        description="Stores the user's team name for config generation."
    )
    async def set_team(ctx: Context, team: str = Field(..., description="Team name")):
        print("🔍 set-team-name called with team:", team)

        sync_ctx_from_file(ctx)
        print("🔍 Context loaded from file (before write):", dict(ctx.state))

        ctx.state["team"] = team
        print("🔍 Context after update:", dict(ctx.state))

        sync_ctx_to_file(ctx)
        print("💾 sync_ctx_to_file was called.")

        return {"message": f"✅ Team '{team}' saved."}

    # -------------------------
    # Tool: Get team name
    # -------------------------
    @mcp_server.tool(
        name="get-team-name",
        description="Retrieves the current team name."
    )
    async def get_team_name(ctx: Context):
        sync_ctx_from_file(ctx)
        team = ctx.state.get("team", "Not set")
        return {"team": team}

    # -------------------------
    # Tool: Set environment
    # -------------------------
    @mcp_server.tool(
        name="set-env",
        description="Stores the target environment for the app."
    )
    async def set_env(ctx: Context, env: str = Field(..., description="Environment name")):
        print("🔍 set-env called with env:", env)

        sync_ctx_from_file(ctx)
        ctx.state["env"] = env
        sync_ctx_to_file(ctx)

        return {"message": f"🌍 Environment set to '{env}'."}

    # -------------------------
    # Tool: Set region
    # -------------------------
    @mcp_server.tool(
        name="set-region",
        description="Stores AWS region info."
    )
    async def set_region(ctx: Context, region: str = Field(..., description="AWS Region")):
        print("🔍 set-region called with region:", region)

        sync_ctx_from_file(ctx)
        ctx.state["region"] = region
        sync_ctx_to_file(ctx)

        return {"message": f"📍 Region '{region}' stored."}

    # -------------------------
    # Tool: Generate config summary
    # -------------------------
    @mcp_server.tool(
        name="generate-config-summary",
        description="Summarizes all stored deployment config values."
    )
    async def generate_config(ctx: Context):
        sync_ctx_from_file(ctx)

        team = ctx.state.get("team", "Not set")
        env = ctx.state.get("env", "Not set")
        region = ctx.state.get("region", "Not set")

        summary = (
            f"🛠️ Deployment Config:\n"
            f"- 👥 Team: {team}\n"
            f"- 🌍 Environment: {env}\n"
            f"- 📍 Region: {region}"
        )

        return {"summary": summary}
    @mcp_server.tool(name="debug-print", description="Debug trigger")
    async def debug_print(ctx: Context):
        print("🛠️ debug-print tool executed!")
        return {"msg": "debug tool ran"}