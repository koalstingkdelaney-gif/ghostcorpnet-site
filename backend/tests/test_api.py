import importlib
import os
import time


def load_app(monkeypatch, tmp_path):
    monkeypatch.setenv("GHOSTCORP_API_TOKEN", "test-secret-token")
    monkeypatch.setenv("GHOSTCORP_DB_PATH", str(tmp_path / "test.db"))
    import app.vr_auth as vr_auth
    importlib.reload(vr_auth)
    import app.main as main
    importlib.reload(main)
    main.init_db()
    from fastapi.testclient import TestClient
    return TestClient(main.app), main, vr_auth


def headers():
    return {"Authorization": "Bearer test-secret-token"}


def owner_env(monkeypatch):
    monkeypatch.setenv("GITHUB_OAUTH_CLIENT_ID", "test-client")
    monkeypatch.setenv("GITHUB_OAUTH_CLIENT_SECRET", "test-oauth-secret")
    monkeypatch.setenv("GHOSTCORP_OWNER_GITHUB_LOGIN", "founder-test")
    monkeypatch.setenv("GHOSTCORP_OWNER_EMAIL", "founder@example.invalid")
    monkeypatch.setenv("GHOSTCORP_SESSION_SECRET", "test-session-secret-long-enough-for-ci")
    monkeypatch.setenv("GHOSTCORP_PUBLIC_ORIGIN", "https://ghostcorp.example")


def owner_cookie(vr_auth):
    token, csrf = vr_auth._issue_session("founder-test")
    return {"__Host-ghostcorp_owner": token}, csrf


def test_health_and_auth(monkeypatch, tmp_path):
    client, _, _ = load_app(monkeypatch, tmp_path)
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/api/v1/status").status_code == 401
    assert client.get("/api/v1/status", headers=headers()).status_code == 200


def test_task_checkpoint_persists_and_emits_event(monkeypatch, tmp_path):
    client, _, _ = load_app(monkeypatch, tmp_path)
    created = client.post("/api/v1/tasks", headers=headers(), json={"title": "Build world scene", "payload": {"scene": "atrium"}})
    assert created.status_code == 201
    task_id = created.json()["id"]
    saved = client.put(f"/api/v1/tasks/{task_id}/checkpoint", headers=headers(),
                       json={"checkpoint": {"step": "geometry", "done": 3}, "status": "running"})
    assert saved.status_code == 200
    item = client.get("/api/v1/tasks", headers=headers()).json()["items"][0]
    assert item["checkpoint"]["step"] == "geometry"
    events = client.get("/api/v1/events", headers=headers()).json()["items"]
    assert [e["event_type"] for e in events] == ["TaskCreated", "TaskCheckpointed"]


def test_world_revision_and_agent_state(monkeypatch, tmp_path):
    client, _, _ = load_app(monkeypatch, tmp_path)
    first = client.put("/api/v1/world/entities/scene:atrium", headers=headers(),
                       json={"entity_type": "scene", "data": {"objects": []}})
    second = client.put("/api/v1/world/entities/scene:atrium", headers=headers(),
                        json={"entity_type": "scene", "data": {"objects": [{"id": "core"}]}})
    assert first.json()["revision"] == 1
    assert second.json()["revision"] == 2
    assert client.get("/api/v1/world/entities/scene:atrium", headers=headers()).json()["data"]["objects"][0]["id"] == "core"
    assert client.put("/api/v1/agents/jarvis", headers=headers(),
                      json={"status": "idle", "data": {"mode": "local-first"}}).status_code == 200


