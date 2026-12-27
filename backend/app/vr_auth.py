"""Owner-authenticated, same-origin Quest gateway.

The Quest client receives only an HttpOnly session cookie, never the backend
bearer token. Configure a GitHub OAuth App and the environment variables listed
in backend/README.md before enabling this router in production.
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
from urllib.parse import urlencode
from typing import Literal

from cryptography.fernet import Fernet, InvalidToken
from pydantic import BaseModel, Field

import httpx
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import RedirectResponse

router = APIRouter()
DB_PATH = Path(os.getenv("GHOSTCORP_DB_PATH", "data/ghostcorp.db"))
CLIENT_ID = os.getenv("GITHUB_OAUTH_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("GITHUB_OAUTH_CLIENT_SECRET", "")
OWNER_LOGIN = os.getenv("GHOSTCORP_OWNER_GITHUB_LOGIN", "").strip().lower()
SESSION_SECRET = os.getenv("GHOSTCORP_SESSION_SECRET", "")
PUBLIC_ORIGIN = os.getenv("GHOSTCORP_PUBLIC_ORIGIN", "").rstrip("/")
SESSION_COOKIE = "__Host-ghostcorp_owner"
STATE_COOKIE = "__Host-ghostcorp_oauth_state"
SESSION_TTL = 8 * 60 * 60


def configured() -> bool:
    return all((CLIENT_ID, CLIENT_SECRET, OWNER_LOGIN, SESSION_SECRET, PUBLIC_ORIGIN.startswith("https://")))


def db():
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.row_factory = sqlite3.Row
    return conn


def b64(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode().rstrip("=")


def sign_session(login: str, expires: int) -> str:
    payload = b64(json.dumps({"login": login, "exp": expires}, separators=(",", ":")).encode())
    signature = hmac.new(SESSION_SECRET.encode(), payload.encode(), hashlib.sha256).digest()
    return payload + "." + b64(signature)


def session_login(request: Request) -> str | None:
    if not SESSION_SECRET:
        return None
    token = request.cookies.get(SESSION_COOKIE, "")
    try:
        payload, signature = token.split(".", 1)
        expected = b64(hmac.new(SESSION_SECRET.encode(), payload.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected):
            return None
        data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        if int(data.get("exp", 0)) < int(time.time()):
            return None
        login = str(data.get("login", "")).lower()
        return login if login == OWNER_LOGIN and OWNER_LOGIN else None
    except Exception:
        return None


@router.get("/auth/status")
def auth_status():
    return {"configured": configured(), "provider": "github"}


@router.get("/auth/github/start")
def github_start():
    if not configured():
        raise HTTPException(status_code=503, detail="Owner sign-in is not configured")
    state = secrets.token_urlsafe(32)
    callback = PUBLIC_ORIGIN + "/auth/github/callback"
    params = urlencode({"client_id": CLIENT_ID, "redirect_uri": callback, "scope": "read:user", "state": state})
    response = RedirectResponse("https://github.com/login/oauth/authorize?" + params, status_code=302)
    response.set_cookie(STATE_COOKIE, state, max_age=600, httponly=True, secure=True, samesite="lax", path="/")
    return response


@router.get("/auth/github/callback")
async def github_callback(request: Request):
    if not configured():
        raise HTTPException(status_code=503, detail="Owner sign-in is not configured")
    state = request.query_params.get("state", "")
    saved_state = request.cookies.get(STATE_COOKIE, "")
    code = request.query_params.get("code", "")
    if not state or not saved_state or not hmac.compare_digest(state, saved_state) or not code:
        raise HTTPException(status_code=400, detail="OAuth state validation failed")
    callback = PUBLIC_ORIGIN + "/auth/github/callback"
    async with httpx.AsyncClient(timeout=12.0) as client:
        token_response = await client.post(
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data={"client_id": CLIENT_ID, "client_secret": CLIENT_SECRET, "code": code, "redirect_uri": callback},
        )
        token_response.raise_for_status()
        access_token = token_response.json().get("access_token")
        if not access_token:
            raise HTTPException(status_code=401, detail="GitHub authorization failed")
        user_response = await client.get(
            "https://api.github.com/user",
            headers={"Authorization": "Bearer " + access_token, "Accept": "application/vnd.github+json"},
        )
        user_response.raise_for_status()
        login = str(user_response.json().get("login", "")).lower()
    if not hmac.compare_digest(login, OWNER_LOGIN):
        raise HTTPException(status_code=403, detail="This GitHub account is not authorized as the GhostCorp owner")
    response = RedirectResponse(PUBLIC_ORIGIN + "/vr/", status_code=303)
    response.delete_cookie(STATE_COOKIE, path="/")
    response.set_cookie(
        SESSION_COOKIE, sign_session(login, int(time.time()) + SESSION_TTL),
        max_age=SESSION_TTL, httponly=True, secure=True, samesite="lax", path="/",
    )
    return response


@router.get("/auth/me")
def auth_me(request: Request):
    login = session_login(request)
    return {"authenticated": bool(login), "login": login if login else None}


@router.post("/auth/logout")
def auth_logout():
    response = Response(content=json.dumps({"ok": True}), media_type="application/json")
    response.delete_cookie(SESSION_COOKIE, path="/")
    return response


class ConversationMessage(BaseModel):
    role: Literal["system", "developer", "user", "assistant", "tool"]
    content: str = Field(min_length=1, max_length=12000)


class ConversationImport(BaseModel):
    source: Literal["ghostcorp", "chatgpt_export", "other"]
    external_id: str = Field(min_length=1, max_length=200)
    title: str = Field(min_length=1, max_length=300)
    started_at: str | None = Field(default=None, max_length=80)
    messages: list[ConversationMessage] = Field(min_length=1, max_length=500)


def archive_cipher():
    key = os.getenv("GHOSTCORP_ARCHIVE_ENCRYPTION_KEY", "")
    if not key:
        return None
    try:
        return Fernet(key.encode())
    except (ValueError, TypeError):
        return None


def owner_archive_login(request: Request) -> str:
    login = session_login(request)
    if not login:
        raise HTTPException(status_code=401, detail="Owner sign-in required")
    return login


def require_same_origin(request: Request) -> None:
    if not PUBLIC_ORIGIN:
        raise HTTPException(status_code=503, detail="Owner mutation origin is not configured")
    origin = request.headers.get("origin", "").rstrip("/")
    if not origin or not hmac.compare_digest(origin, PUBLIC_ORIGIN):
        raise HTTPException(status_code=403, detail="Same-origin owner mutation required")


@router.post("/api/vr/conversations", status_code=201)
def import_conversation(body: ConversationImport, request: Request, response: Response):
    login = owner_archive_login(request)
    require_same_origin(request)
    cipher = archive_cipher()
    if cipher is None:
        raise HTTPException(status_code=503, detail="Encrypted conversation archive is not configured")
    title = body.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Conversation title cannot be blank")
    messages = [item.model_dump() for item in body.messages]
    archive_data = {"external_id": body.external_id, "title": title,
                    "started_at": body.started_at, "messages": messages}
    plaintext = json.dumps(archive_data, ensure_ascii=False, separators=(",", ":"))
    plaintext_bytes = plaintext.encode("utf-8")
    if len(plaintext_bytes) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Conversation exceeds the 5 MiB import limit")
    content_hash = hashlib.sha256(plaintext_bytes).hexdigest()
    external_id_hash = hashlib.sha256((body.source + "\\0" + body.external_id).encode("utf-8")).hexdigest()
    encrypted = cipher.encrypt(plaintext_bytes).decode("ascii")
    conversation_id = secrets.token_urlsafe(18)
    now = time.time()
    conn = db()
    try:
        conn.execute("BEGIN IMMEDIATE")
        existing = conn.execute(
            "SELECT id,content_sha256,message_count,created_at FROM conversations WHERE source=? AND external_id_hash=?",
            (body.source, external_id_hash)
        ).fetchone()
        if existing:
            if not hmac.compare_digest(existing["content_sha256"], content_hash):
                raise HTTPException(status_code=409, detail="This source conversation ID already exists with different content")
            response.status_code = 200
            return {"conversation_id": existing["id"], "duplicate": True,
                    "message_count": existing["message_count"], "created_at": existing["created_at"]}
        conn.execute(
            """INSERT INTO conversations(id,source,external_id_hash,message_count,
               content_sha256,ciphertext,created_at) VALUES(?,?,?,?,?,?,?)""",
            (conversation_id, body.source, external_id_hash, len(messages), content_hash, encrypted, now)
        )
        event_id, correlation_id = secrets.token_hex(16), secrets.token_hex(16)
        conn.execute(
            """INSERT INTO events(event_id,event_type,actor,correlation_id,schema_version,payload,created_at)
               VALUES(?,?,?,?,?,?,?)""",
            (event_id, "ConversationImported", login, correlation_id, 1,
             json.dumps({"conversation_id": conversation_id, "source": body.source,
                         "message_count": len(messages), "content_sha256": content_hash}),
             now)
        )
        conn.commit()
    finally:
        conn.close()
    return {"conversation_id": conversation_id, "duplicate": False,
            "message_count": len(messages), "created_at": now}


@router.get("/api/vr/conversations")
def list_conversations(request: Request, limit: int = 50, offset: int = 0):
    owner_archive_login(request)
    limit = max(1, min(limit, 100))
    offset = max(0, offset)
    conn = db()
    try:
        rows = conn.execute(
            """SELECT id,source,message_count,content_sha256,ciphertext,created_at
               FROM conversations ORDER BY created_at DESC,id LIMIT ? OFFSET ?""",
            (limit, offset)
        ).fetchall()
        total = conn.execute("SELECT COUNT(*) AS n FROM conversations").fetchone()["n"]
    finally:
        conn.close()
    cipher = archive_cipher()
    if cipher is None:
        raise HTTPException(status_code=503, detail="Encrypted conversation archive is not configured")
    items = []
    for row in rows:
        try:
            archive_data = json.loads(cipher.decrypt(row["ciphertext"].encode("ascii")))
        except (InvalidToken, ValueError, json.JSONDecodeError):
            raise HTTPException(status_code=503, detail="Archive key does not match stored conversation data")
        items.append({
            "id": row["id"], "source": row["source"], "title": archive_data["title"],
            "external_id": archive_data["external_id"], "started_at": archive_data["started_at"],
            "message_count": row["message_count"], "content_sha256": row["content_sha256"],
            "created_at": row["created_at"]
        })
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/api/vr/conversations/{conversation_id}")
def get_conversation(conversation_id: str, request: Request):
    owner_archive_login(request)
    cipher = archive_cipher()
    if cipher is None:
        raise HTTPException(status_code=503, detail="Encrypted conversation archive is not configured")
    conn = db()
    try:
        row = conn.execute("SELECT * FROM conversations WHERE id=?", (conversation_id,)).fetchone()
    finally:
        conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Conversation not found")
    try:
        plaintext = cipher.decrypt(row["ciphertext"].encode("ascii"))
        archive_data = json.loads(plaintext)
    except (InvalidToken, ValueError, json.JSONDecodeError):
        raise HTTPException(status_code=503, detail="Archive key does not match stored conversation data")
    return {"conversation": {
        "id": row["id"], "source": row["source"],
        "external_id": archive_data["external_id"], "title": archive_data["title"],
        "started_at": archive_data["started_at"], "message_count": row["message_count"],
        "content_sha256": row["content_sha256"], "created_at": row["created_at"]
    }, "messages": archive_data["messages"]}


@router.delete("/api/vr/conversations/{conversation_id}")
def delete_conversation(conversation_id: str, request: Request):
    login = owner_archive_login(request)
    require_same_origin(request)
    now = time.time()
    conn = db()
    try:
        cur = conn.execute("DELETE FROM conversations WHERE id=?", (conversation_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Conversation not found")
        conn.execute(
            """INSERT INTO events(event_id,event_type,actor,correlation_id,schema_version,payload,created_at)
               VALUES(?,?,?,?,?,?,?)""",
            (secrets.token_hex(16), "ConversationDeleted", login, secrets.token_hex(16), 1,
             json.dumps({"conversation_id": conversation_id}), now)
        )
        conn.commit()
    finally:
        conn.close()
    return {"deleted": True, "conversation_id": conversation_id}


@router.get("/api/vr/session")
def vr_session(request: Request):
    login = session_login(request)
    if not login:
        raise HTTPException(status_code=401, detail="Owner sign-in required")
    return {"authenticated": True, "role": "owner"}


@router.get("/api/vr/world/snapshot")
def vr_world_snapshot(request: Request):
    if not session_login(request):
        raise HTTPException(status_code=401, detail="Owner sign-in required")
    if not DB_PATH.exists():
        raise HTTPException(status_code=503, detail="World database is not initialized")
    conn = db()
    try:
        rows = conn.execute(
            "SELECT entity_id,entity_type,data,revision,updated_at FROM world_state "
            "WHERE entity_type IN ('world','scene') ORDER BY entity_id"
        ).fetchall()
        cursor = conn.execute("SELECT COALESCE(MAX(seq),0) AS seq FROM events").fetchone()["seq"]
    finally:
        conn.close()
    entities = [{
        "entity_id": row["entity_id"], "entity_type": row["entity_type"],
        "data": json.loads(row["data"]), "revision": row["revision"], "updated_at": row["updated_at"]
    } for row in rows]
    return {"schema_version": 1, "entities": entities, "count": len(entities), "event_cursor": cursor}


@router.get("/api/vr/events")
def vr_events(request: Request, after: int = 0, limit: int = 100):
    if not session_login(request):
        raise HTTPException(status_code=401, detail="Owner sign-in required")
    if not DB_PATH.exists():
        raise HTTPException(status_code=503, detail="World database is not initialized")
    conn = db()
    try:
        rows = conn.execute(
            "SELECT seq,event_id,event_type,actor,correlation_id,schema_version,payload,created_at "
            "FROM events WHERE seq>? ORDER BY seq LIMIT ?",
            (max(0, after), max(1, min(limit, 200)))
        ).fetchall()
    finally:
        conn.close()
    return {"items": [{
        **{k: row[k] for k in ("seq", "event_id", "event_type", "actor", "correlation_id", "schema_version", "created_at")},
        "payload": json.loads(row["payload"])
    } for row in rows]}
