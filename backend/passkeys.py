"""Device-verified accounts. The phone number is a label, never proof of SIM ownership."""
from contextlib import closing
import hashlib
import json
import os
import secrets
import threading
import time
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
import webauthn
from webauthn.helpers.exceptions import WebAuthnException
from webauthn.helpers.structs import AuthenticatorSelectionCriteria, ResidentKeyRequirement, UserVerificationRequirement
from backend import phone

router = APIRouter(prefix="/api/auth/passkey")
pending = {}
lock = threading.Lock()
required = UserVerificationRequirement.REQUIRED


class Start(BaseModel):
    phone: str = Field(pattern=r"^[6-9][0-9]{9}$")
    is_registration: bool = Field(alias="register")


class Finish(BaseModel):
    ticket: str
    credential: dict


def origin_for(request):
    if any(phone.credentials()):
        raise HTTPException(403, "SMS authentication required")
    origin = request.headers.get("origin", "")
    configured = os.getenv("KRISHIMITRA_ORIGIN", "").rstrip("/")
    if not origin or origin not in {configured, "http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173", "http://127.0.0.1:8775", "http://localhost:8775"}:
        raise HTTPException(403, "Unknown origin")
    return origin


@router.post("/start")
def start(data: Start, request: Request):
    origin = origin_for(request)
    rp = urlsplit(origin).hostname
    number = hashlib.sha256(data.phone.encode()).digest()
    phone.limited(request, number, "passkey")
    uid = secrets.token_bytes(32)
    if data.is_registration:
        opts = webauthn.generate_registration_options(
            rp_id=rp, rp_name="KrishiMitra", user_name=f"••••{data.phone[-4:]} · {uid.hex()[:5]}",
            user_id=uid, authenticator_selection=AuthenticatorSelectionCriteria(
                resident_key=ResidentKeyRequirement.REQUIRED, user_verification=required))
    else:
        opts = webauthn.generate_authentication_options(rp_id=rp, user_verification=required)
    ticket = secrets.token_hex(32)
    now = time.monotonic()
    with lock:
        for key, item in list(pending.items()):
            if item[0] < now:
                del pending[key]
        pending[ticket] = (now+120, origin, opts.challenge, number, uid, data.is_registration)
    return {"ticket":ticket, "options":json.loads(webauthn.options_to_json(opts))}


@router.post("/finish")
def finish(data: Finish, request: Request):
    origin = origin_for(request)
    with lock:
        item = pending.pop(data.ticket, None)
    if not item or time.monotonic() > item[0] or item[1] != origin:
        raise HTTPException(400, "Expired challenge")
    _, _, challenge, number, uid, register = item
    args = dict(credential=data.credential, expected_challenge=challenge, expected_origin=origin,
                expected_rp_id=urlsplit(origin).hostname, require_user_verification=True)
    with closing(phone.database()) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS passkeys (
            id BLOB PRIMARY KEY, uid BLOB UNIQUE, label BLOB, public_key BLOB, counter INTEGER)""")
        try:
            if register:
                result = webauthn.verify_registration_response(**args)
                db.execute("INSERT OR IGNORE INTO passkeys VALUES (?,?,?,?,?)",
                           (result.credential_id, uid, hashlib.sha256(uid+number).digest(),
                            result.credential_public_key, result.sign_count))
                if not db.total_changes:
                    raise HTTPException(409, "Already registered")
            else:
                cid = webauthn.base64url_to_bytes(data.credential["rawId"])
                row = db.execute("SELECT uid,label,public_key,counter FROM passkeys WHERE id=?", (cid,)).fetchone()
                if not row:
                    raise HTTPException(401, "Unknown passkey")
                uid, label, public, counter = row
                result = webauthn.verify_authentication_response(
                    **args, credential_public_key=public, credential_current_sign_count=counter)
                if not secrets.compare_digest(label, hashlib.sha256(uid+number).digest()):
                    raise HTTPException(401, "Incorrect number")
                db.execute("UPDATE passkeys SET counter=max(counter,?) WHERE id=?", (result.new_sign_count, cid))
        except (WebAuthnException, KeyError, ValueError, TypeError, AttributeError):
            raise HTTPException(400, "Invalid credential") from None
    return {"token":phone.issue("passkey-"+uid.hex())}
