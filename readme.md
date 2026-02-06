# Needle
Needle is a FastAPI backend packaged as a Python wheel (.whl) that works with a user-provided
Git repository to store and manage data. It supports Git commits, history, rollback, and status
operations through API endpoints.

# Requirements
• Python 3.9+
• Git installed
• Virtual environment recommended

# Installation
Create and activate a virtual environment:
    python -m venv venv
    venv\Scripts\activate
Install the wheel:
    pip install needle-0.1.0-py3-none-any.whl
Verify installation:
    python -c "import needle; print(needle.__version__)"
Run the API
    uvicorn needle.main:app --reload
    Swagger UI: http://127.0.0.1:8000/docs

# Git Repository Setup
Create a repository:
    mkdir my-tea-repo
    cd my-tea-repo
    git init
    mkdir data
    echo [] > data/teas.json
    git add .
    git commit -m "Initial commit"

# Configure Repository Path
POST /config/repo
    {
        "repo_path": "C:/Users/yourname/my-tea-repo"
    }
Config stored at ~/.needle/config.json

# Available Endpoints
Core:
    GET / – Health check
    GET /teas – Fetch all teas
    POST /teas – Add a tea
    POST /teas/bulk – Add multiple teas
Git:
    GET /git/commits – Commit history
    GET /git/status – Repo status
    POST /git/push – Push commits
    POST /git/rollback/{commit} – Rollback data file

# License
MIT