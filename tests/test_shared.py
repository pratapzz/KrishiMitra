import json
from datetime import date
from fastapi.testclient import TestClient
from backend.main import app
from backend import google_login,shared_ai,phone,mandi
import pytest

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv("KRISHIMITRA_DB_PATH",str(tmp_path/"demo.db"))
    monkeypatch.delenv("KRISHIMITRA_DATABASE_URL",raising=False)
    monkeypatch.setenv("GOOGLE_CLIENT_ID","example.apps.googleusercontent.com")
    monkeypatch.setattr(phone,"sessions",{})
    monkeypatch.setattr(phone,"attempts",phone.deque())
    return TestClient(app)

def test_switch_account(client,monkeypatch):
    prefix="/api/auth/google/"
    def login(subject,first):
        nonce=client.get(prefix+"config").json()["nonce"]
        monkeypatch.setattr(google_login,"verify",lambda s:dict(sub=subject,email=subject+"@example.org",email_verified=True,nonce=nonce))
        ticket=client.post(prefix+"verify",json={"credential":"mock"}).json()
        assert ticket.get("first",False)==first
        assert client.post(prefix+"verify",json={"credential":"mock"}).status_code==401
        if not first:
            assert "challenge" not in ticket
            return {"X-Demo-Profile":ticket["token"]}
        fields=dict(password="example-password",challenge=ticket["challenge"])
        if first:fields["confirm"]=fields["password"]
        else:
            retry=client.post(prefix+"unlock",json=dict(fields,password="incorrect-password")).json()
            fields["challenge"]=retry["retry"]
        return {"X-Demo-Profile":client.post(prefix+"unlock",json=fields).json()["token"]}
    for name,area in [("a",3),("b",7)]:
        headers=login(name,True)
        assert not client.get("/api/farm",headers=headers).json()["profile"]
        assert client.put("/api/farm",headers=headers,json={"land_area":area}).is_success
        client.post("/api/auth/logout",headers=headers)
        assert client.get("/api/farm",headers=headers).status_code==401
    assert client.get("/api/farm",headers=login("a",False)).json()["profile"]["land_area"]==3

