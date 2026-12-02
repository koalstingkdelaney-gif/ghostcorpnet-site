"""Owner-authenticated, same-origin Quest gateway.

The browser receives only a short-lived HttpOnly owner session. OAuth client
secrets and the shared backend token remain server-side. Sessions are revocable,
owner identity is checked against both the exact GitHub login and a verified
owner email, and every private world route fails closed.
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from pathlib import Path
from urllib.parse import urlencode, urlparse

import httpx
from fastapi import APIRouter, Header, HTTPException, Request, Response
from fastapi.responses import RedirectResponse

router = APIRouter()
DB_PATH = Path(os.getenv("GHOSTCORP_DB_PATH", "data/ghostcorp.db"))
SESSION_COOKIE = "__Host-ghostcorp_owner"
STATE_COOKIE = "__Host-ghostcorp_oauth_state"
SESSION_TTL = 8 * 60 * 60
STATE_TTL = 10 * 60


def _settings():
    return {
        "client_id": os.getenv("GITHUB_OAUTH_CLIENT_ID", "").strip(),
        "client_secret": os.getenv("GITHUB_OAUTH_CLIENT_SECRET", "").strip(),
        "owner_login": os.getenv("GHOSTCORP_OWNER_GITHUB_LOGIN", "").strip().lower(),
        "owner_email": os.getenv("GHOSTCORP_OWNER_EMAIL", "").strip().lower(),
        "session_secret": os.getenv("GHOSTCORP_SESSION_SECRET", ""),
        "public_origin": os.getenv("GHOSTCORP_PUBLIC_ORIGIN", "").rstrip("/"),
    }


def configured() -> bool:
    s = _settings()
    parsed = urlparse(s["public_origin"])
    return bool(
        s["client_id"]
        and s["client_secret"]
        and s["owner_login"]
        and s["owner_email"]
        and len(s["session_secret"]) >= 32
        and parsed.scheme == "https"
        and parsed.netloc
        and not parsed.username
        and not parsed.password
        and not parsed.path
        and not parsed.query
        and not parsed.fragment
    )


def _session_connection():
    if str(DB_PATH) != ":memory:":
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.execute("PRAGMA busy_timeout=20000")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS owner_sessions (
          session_id TEXT PRIMARY KEY,
          expires_at INTEGER NOT NULL,
          revoked_at INTEGER NOT NULL DEFAULT 0
        )
    """)
    conn.commit()
    return conn


def _b64(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode().rstrip("=")


def _unb64(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def _sign(payload: dict) -> str:
    secret = _settings()["session_secret"]
    body = _b64(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode())
    signature = _b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())
    return body + "." + signature


def _verify(token: str, purpose: str) -> dict | None:
    if not token or len(token) > 4096 or not configured():
        return None
    try:
        body, signature = token.split(".", 1)
        secret = _settings()["session_secret"]
        expected = _b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected):
            return None
        payload = json.loads(_unb64(body))
        if not isinstance(payload, dict) or payload.get("purpose") != purpose:
            return None
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return payload
    except (ValueError, TypeError, json.JSONDecodeError):
        return None


def issue_state() -> tuple[str, str]:
    s = _settings()
    if not configured():
        raise HTTPException(status_code=503, detail="Owner sign-in is not configured")
    state = secrets.token_urlsafe(32)
    cookie = _sign({"purpose": "oauth_state", "state": state, "exp": int(time.time()) + STATE_TTL})
    callback = s["public_origin"] + "/auth/github/callback"
    params = urlencode({
        "client_id": s["client_id"],
        "redirect_uri": callback,
        "scope": "read:user user:email",
        "state": state,
        "allow_signup": "false",
    })
    return "https://github.com/login/oauth/authorize?" + params, cookie


