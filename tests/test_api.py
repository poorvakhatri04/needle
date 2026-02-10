import pytest
from fastapi.testclient import TestClient
from datetime import datetime

from needle.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Needle API is running"}


def test_get_teas_empty(monkeypatch):
    monkeypatch.setattr(
        "needle.main.load_teas_from_repo",
        lambda: []
    )

    response = client.get("/teas")
    assert response.status_code == 200
    assert response.json() == []


def test_add_tea(monkeypatch):
    monkeypatch.setattr(
        "needle.main.persist_data",
        lambda: None
    )

    payload = {
        "id": 1,
        "name": "Assam",
        "origin": "India"
    }

    response = client.post("/teas", json=payload)
    assert response.status_code == 200
    assert response.json() == payload


def test_add_teas_bulk(monkeypatch):
    monkeypatch.setattr(
        "needle.main.persist_data",
        lambda: None
    )

    payload = [
        {"id": 1, "name": "Assam", "origin": "India"},
        {"id": 2, "name": "Darjeeling", "origin": "India"}
    ]

    response = client.post("/teas/bulk", json=payload)
    assert response.status_code == 200
    assert response.json() == payload


class FakeCommit:
    hexsha = "abcdef123456"
    message = "Test commit\n"
    author = "tester"
    committed_datetime = datetime.now()


class FakeRepo:
    def iter_commits(self, max_count=5):
        return [FakeCommit()]

    def is_dirty(self):
        return False

    @property
    def active_branch(self):
        class Branch:
            name = "main"
        return Branch()

    class git:
        @staticmethod
        def rev_list(*args):
            return "0"

        @staticmethod
        def checkout(*args):
            return None
        
        @staticmethod
        def add(*args):
            return None
        
    class index:
        @staticmethod
        def commit(msg):
            return None

    @property
    def remotes(self):
        class Remote:
            name = "origin"
            def push(self):
                return None
        return [Remote()]

    def remote(self, name):
        return self.remotes[0]


def test_get_commit_history(monkeypatch):
    monkeypatch.setattr(
        "needle.main.get_repo",
        lambda: FakeRepo()
    )

    response = client.get("/git/commits")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
    assert "hash" in data[0]
    assert "message" in data[0]


def test_git_status(monkeypatch):
    monkeypatch.setattr(
        "needle.main.get_repo",
        lambda: FakeRepo()
    )

    response = client.get("/git/status")
    assert response.status_code == 200

    body = response.json()
    assert body["branch"] == "main"
    assert body["dirty"] is False


def test_git_push(monkeypatch):
    monkeypatch.setattr(
        "needle.main.get_repo",
        lambda: FakeRepo()
    )

    response = client.post("/git/push")
    assert response.status_code == 200
    assert response.json()["message"] == "Pushed commits to remote"


def test_git_rollback(monkeypatch):
    monkeypatch.setattr(
        "needle.main.get_repo",
        lambda: FakeRepo()
    )

    response = client.post("/git/rollback/abcdef")
    assert response.status_code == 200

    body = response.json()
    assert body["message"] in ("Rollback successful", "Rollback skipped")
