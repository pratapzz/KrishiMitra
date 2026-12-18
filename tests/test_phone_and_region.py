from fastapi.testclient import TestClient
import httpx
from backend.main import app, district_history
from backend import phone


def test_sms_requires_provider_approval(monkeypatch):
    for key in ("TWILIO_ACCOUNT_SID","TWILIO_AUTH_TOKEN","TWILIO_VERIFY_SERVICE_SID"):
        monkeypatch.setenv(key, "test")
    monkeypatch.setattr(phone, "sessions", {})
    monkeypatch.setattr(phone, "attempts", phone.deque())
    client = TestClient(app)
    def provider(url, **kwargs):
        form = kwargs["data"]
        assert form["To"] == "+919876543210"
        return httpx.Response(200, json={"status":"approved" if form.get("Code")=="098765" else "pending"})
    monkeypatch.setattr(phone.httpx, "post", provider)
    body={"phone":"9876543210"}
    assert client.post("/api/auth/send",json=body).status_code == 200
    assert client.post("/api/auth/send",json=body).status_code == 429
    assert client.post("/api/auth/verify",json=dict(body,code="123456")).status_code == 400
    token=client.post("/api/auth/verify",json=dict(body,code="098765")).json()["token"]
    assert phone.identity(token)
    assert client.get("/api/home-summary",headers={"X-Demo-Profile":"a"*64}).status_code==401
    client.post("/api/auth/logout", headers={"X-Demo-Profile":token})
    assert not phone.identity(token)


def test_history_and_readings():
    assert district_history()["west bengal|nadia"]["rice"] == 18
    client=TestClient(app)
    data=client.get("/api/advisor/example").json()["inputs"]
    result=client.post("/api/advisor/predict",json=data).json()
    assert result["ml_result"]["predicted_crop"]=="rice"
    assert not result["check_readings"]
    assert client.post("/api/advisor/predict",json=dict(data,rainfall=0)).json()["check_readings"]


def test_verified_farm_and_notes_survive_new_session(tmp_path, monkeypatch):
    monkeypatch.setenv("KRISHIMITRA_DB_PATH",str(tmp_path/"farm.db"))
    monkeypatch.setattr(phone,"credentials",lambda:("test","secret","service"))
    monkeypatch.setattr(phone,"sessions",{})
    monkeypatch.setattr(phone,"attempts",phone.deque())
    monkeypatch.setattr(phone.httpx,"post",lambda *a,**k:httpx.Response(200,json={"status":"approved"}))
    def login(number):
        client=TestClient(app)
        token=client.post("/api/auth/verify",json={"phone":number,"code":"123456"}).json()["token"]
        client.headers["X-Demo-Profile"]=token
        return client
    c=login("9876543210")
    assert c.put("/api/farm",json={"farmer_name":"Guest","land_area":3}).is_success
    j=c.post("/api/journeys",json={"crop_name":"Rice","sowing_date":"2026-06-10","land_area":3}).json()["journey"]
    assert c.post(f"/api/journeys/{j['id']}/timeline",json={"event_date":"2026-06-15","event_type":"Watering","title":"First watering"}).is_success
    c.post("/api/auth/logout")
    assert c.get("/api/farm").status_code==401
    assert login("9876543211").get("/api/farm").json()["profile"] is None
    same=login("9876543210")
    assert same.get("/api/farm").json()["profile"]["land_area"]==3
    history=same.get("/api/journeys").json()["journeys"][0]["timeline"]
    assert any(e["title"]=="First watering" for e in history)


def test_leaf_invalid_photo():
    c=TestClient(app)
    assert c.post("/api/diagnosis/check",json={"image":"not an image"}).status_code==400


def test_three_nearby_crops_for_unusual_readings():
    client = TestClient(app)
    readings = dict(N=40, P=30, K=5, temperature=15, humidity=30, ph=5, rainfall=100)
    result = client.post("/api/advisor/predict", json={**readings, "lang": "bn"}).json()
    assert result["check_readings"]
    assert len(result["nearest_crops"]) == len(set(result["nearest_crops"])) == 3
    assert result["nearest_crops"] == ["kidneybeans", "pigeonpeas", "mango"]


def test_crop_similarity_at_limits_and_for_example():
    import json
    from pathlib import Path
    bounds = json.loads((Path(__file__).parents[1] / "frontend/src/bounds.json").read_text())
    client = TestClient(app)
    example = client.get("/api/advisor/example").json()["inputs"]
    for data in [example, *({key: pair[i] for key, pair in bounds.items()} for i in (0, 1))]:
        result = client.post("/api/advisor/predict", json=data).json()
        matches = result["nearest_matches"]
        assert len(matches) == len({row["crop"] for row in matches}) == 3
        assert [row["crop"] for row in matches] == result["nearest_crops"]
        a, b, c = [row["similarity"] for row in matches]
        assert 100 >= a >= b >= c >= 0
        if data == example:
            assert matches[0]["crop"] == "rice"