def _issue_session(login: str) -> tuple[str, str]:
    s = _settings()
    if not configured() or not hmac.compare_digest(login.lower(), s["owner_login"]):
        raise HTTPException(status_code=403, detail="Owner identity is not authorized")
    csrf = secrets.token_urlsafe(32)
    session_id = secrets.token_urlsafe(24)
    expires = int(time.time()) + SESSION_TTL
    conn = _session_connection()
    try:
        conn.execute(
            "INSERT INTO owner_sessions(session_id,expires_at,revoked_at) VALUES(?,?,0)",
            (session_id, expires),
        )
        conn.commit()
    finally:
        conn.close()
    token = _sign({
        "purpose": "owner_session",
        "login": login.lower(),
        "csrf": csrf,
        "sid": session_id,
        "exp": expires,
    })
    return token, csrf


def read_session(cookie: str) -> dict | None:
    data = _verify(cookie, "owner_session")
    if not data:
        return None
    s = _settings()
    login = str(data.get("login", "")).lower()
    session_id = str(data.get("sid", ""))
    csrf = str(data.get("csrf", ""))
    if not session_id or not csrf or not hmac.compare_digest(login, s["owner_login"]):
        return None
    conn = _session_connection()
    try:
        row = conn.execute(
            "SELECT expires_at,revoked_at FROM owner_sessions WHERE session_id=?",
            (session_id,),
        ).fetchone()
    except sqlite3.Error:
        return None
    finally:
        conn.close()
    if not row or row[1] or int(row[0]) < int(time.time()):
        return None
    return data


def session_login(request: Request) -> str | None:
    token = request.cookies.get(SESSION_COOKIE, "")
    session = read_session(token)
    return session["login"] if session else None


def _clear_auth_cookies(response: Response) -> Response:
    response.delete_cookie(SESSION_COOKIE, path="/", secure=True, httponly=True, samesite="lax")
    response.delete_cookie(STATE_COOKIE, path="/", secure=True, httponly=True, samesite="lax")
    return response


@router.get("/auth/status")
def auth_status():
    return {"configured": configured(), "provider": "github", "owner_session": "revocable"}


@router.get("/auth/github/start")
def github_start():
    authorization_url, state_cookie = issue_state()
    response = RedirectResponse(authorization_url, status_code=302)
    response.set_cookie(STATE_COOKIE, state_cookie, max_age=STATE_TTL, httponly=True,
                        secure=True, samesite="lax", path="/")
    return response


