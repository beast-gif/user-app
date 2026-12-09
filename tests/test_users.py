import pytest

from app import db
from app.routes import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test.db"
    monkeypatch.setattr(db, "DB_PATH", str(db_file))
    conn = db.get_connection()
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany(
        "INSERT INTO users (name) VALUES (?)",
        [("alice",), ("bob",), ("alicia",)],
    )
    conn.commit()
    conn.close()
    app.config["TESTING"] = True
    return app.test_client()


def test_get_user_found(client):
    resp = client.get("/users/1")
    assert resp.status_code == 200
    assert resp.get_json()["name"] == "alice"


def test_get_user_missing(client):
    resp = client.get("/users/99")
    assert resp.status_code == 404


def test_search_without_name_returns_all(client):
    # Contract: calling search with no name returns every user (not an error)
    resp = client.get("/users/search")
    assert resp.status_code == 200
    assert len(resp.get_json()) == 3


def test_search_with_name_matches_substring(client):
    resp = client.get("/users/search?name=ali")
    assert resp.status_code == 200
    assert sorted(u["name"] for u in resp.get_json()) == ["alicia", "alice"] or sorted(
        u["name"] for u in resp.get_json()
    ) == ["alice", "alicia"]


def test_search_no_match_returns_empty(client):
    resp = client.get("/users/search?name=zzz")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_search_sql_injection_is_not_executed(client):
    resp = client.get("/users/search", query_string={"name": "' OR '1'='1"})
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_search_name_with_quote_does_not_error(client):
    resp = client.get("/users/search", query_string={"name": "O'Brien"})
    assert resp.status_code == 200
    assert resp.get_json() == []
