from collections import deque
import httpx
import pytest
from fastapi.testclient import TestClient

from backend import phone
from backend.main import app


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("KRISHIMITRA_DB_PATH", str(tmp_path / "farm.db"))
    monkeypatch.setattr(phone, "credentials", lambda: ("test", "test", "test"))
    for name in ["sessions", "grants", "preview_codes"]:
        monkeypatch.setattr(phone, name, {})
    monkeypatch.setattr(phone, "attempts", deque())
    def provider(url, **kwargs):
        return httpx.Response(200, json={"status": "approved" if kwargs["data"].get("Code") == "012345" else "pending"})
    monkeypatch.setattr(phone.httpx, "post", provider)
    return TestClient(app)


def test_password_lifecycle(client, tmp_path):
    number = {"phone": "9876543210"}
    password = {"password": "a test passphrase"}
    approve = dict(number, code="012345")
    first = client.post("/api/auth/verify", json=approve).json()
    assert first["new_account"] and not first["has_password"]
    header = {"X-Demo-Profile":first["token"]}
    assert client.post("/api/auth/set-password", headers=header, json={"password":"short"}).status_code == 400
    assert client.post("/api/auth/set-password", headers=header, json=password).is_success
    assert password["password"].encode() not in (tmp_path/"farm.accounts.db").read_bytes()
    assert client.post("/api/auth/set-password", headers=header, json=password).status_code == 401
    client.post("/api/auth/logout", headers=header)
    login = client.post("/api/auth/password", json=number | password).json()
    assert not login["new_account"]
    assert phone.identity(login["token"])
    assert client.post("/api/auth/set-password", headers={"X-Demo-Profile": login["token"]}, json=password).status_code == 401
    reset = client.post("/api/auth/verify", json=approve).json()
    assert reset["has_password"]
    new = {"password":"a different test passphrase"}
    assert client.post("/api/auth/set-password",headers={"X-Demo-Profile":reset["token"]},json=new).is_success
    assert not phone.identity(login["token"])
    assert client.post("/api/auth/password", json=number | password).status_code == 401
    assert client.post("/api/auth/password", json=number | new).is_success


def test_preview_only_without_provider(client, monkeypatch):
    monkeypatch.setenv("KRISHIMITRA_AUTH_PREVIEW", "1")
    assert not client.get("/api/auth/status").json()["preview"]
    monkeypatch.setattr(phone, "credentials", lambda: ("", "", ""))
    client.headers["X-Preview-Profile"] = "b" * 64
    assert client.post("/api/auth/send", json={"phone":"9876543210"}).status_code == 400
    body = {}
    sent = client.post("/api/auth/send", json=body).json()
    verify = dict(body, code=sent["sample_code"])
    client.headers["X-Preview-Profile"] = "c" * 64
    assert client.post("/api/auth/verify", json=verify).status_code == 400
    client.headers["X-Preview-Profile"] = "b" * 64
    session = client.post("/api/auth/verify", json=verify).json()
    assert phone.identity(session["token"]).startswith("sample-")
    assert client.post("/api/auth/verify", json=verify).status_code == 400
    monkeypatch.setattr(phone, "credentials", lambda: ("partial", "", ""))
    assert not client.get("/api/auth/status").json()["preview"]
    assert client.post("/api/auth/send", json=body).status_code == 503
