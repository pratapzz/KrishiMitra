"""Google identity plus a separate application password."""
from contextlib import closing
import hashlib
import hmac
import os
import secrets
import time
import unicodedata
from threading import Lock
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, SecretStr
from backend import phone
from src import cloud_store

router = APIRouter(prefix="/api/auth/google")
pending = {}
lock = Lock()


def client_id():
    return os.getenv("GOOGLE_CLIENT_ID", "").strip()


def ticket(subject=""):
    with lock:
        now = time.monotonic()
        for k in list(pending):
            if pending[k][1] <= now:
                del pending[k]
        if len(pending) >= 2000:
            raise HTTPException(429)
        token = secrets.token_urlsafe(32)
        pending[token] = (subject, now+300)
        return token


def consume(token, login):
    with lock:
        value, expiry = pending.pop(token, ("", 0))
    if time.monotonic() >= expiry or bool(value) != login:
        raise HTTPException(401)
    return value


@router.get("/config")
def config(response: Response):
    response.headers["Cache-Control"] = "no-store"
    return {"client_id":client_id(), "nonce":ticket() if client_id() else ""}


def account(key, new=None):
    if cloud_store.enabled():
        with cloud_store.transaction() as db:
            if new:
                return db.execute("INSERT INTO krishi_private.farmers(id,salt,digest) VALUES(%s,%s,%s) ON CONFLICT DO NOTHING", (key,*new)).rowcount
            return db.execute("SELECT salt,digest FROM krishi_private.farmers WHERE id=%s",(key,)).fetchone()
    with closing(phone.database()) as db, db:
        if new:
            return db.execute("INSERT OR IGNORE INTO accounts VALUES(?,?,?)",(key,*new)).rowcount
        return db.execute("SELECT salt,digest FROM accounts WHERE id=?", (key,)).fetchone()


class Credential(BaseModel):
    credential: SecretStr


def verify(value):
    from google.oauth2.id_token import verify_oauth2_token
    from google.auth.transport.requests import Request as Transport
    return verify_oauth2_token(value, Transport(), client_id())


@router.post("/verify")
def start(body: Credential, request: Request):
    if not client_id():
        raise HTTPException(503)
    phone.limited(request, request.client.host, "google")
    try:
        claims = verify(body.credential.get_secret_value())
        if not claims.get("email_verified") or not claims.get("sub"):
            raise ValueError()
        consume(claims["nonce"], False)
    except Exception:
        raise HTTPException(401) from None
    owner = "google-" + hashlib.sha256(claims["sub"].encode()).hexdigest()
    first = account(owner) is None
    return {"challenge":ticket(owner),"first":first}


@router.post("/resume")
def resume(request: Request, response: Response):
    response.headers["Cache-Control"]="no-store"
    owner=phone.remembered(request,response) if client_id() else ""
    if not owner or not account(owner):
        return {"token":None}
    return {"token":phone.issue(owner)}


class Unlock(BaseModel):
    remember: bool = False
    challenge: str
    password: SecretStr
    confirm: SecretStr | None = None


@router.post("/unlock")
def unlock(body: Unlock, request: Request, response: Response):
    owner = consume(body.challenge, True)
    phone.limited(request,owner,"unlock")
    password = unicodedata.normalize("NFC",body.password.get_secret_value())
    stored = account(owner)
    if not 10 <= len(password) <= 128 or not password.strip():
        raise HTTPException(400)
    if not stored:
        if not body.confirm or password != unicodedata.normalize("NFC",body.confirm.get_secret_value()):
            raise HTTPException(400)
        salt = secrets.token_bytes(16)
        if not account(owner,(salt,phone.password_hash(password,salt))):
            raise HTTPException(409)
    elif not hmac.compare_digest(phone.password_hash(password,stored[0]),stored[1]):
        return {"retry":ticket(owner)}
    phone.remembered(request,response,replace=owner if body.remember else "")
    response.headers["Cache-Control"]="no-store"
    return {"token":phone.issue(owner)}
