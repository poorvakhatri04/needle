from pathlib import Path
import json

CONFIG_DIR = Path.home() / ".needle"
CONFIG_FILE = CONFIG_DIR / "config.json"

def save_repo_path(path: str):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump({"repo_path": path}, f)

def load_repo_path() -> str:
    if not CONFIG_FILE.exists():
        raise RuntimeError("Git repository not configured")
    with open(CONFIG_FILE) as f:
        return json.load(f)["repo_path"]
