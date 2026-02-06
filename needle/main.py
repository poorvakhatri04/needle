from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from pathlib import Path
import json

from needle.git_backend import get_repo, get_data_file, with_repo
from needle.config import save_repo_path

app = FastAPI(title="Needle API")


class Tea(BaseModel):
    id: int
    name: str
    origin: str

teas: List[Tea] = []


@app.post("/config/repo")
def configure_repo(repo_path: str):
    """
    Configure the git repository path (one-time setup).
    """
    path = Path(repo_path)

    if not path.exists() or not (path / ".git").exists():
        return {"error": "Invalid git repository path"}

    save_repo_path(str(path.resolve()))
    return {"message": "Repository configured successfully"}


def load_teas_from_repo():
    """
    Load teas.json from the configured repo into memory.
    """
    repo = get_repo()
    data_file = get_data_file(repo)

    if not data_file.exists():
        return []

    with open(data_file) as f:
        return [Tea(**item) for item in json.load(f)]

@with_repo
def persist_data():
    """
    Persist in-memory teas to git-backed file and commit.
    """
    repo = get_repo()
    data_file = get_data_file(repo)

    data_file.parent.mkdir(parents=True, exist_ok=True)

    with open(data_file, "w") as f:
        json.dump([t.dict() for t in teas], f, indent=4)

    repo.git.add("data/teas.json")
    repo.index.commit("Update tea data")


@app.get("/")
def root():
    return {"message": "Needle API is running"}

@app.get("/teas")
def get_teas():
    global teas
    teas = load_teas_from_repo()
    return teas

@app.post("/teas")
def add_tea(tea: Tea):
    teas.append(tea)
    persist_data()
    return tea

@app.post("/teas/bulk")
def add_teas_bulk(teas_input: List[Tea]):
    teas.extend(teas_input)
    persist_data()
    return teas_input


@app.get("/git/commits")
def get_commit_history(limit: int = 5):
    repo = get_repo()
    commits = list(repo.iter_commits(max_count=limit))

    return [
        {
            "hash": c.hexsha[:7],
            "message": c.message.strip(),
            "author": str(c.author),
            "date": c.committed_datetime.isoformat()
        }
        for c in commits
    ]

@app.get("/git/status")
def git_status():
    repo = get_repo()

    ahead = "0"
    try:
        ahead = repo.git.rev_list("--count", "origin/main..HEAD")
    except Exception:
        pass  # origin may not exist

    return {
        "dirty": repo.is_dirty(),
        "branch": repo.active_branch.name,
        "ahead": ahead
    }

@app.post("/git/push")
@with_repo
def push_to_remote():
    repo = get_repo()

    if "origin" not in [r.name for r in repo.remotes]:
        return {"error": "No remote named 'origin' configured"}

    repo.remote(name="origin").push()
    return {"message": "Pushed commits to remote"}

@app.post("/git/rollback/{commit_hash}")
@with_repo
def rollback(commit_hash: str):
    repo = get_repo()
    file_path = "data/teas.json"

    try:
        repo.git.checkout(commit_hash, "--", file_path)
    except Exception:
        return {"error": "Invalid commit hash or file not found"}

    repo.git.add(file_path)

    if repo.is_dirty():
        repo.index.commit(f"Rollback teas.json to {commit_hash}")
        return {
            "message": "Rollback successful",
            "commit": commit_hash
        }
    else:
        return {
            "message": "Rollback skipped",
            "reason": "File already matches this commit"
        }
