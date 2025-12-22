import json
from pathlib import Path
from typing import Dict
import logging

logger = logging.getLogger(__name__)

# Save to: app/src/devmcp/app_data/state.json
STATE_FILE = Path(__file__).parent.parent / "app_data" / "state.json"
STATE_FILE.parent.mkdir(parents=True, exist_ok=True)

def load_state() -> Dict:
    if STATE_FILE.exists():
        with STATE_FILE.open("r") as f:
            data = json.load(f)
            logger.info(f"✅ Loaded state from file: {data}")
            return data
    logger.info("ℹ️ No existing state file found.")
    return {}

def save_state(state: Dict):
    with STATE_FILE.open("w") as f:
        json.dump(state, f, indent=2)
        logger.info(f"💾 Saved state to file: {STATE_FILE} => {state}")

def set_value(key: str, value: str):
    state = load_state()
    state[key] = value
    save_state(state)

def get_value(key: str) -> str:
    return load_state().get(key, "Not set")

def sync_ctx_from_file(ctx):
    print("🔄 Writing to state.json:", ctx.state)  # 👈 Add this line
    save_state(ctx.state)

    saved = load_state()
    ctx.state.update(saved)
    logger.info(f"🔁 Synced context from file: {saved}")

def sync_ctx_to_file(ctx):
    print("🔄 Writing to state.json:", ctx.state)  # 👈 Add this line
    save_state(ctx.state)

    save_state(ctx.state)
    logger.info(f"🔁 Synced context to file: {ctx.state}")