def test_limits(client,monkeypatch):
    monkeypatch.setenv("GEMINI_CHAT_LIMIT","1")
    monkeypatch.setenv("GEMINI_API_KEY","mock")
    monkeypatch.setenv("GEMINI_DAILY_CAP","2")
    class Result:
        def raise_for_status(self):pass
        def json(self):
            return {"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(dict(kind="farm",answer="ok",steps=[]))}]}}]}
    monkeypatch.setattr(shared_ai.httpx,"post",lambda *a,**kw:Result())
    h={"X-Demo-Profile":phone.issue("google-test")}
    payload=dict(language="bn",text="ধান")
    assert client.post("/api/help/answer",headers=h,json=payload).is_success
    assert client.post("/api/help/answer",headers=h,json=payload).status_code==429
    assert client.get("/api/help/usage",headers=h).json()["leaf"]["remaining"]==1
    assert client.post("/api/help/answer",headers=h,json=dict(payload,photo="/9j/")).is_success
    assert client.get("/api/help/usage",headers=h).json()["leaf"]["remaining"]==0

def test_market():
    row=dict(state="west-bengal",district="Malda",name="APMC",href="/test/potato",date="2026-10-11",price=900,min=700,max=1000)
    data=json.dumps({"rows":[row,dict(row,state="bihar"),dict(row,price=1001)]},separators=(',',':'))
    page='AGMARKNET quintal self.__next_f.push([1,'+json.dumps(data)+'])'
    records=mandi.parse_acrop(page,"West Bengal","potato",date(2026,10,12))
    assert len(records)==1 and records[0]["price"]==900

@pytest.mark.parametrize("lang,message", [
    ("bn","হ্যালো মিত্র!"), ("bn","তুমি কেমন আছো?"), ("bn","ধন্যবাদ"),
    ("en","Hi!"), ("en","Hello Mitra, how are you?"), ("hi","नमस्ते मित्र"),
])
def test_small_talk(client,lang,message):
    result = client.post("/api/assistant/ask",json={"lang":lang,"question":message}).json()
    assert result["matched_topic"] == "small_talk"
    assert result["answer"]


def test_greeting_never_masks_farming_questions():
    from backend.farm_guide import small_talk
    assert small_talk("Hello, why are my rice leaves yellow?", "en") is None
    assert small_talk("হ্যালো, কত কীটনাশক দেব?", "bn") is None

@pytest.mark.parametrize('remember',[True,False])
def test_remember_me(client,monkeypatch,remember):
    path="/api/auth/google/"
    nonce=client.get(path+"config").json()["nonce"]
    monkeypatch.setattr(google_login,"verify",lambda _:dict(sub="remember",email="remember@example.org",email_verified=True,nonce=nonce))
    challenge=client.post(path+"verify",json={"credential":"mock"}).json()["challenge"]
    r=client.post(path+"unlock",json=dict(password="example-password",confirm="example-password",challenge=challenge,remember=remember))
    assert r.is_success
    if remember:
        assert "HttpOnly" in r.headers["set-cookie"]
    phone.sessions.clear()
    token=client.post(path+"resume").json()["token"]
    assert bool(token)==remember
    client.post("/api/auth/logout",headers={"X-Demo-Profile":token or ""})
    assert not client.post(path+"resume").json()["token"]


@pytest.mark.parametrize("lang,hello,identity,capability,who,example", [
    ("bn","হাই","হ্যালো মিত্র, তুমি কে?","তুমি কী করতে পারো?","আমি মিত্র","সেচ"),
    ("hi","हाय","नमस्ते मित्र, आप कौन हैं?","आप क्या-क्या कर सकते हैं?","मैं मित्र","सिंचाई"),
    ("en","Hi","Hello Mitra, who are you?","What can you do?","I’m Mitra","irrigation"),
])
def test_introductions_in_each_language(client,lang,hello,identity,capability,who,example):
    for question,expected in [(hello,who),(identity,who),(capability,example)]:
        response=client.post('/api/assistant/ask',json=dict(question=question,lang=lang))
        assert response.status_code==200
        assert response.json()['matched_topic']=='small_talk'
        assert expected in response.json()['answer']


@pytest.mark.parametrize("lang,question", [
    ("bn","তুমি কি কি করতে পারো?"), ("bn","তুমি কী করো?"), ("bn","তোমার নাম কী?"),
    ("bn","তুমি আমাকে কিভাবে সাহায্য করতে পারো?"), ("bn","tumi ki korte paro"),
    ("hi","आपका नाम क्या है?"), ("hi","तुम क्या कर सकते हो?"), ("hi","आप कैसे हैं?"),
    ("en","What’s your name?"), ("en","Can you help me?"), ("en","What languages do you speak?"),
])
def test_basic_chat_variations(client,lang,question):
    response=client.post('/api/assistant/ask',json=dict(question=question,lang=lang))
    assert response.json()['matched_topic']=='small_talk'

def test_verified_email_and_returning_google(client,monkeypatch):
    path="/api/auth/google/"
    def google():
        nonce=client.get(path+"config").json()["nonce"]
        monkeypatch.setattr(google_login,"verify",lambda _:dict(sub="email-owner",email="Farm@example.org",email_verified=True,nonce=nonce))
        return client.post(path+"verify",json={"credential":"mock"}).json()
    challenge=google()["challenge"]
    auth=dict(password="my-long-password",confirm="my-long-password",challenge=challenge)
    first=client.post(path+"unlock",json=auth).json()["token"]
    assert client.post(path+"unlock",json=auth).status_code==401
    returning=google()["token"]
    assert phone.identity(first)==phone.identity(returning)
    assert client.post(path+"resume").json()["token"]
    body=dict(email="farm@example.org",password="my-long-password",remember=False)
    assert client.post(path+"email",json={**body,"password":"wrong-password"}).status_code==401
    assert client.post(path+"email",json={**body,"email":"other@example.org"}).status_code==401
    token=client.post(path+"email",json=body).json()["token"]
    assert phone.identity(token)==phone.identity(first)
    assert not client.post(path+"resume").json()["token"]
