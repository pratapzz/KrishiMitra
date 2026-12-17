from fastapi.testclient import TestClient
from backend import phone
from backend.main import app


def test_passkey_origin_and_session(monkeypatch,tmp_path):
    monkeypatch.setattr(phone,"credentials",lambda: ("","",""))
    monkeypatch.setenv("KRISHIMITRA_DB_PATH",str(tmp_path/"farm.db"))
    monkeypatch.setenv("KRISHIMITRA_ORIGIN","https://farm.example")
    client = TestClient(app)
    payload = {"phone":"9876543210","register":True}
    path = "/api/auth/passkey/start"
    assert client.post(path,json=payload).status_code==403
    data = client.post(path,json=payload,headers={"origin":"https://farm.example"}).json()
    assert data["options"]["authenticatorSelection"]["userVerification"]=="required"
    assert data["options"]["rp"]["id"]=="farm.example"
    key = "passkey-"+"c"*64
    header = {"X-Demo-Profile":phone.issue(key)}
    assert client.get("/api/farm",headers=header).is_success
    client.post("/api/auth/logout",headers=header)
    assert client.get("/api/farm",headers=header).status_code==401
