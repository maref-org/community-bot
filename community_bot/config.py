import os
from pathlib import Path

ENV_PATH = Path(os.environ.get("MAREF_BOT_ENV", str(Path.home() / ".config/maref/community-bot.env")))

def load_env(path: Path | None = None) -> dict:
    """Explicit absolute-path env loader: never reads repo-local .env."""
    p = Path(path) if path else ENV_PATH
    out = {}
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out

def get_token() -> str:
    tok = load_env().get("DISCORD_BOT_TOKEN") or os.environ.get("DISCORD_BOT_TOKEN")
    if not tok:
        raise RuntimeError(f"DISCORD_BOT_TOKEN missing (expected in {ENV_PATH}, chmod 600)")
    return tok
