from git import Repo
from pathlib import Path
from needle.config import load_repo_path
from threading import Lock
from functools import wraps

_git_lock = Lock()

def get_repo() -> Repo:
    path = Path(load_repo_path())
    if not path.exists() or not (path / ".git").exists():
        raise RuntimeError("Invalid git repository path")
    return Repo(path)

def get_data_file(repo: Repo) -> Path:
    return Path(repo.working_tree_dir) / "data" / "teas.json"

def with_repo(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        with _git_lock:
            return func(*args, **kwargs)
    return wrapper
