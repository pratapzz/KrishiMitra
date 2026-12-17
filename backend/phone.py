"""Twilio Verify. The SMS provider generates, delivers and checks codes."""
import hashlib
import hmac
import os
import re
import secrets
import time
from collections import deque
from threading import Lock

import httpx
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

router = APIRouter(prefix="/api/auth")
lock = Lock()
sessions = {}
attempts = deque()


def credentials():
    return tuple(os.getenv(k, "").strip() for k in
                 ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_VERIFY_SERVICE_SID"))


def active():
    return all(credentials())


def identity(token):
    with lock:
        key, expiry = sessions.get(token, ("", 0))
        return key if time.monotonic() < expiry else ""


class Login(BaseModel):
    phone: str
    code: str = ""


@router.get("/status")
def status():
    return {"enabled": active(), "guest": not any(credentials())}


@router.post("/logout")
def logout(request: Request):
    with lock:
        sessions.pop(request.headers.get("X-Demo-Profile", ""), None)
    return {"ok": True}


@router.post("/send")
@router.post("/verify")
def verify(payload: Login, request: Request):
    sending = request.url.path.endswith("/send")
    sid, secret, service = credentials()
    if not active():
        raise HTTPException(503, "SMS unavailable")
    if not re.fullmatch(r"[6-9][0-9]{9}", payload.phone) or (
        not sending and not re.fullmatch(r"[0-9]{4,10}", payload.code)
    ):
        raise HTTPException(400, "Check number or code")
    now = time.monotonic()
    ip = request.client.host if request.client else ""
    number = "+91" + payload.phone
    key = hmac.new(secret.encode(), number.encode(), hashlib.sha256).hexdigest()
    with lock:
        while attempts and attempts[0][0] < now - 600:
            attempts.popleft()
        recent = [t for t, k, _, s in attempts if k == key and s == sending]
        if (len(recent) >= (3 if sending else 6) or
                (sending and recent and now - recent[-1] < 60) or
                sum(addr == ip for _, _, addr, _ in attempts) >= 20 or len(attempts) >= 100):
            raise HTTPException(429, "Try later")
        attempts.append((now, key, ip, sending))
    action = "Verifications" if sending else "VerificationCheck"
    data = {"To": number, **({"Channel": "sms"} if sending else {"Code": payload.code})}
    try:
        response = httpx.post(f"https://verify.twilio.com/v2/Services/{service}/{action}",
                              auth=(sid, secret), data=data, timeout=12)
        result = response.json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(503, "SMS unavailable") from None
    if not response.is_success or result.get("status") != ("pending" if sending else "approved"):
        raise HTTPException(400 if not sending else 503, "Could not verify")
    if sending:
        return {"sent": True}
    token = secrets.token_hex(32)
    with lock:
        for old, (_, expiry) in list(sessions.items()):
            if expiry <= now:
                del sessions[old]
        sessions[token] = ("verified-" + key, now + 86400)
    return {"token": token}