def test_world_scene_objects_revisions_and_conflict(monkeypatch, tmp_path):
    client, _, _ = load_app(monkeypatch, tmp_path)
    created = client.post("/api/v1/world/scenes", headers=headers(),
                          json={"name": "Central Atrium", "description": "Main headquarters"})
    assert created.status_code == 201
    scene_id = created.json()["scene_id"]
    assert created.json()["revision"] == 1

    obj = {"object_id": "central-core", "asset": "assets/core.glb",
           "position": [0, 1, 0], "rotation": [0, 0, 0], "scale": [1, 1, 1],
           "properties": {"interactive": True}}
    placed = client.put(f"/api/v1/world/scenes/{scene_id}/objects/central-core",
                        headers=headers(), json={"object": obj, "expected_revision": 1})
    assert placed.status_code == 200
    assert placed.json()["revision"] == 2

    stale = client.put(f"/api/v1/world/scenes/{scene_id}/objects/central-core",
                       headers=headers(), json={"object": obj, "expected_revision": 1})
    assert stale.status_code == 409

    scene = client.get(f"/api/v1/world/scenes/{scene_id}", headers=headers()).json()
    assert scene["revision"] == 2
    assert scene["data"]["objects"][0]["object_id"] == "central-core"

    deleted = client.delete(f"/api/v1/world/scenes/{scene_id}/objects/central-core",
                            headers=headers(), params={"expected_revision": 2})
    assert deleted.status_code == 200
    assert deleted.json()["revision"] == 3

    snapshot = client.get("/api/v1/world/snapshot", headers=headers()).json()
    assert snapshot["schema_version"] == 1
    assert any(item["entity_id"] == f"scene:{scene_id}" for item in snapshot["entities"])


def test_quest_gateway_is_private_by_default(monkeypatch, tmp_path):
    client, _, _ = load_app(monkeypatch, tmp_path)
    assert client.get("/auth/me").json()["authenticated"] is False
    assert client.get("/api/vr/session").status_code == 401
    assert client.get("/api/vr/world/snapshot").status_code == 401
    assert client.get("/api/vr/events").status_code == 401


def test_quest_gateway_requires_verified_owner_email_configuration(monkeypatch, tmp_path):
    owner_env(monkeypatch)
    monkeypatch.delenv("GHOSTCORP_OWNER_EMAIL")
    client, _, _ = load_app(monkeypatch, tmp_path)
    assert client.get("/auth/status").json()["configured"] is False
    assert client.get("/auth/github/start").status_code == 503


def test_quest_gateway_does_not_claim_oauth_is_configured_without_secrets(monkeypatch, tmp_path):
    for key in ("GITHUB_OAUTH_CLIENT_ID", "GITHUB_OAUTH_CLIENT_SECRET",
                "GHOSTCORP_OWNER_GITHUB_LOGIN", "GHOSTCORP_OWNER_EMAIL",
                "GHOSTCORP_SESSION_SECRET", "GHOSTCORP_PUBLIC_ORIGIN"):
        monkeypatch.delenv(key, raising=False)
    client, _, _ = load_app(monkeypatch, tmp_path)
    assert client.get("/auth/status").json()["configured"] is False
    assert client.get("/auth/github/start").status_code == 503


def test_owner_vr_snapshot_is_scoped_and_session_is_revocable(monkeypatch, tmp_path):
    owner_env(monkeypatch)
    client, _, vr_auth = load_app(monkeypatch, tmp_path)

    scene = client.post("/api/v1/world/scenes", headers=headers(),
                        json={"name": "Research Lab"}).json()
    client.put("/api/v1/world/entities/customer:private",
               headers=headers(),
               json={"entity_type": "customer", "data": {"email": "private@example.invalid"}})

    cookie, csrf = owner_cookie(vr_auth)
    assert client.get("/api/vr/session", cookies=cookie).json()["authenticated"] is True
    snapshot = client.get("/api/vr/world/snapshot", cookies=cookie)
    assert snapshot.status_code == 200
    assert snapshot.json()["schema_version"] == 1
    entities = snapshot.json()["entities"]
    assert any(item["entity_id"] == "scene:" + scene["scene_id"] for item in entities)
    assert all(item["entity_type"] in ("world", "scene") for item in entities)
    assert all("customer" not in item["entity_id"] for item in entities)

    events = client.get("/api/vr/events", cookies=cookie)
    assert events.status_code == 200
    assert isinstance(events.json()["items"], list)

    logout = client.post(
        "/auth/logout",
        cookies=cookie,
        headers={"Origin": "https://ghostcorp.example", "X-CSRF-Token": csrf},
    )
    assert logout.status_code == 200
    assert client.get("/api/vr/session", cookies=cookie).status_code == 401