@router.get("/auth/github/callback")
async def github_callback(request: Request):
    if not configured():
        raise HTTPException(status_code=503, detail="Owner sign-in is not configured")
    s = _settings()
    state = request.query_params.get("state", "")
    state_data = _verify(request.cookies.get(STATE_COOKIE, ""), "oauth_state")
    code = request.query_params.get("code", "")
    if not state or not state_data or not hmac.compare_digest(str(state_data.get("state", "")), state):
        raise HTTPException(status_code=400, detail="OAuth state validation failed")
    if not code or len(code) > 2048:
        raise HTTPException(status_code=400, detail="Invalid OAuth authorization code")

    callback = s["public_origin"] + "/auth/github/callback"
    async with httpx.AsyncClient(timeout=12.0, follow_redirects=False) as client:
        token_response = await client.post(
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data={
                "client_id": s["client_id"],
                "client_secret": s["client_secret"],
                "code": code,
                "redirect_uri": callback,
                "state": state,
            },
        )
        token_response.raise_for_status()
        access_token = token_response.json().get("access_token")
        if not access_token:
            raise HTTPException(status_code=401, detail="GitHub authorization failed")
        headers = {
            "Authorization": "Bearer " + access_token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        user_response = await client.get("https://api.github.com/user", headers=headers)
        user_response.raise_for_status()
        user = user_response.json()
        emails_response = await client.get("https://api.github.com/user/emails", headers=headers)
        emails_response.raise_for_status()
        emails = emails_response.json()

    login = str(user.get("login", "")).strip().lower()
    verified_owner_email = any(
        isinstance(item, dict)
        and str(item.get("email", "")).strip().lower() == s["owner_email"]
        and item.get("verified") is True
        for item in (emails if isinstance(emails, list) else [])
    )
    if not login or not hmac.compare_digest(login, s["owner_login"]) or not verified_owner_email:
        raise HTTPException(status_code=403, detail="GitHub account and verified owner email do not match the configured owner")

    session_token, _ = _issue_session(login)
    response = RedirectResponse(s["public_origin"] + "/vr/", status_code=303)
    response.delete_cookie(STATE_COOKIE, path="/")
    response.set_cookie(SESSION_COOKIE, session_token, max_age=SESSION_TTL,
                        httponly=True, secure=True, samesite="lax", path="/")
    return response


@router.get("/auth/me")
def auth_me(request: Request):
    session = read_session(request.cookies.get(SESSION_COOKIE, ""))
    if not session:
        return {"authenticated": False}
    return {
        "authenticated": True,
        "login": session["login"],
        "csrf_token": session["csrf"],
        "expires_at": session["exp"],
    }


@router.post("/auth/logout")
def auth_logout(
    request: Request,
    response: Response,
    x_csrf_token: str = Header(default="", alias="X-CSRF-Token"),
):
    token = request.cookies.get(SESSION_COOKIE, "")
    session = read_session(token)
    if session:
        origin = request.headers.get("origin", "").rstrip("/")
        expected_origin = _settings()["public_origin"]
        if not origin or not hmac.compare_digest(origin, expected_origin):
            raise HTTPException(status_code=403, detail="Same-origin request required")
        if not hmac.compare_digest(x_csrf_token, session["csrf"]):
            raise HTTPException(status_code=403, detail="CSRF validation failed")
        conn = _session_connection()
        try:
            conn.execute("UPDATE owner_sessions SET revoked_at=? WHERE session_id=?",
                         (int(time.time()), session["sid"]))
            conn.commit()
        finally:
            conn.close()
    return _clear_auth_cookies(Response(content=json.dumps({"ok": True}), media_type="application/json"))


def _require_owner(request: Request) -> dict:
    session = read_session(request.cookies.get(SESSION_COOKIE, ""))
    if not session:
        raise HTTPException(status_code=401, detail="Owner sign-in required")
    return session


@router.get("/api/vr/session")
def vr_session(request: Request):
    session = _require_owner(request)
    return {"authenticated": True, "role": "owner", "login": session["login"]}


@router.get("/api/vr/world/snapshot")
def vr_world_snapshot(request: Request):
    _require_owner(request)
    if not DB_PATH.exists():
        raise HTTPException(status_code=503, detail="World database is not initialized")
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT entity_id,entity_type,data,revision,updated_at FROM world_state "
            "WHERE entity_type IN ('world','scene') ORDER BY entity_id"
        ).fetchall()
        cursor = conn.execute("SELECT COALESCE(MAX(seq),0) AS seq FROM events").fetchone()[0]
    except sqlite3.Error as exc:
        raise HTTPException(status_code=503, detail="World snapshot is unavailable") from exc
    finally:
        conn.close()
    entities = [{
        "entity_id": row["entity_id"],
        "entity_type": row["entity_type"],
        "data": json.loads(row["data"]),
        "revision": row["revision"],
        "updated_at": row["updated_at"],
    } for row in rows]
    return {"schema_version": 1, "entities": entities, "count": len(entities), "event_cursor": cursor}


@router.get("/api/vr/events")
def vr_events(request: Request, after: int = 0, limit: int = 100):
    _require_owner(request)
    if not DB_PATH.exists():
        raise HTTPException(status_code=503, detail="World database is not initialized")
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT seq,event_id,event_type,actor,correlation_id,schema_version,payload,created_at "
            "FROM events WHERE seq>? ORDER BY seq LIMIT ?",
            (max(0, after), max(1, min(limit, 200))),
        ).fetchall()
    except sqlite3.Error as exc:
        raise HTTPException(status_code=503, detail="World events are unavailable") from exc
    finally:
        conn.close()
    return {"items": [{
        "seq": row["seq"],
        "event_id": row["event_id"],
        "event_type": row["event_type"],
        "actor": row["actor"],
        "correlation_id": row["correlation_id"],
        "schema_version": row["schema_version"],
        "payload": json.loads(row["payload"]),
        "created_at": row["created_at"],
    } for row in rows]}
