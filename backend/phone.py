"""Phone accounts. Twilio Verify owns live OTP delivery and approval."""
from collections import deque
from contextlib import closing
import hashlib
import hmac
import os
from pathlib import Path
import re
import secrets
import sqlite3
from threading import Lock, BoundedSemaphore
import time
import unicodedata

import httpx
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, SecretStr
from src.config import DB_PATH

router = APIRouter(prefix="/api/auth")
lock = Lock()
hash_slots = BoundedSemaphore(2)
sessions = {}
grants = {}
attempts = deque()
preview_codes = {}


def credentials():
    return tuple(os.getenv(k, "").strip() for k in
                 ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_VERIFY_SERVICE_SID"))


def active():
    return all(credentials())


def preview():
    return os.getenv("KRISHIMITRA_AUTH_PREVIEW") == "1" and not any(credentials())


def identity(token):
    with lock:
        key, expiry = sessions.get(token, ("", 0))
        return key if time.monotonic() < expiry else ""


def database():
    path = Path(os.getenv("KRISHIMITRA_DB_PATH") or DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path.with_suffix(".accounts.db"))
    db.execute("CREATE TABLE IF NOT EXISTS accounts (id TEXT PRIMARY KEY, salt BLOB, digest BLOB)")
    return db


def password_hash(password, salt):
    with hash_slots:
        return hashlib.scrypt(unicodedata.normalize("NFC", password).encode(), salt=salt,
                              n=32768, r=8, p=3, maxmem=64 * 1024 * 1024, dklen=32)


def limited(request, key, action):
    now = time.monotonic()
    ip = request.client.host if request.client else ""
    with lock:
        while attempts and attempts[0][0] < now - 600:
            attempts.popleft()
        cooldown = 5 if preview() else 60
        recent = [t for t, k, _, a in attempts if k == key and a == action]
        if (len(recent) >= (3 if action == "send" else 6) or
                (action == "send" and recent and now - recent[-1] < cooldown) or
                sum(addr == ip for _, _, addr, _ in attempts) >= 30 or len(attempts) >= 200):
            raise HTTPException(429, "Try later")
        attempts.append((now, key, ip, action))


def account_id(request, phone):
    if preview():
        profile = request.headers.get("X-Preview-Profile", "")
        if phone or not re.fullmatch("[a-f0-9]{64}", profile):
            raise HTTPException(400, "Preview profile required")
        return "sample-" + hashlib.sha256(profile.encode()).hexdigest()
    if not active():
        raise HTTPException(503, "SMS unavailable")
    if not re.fullmatch(r"[6-9][0-9]{9}", phone):
        raise HTTPException(400, "Check number")
    secret = os.getenv("KRISHIMITRA_ACCOUNT_KEY") or credentials()[1]
    return "verified-" + hmac.new(secret.encode(), ("+91" + phone).encode(), hashlib.sha256).hexdigest()


def issue(key, otp=False):
    token = ("preview-" if key.startswith("sample-") else "passkey-" if key.startswith("passkey-") else "") + secrets.token_hex(32)
    if key.startswith("google-"):
        token = "g-" + token
    now = time.monotonic()
    with lock:
        for old, (_, expiry) in list(sessions.items()):
            if expiry <= now:
                del sessions[old]
                grants.pop(old, None)
        sessions[token] = (key, now + 86400)
        if otp:
            grants[token] = now + 600
    return token


class Login(BaseModel):
    phone: str = ""
    code: SecretStr = SecretStr("")


class Password(BaseModel):
    password: SecretStr


class PasswordLogin(Password):
    phone: str = ""


@router.get("/status")
def status():
    return {"enabled": active(), "guest": not any(credentials()), "preview": preview()}


REMEMBER = "km_device"
DEVICE_TTL = 7 * 86400


def remembered(request: Request, response: Response, *, replace: str | None = None):
    """Store only a digest of a revocable browser credential. Empty replacement signs out."""
    token = request.cookies.get(REMEMBER, "")
    if not token and not replace:
        return ""
    digest = hashlib.sha256(token.encode()).digest()
    now = int(time.time())
    with closing(database()) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS devices (digest BLOB PRIMARY KEY, owner TEXT NOT NULL, expires INTEGER NOT NULL)")
        db.execute("DELETE FROM devices WHERE expires<=?", (now,))
        if replace is None:
            row = db.execute("SELECT owner FROM devices WHERE digest=?", (digest,)).fetchone()
            if row:
                return row[0]
        db.execute("DELETE FROM devices WHERE digest=?", (digest,))
        if replace:
            fresh = secrets.token_urlsafe(32)
            db.execute("INSERT INTO devices VALUES(?,?,?)",
                       (hashlib.sha256(fresh.encode()).digest(),replace,now+DEVICE_TTL))
            response.set_cookie(REMEMBER,fresh,path="/api/auth",httponly=True,
                                secure=request.url.scheme=="https",samesite="strict",max_age=DEVICE_TTL)
        else:
            response.delete_cookie(REMEMBER,path="/api/auth",httponly=True,samesite="strict")
    return ""


@router.post("/logout")
def logout(request: Request, response: Response):
    remembered(request,response,replace="")
    token = request.headers.get("X-Demo-Profile", "")
    with lock:
        sessions.pop(token, None)
        grants.pop(token, None)
    return {"ok": True}


def sample_otp(key, sending, code):
    """Practice account per browser and number. No SMS or live identifiers."""
    now = time.monotonic()
    with lock:
        for old, (_, expiry) in list(preview_codes.items()):
            if expiry <= now:
                del preview_codes[old]
        if sending:
            value = f"{secrets.randbelow(1000000):06d}"
            preview_codes[key] = (value, now + 300)
            return {"sent": True, "sample_code": value}
        if key not in preview_codes or not hmac.compare_digest(preview_codes[key][0], code):
            raise HTTPException(400, "Invalid code")
        del preview_codes[key]


@router.post("/send")
@router.post("/verify")
def verify(payload: Login, request: Request):
    sending = request.url.path.endswith("/send")
    key = account_id(request, payload.phone)
    code = payload.code.get_secret_value()
    if not sending and not re.fullmatch(r"[0-9]{4,10}", code):
        raise HTTPException(400, "Check code")
    limited(request, key, "send" if sending else "verify")
    if preview():
        result = sample_otp(key, sending, code)
        if sending:
            return result
    else:
        sid, secret, service = credentials()
        action = "Verifications" if sending else "VerificationCheck"
        data = {"To": "+91" + payload.phone, **({"Channel": "sms"} if sending else {"Code": code})}
        try:
            response = httpx.post(f"https://verify.twilio.com/v2/Services/{service}/{action}",
                                  auth=(sid, secret), data=data, timeout=12)
            result = response.json()
        except (httpx.HTTPError, ValueError):
            raise HTTPException(503, "SMS unavailable") from None
        if response.status_code == 429:
            raise HTTPException(429, "Try later")
        if not response.is_success or result.get("status") != ("pending" if sending else "approved"):
            raise HTTPException(400 if not sending else 503, "Could not verify")
        if sending:
            return {"sent": True}
    with closing(database()) as db, db:
        new_account = db.execute("INSERT OR IGNORE INTO accounts(id) VALUES (?)", (key,)).rowcount == 1
        has_password = db.execute("SELECT digest IS NOT NULL FROM accounts WHERE id=?", (key,)).fetchone()[0]
    return {"token": issue(key, otp=True), "has_password": bool(has_password), "new_account": new_account}


@router.post("/password")
def password_login(payload: PasswordLogin, request: Request):
    key = account_id(request, payload.phone)
    limited(request, key, "password")
    password = payload.password.get_secret_value()
    if not 1 <= len(password) <= 128:
        raise HTTPException(401, "Check sign-in details")
    with closing(database()) as db:
        row = db.execute("SELECT salt,digest FROM accounts WHERE id=? AND digest IS NOT NULL", (key,)).fetchone()
    salt, expected = row or (bytes(16), bytes(32))
    digest = password_hash(password, salt)
    if not hmac.compare_digest(expected, digest) or not row:
        raise HTTPException(401, "Check sign-in details")
    return {"token": issue(key), "new_account": False}


@router.post("/set-password")
def set_password(payload: Password, request: Request):
    token = request.headers.get("X-Demo-Profile", "")
    key = identity(token)
    if not key or not (active() or preview()) or key.startswith("sample-") != preview():
        raise HTTPException(401, "Verify again")
    password = unicodedata.normalize("NFC", payload.password.get_secret_value())
    if not 10 <= len(password) <= 128 or not password.strip():
        raise HTTPException(400, "Choose 10 to 128 characters")
    limited(request, key, "set-password")
    with lock:
        if grants.pop(token, 0) <= time.monotonic():
            raise HTTPException(401, "Verify again")
    salt = secrets.token_bytes(16)
    digest = password_hash(password, salt)
    with closing(database()) as db, db:
        db.execute("UPDATE accounts SET salt=?,digest=? WHERE id=?", (salt, digest, key))
    with lock:
        for old, (owner, _) in list(sessions.items()):
            if owner == key and old != token:
                del sessions[old]
                grants.pop(old, None)
    return {"ok": True}