def test_owner_logout_rejects_missing_csrf_or_wrong_origin(monkeypatch, tmp_path):
    owner_env(monkeypatch)
    client, _, vr_auth = load_app(monkeypatch, tmp_path)
    cookie, csrf = owner_cookie(vr_auth)

    missing_csrf = client.post(
        "/auth/logout", cookies=cookie,
        headers={"Origin": "https://ghostcorp.example"},
    )
    assert missing_csrf.status_code == 403

    wrong_origin = client.post(
        "/auth/logout", cookies=cookie,
        headers={"Origin": "https://attacker.example", "X-CSRF-Token": csrf},
    )
    assert wrong_origin.status_code == 403

    assert client.get("/api/vr/session", cookies=cookie).status_code == 200


def test_oauth_state_cookie_is_signed_and_bound_to_state(monkeypatch, tmp_path):
    owner_env(monkeypatch)
    _, _, vr_auth = load_app(monkeypatch, tmp_path)
    url, cookie = vr_auth.issue_state()
    from urllib.parse import parse_qs, urlsplit
    state = parse_qs(urlsplit(url).query)["state"][0]
    verified = vr_auth._verify(cookie, "oauth_state")
    assert verified["state"] == state
    assert vr_auth._verify(cookie + "tampered", "oauth_state") is None
    assert state not in cookie


class FakeOAuthResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


class FakeAsyncOAuthClient:
    email_payload = [{"email": "founder@example.invalid", "verified": True, "primary": True}]
    login = "founder-test"

    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def post(self, url, **kwargs):
        return FakeOAuthResponse({"access_token": "temporary-test-token"})

    async def get(self, url, **kwargs):
        if url.endswith("/user/emails"):
            return FakeOAuthResponse(self.email_payload)
        return FakeOAuthResponse({"login": self.login})


def test_github_oauth_issues_owner_session_only_for_verified_configured_email(monkeypatch, tmp_path):
    owner_env(monkeypatch)
    client, _, vr_auth = load_app(monkeypatch, tmp_path)
    monkeypatch.setattr(vr_auth.httpx, "AsyncClient", FakeAsyncOAuthClient)

    authorization_url, state_cookie = vr_auth.issue_state()
    from urllib.parse import parse_qs, urlsplit
    state = parse_qs(urlsplit(authorization_url).query)["state"][0]

    FakeAsyncOAuthClient.email_payload = [
        {"email": "founder@example.invalid", "verified": False, "primary": True}
    ]
    rejected = client.get(
        "/auth/github/callback",
        params={"code": "test-code", "state": state},
        cookies={vr_auth.STATE_COOKIE: state_cookie},
        follow_redirects=False,
    )
    assert rejected.status_code == 403

    FakeAsyncOAuthClient.email_payload = [
        {"email": "founder@example.invalid", "verified": True, "primary": True}
    ]
    authorization_url, state_cookie = vr_auth.issue_state()
    state = parse_qs(urlsplit(authorization_url).query)["state"][0]
    accepted = client.get(
        "/auth/github/callback",
        params={"code": "test-code", "state": state},
        cookies={vr_auth.STATE_COOKIE: state_cookie},
        follow_redirects=False,
    )
    assert accepted.status_code == 303
    assert accepted.headers["location"] == "https://ghostcorp.example/vr/"
    session_cookie = accepted.cookies.get(vr_auth.SESSION_COOKIE)
    assert session_cookie
    assert client.get("/auth/me", cookies={vr_auth.SESSION_COOKIE: session_cookie}).json()["authenticated"] is True
