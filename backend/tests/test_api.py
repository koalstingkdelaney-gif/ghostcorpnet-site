import importlib
import os
import time


def load_app(monkeypatch, tmp_path):
    monkeypatch.setenv("GHOSTCORP_API_TOKEN", "test-secret-token")
    monkeypatch.setenv("GHOSTCORP_DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("GHOSTCORP_ARCHIVE_ENCRYPTION_KEY", "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=")
    import app.vr_auth as vr_auth
    importlib.reload(vr_auth)
    import app.main as main
    importlib.reload(main)
    main.init_db()
    from fastapi.testclient import TestClient
    return TestClient(main.app), main


def headers():
    return {"Authorization":"Bearer test-secret-token"}


def test_health_and_auth(monkeypatch, tmp_path):
    client, _ = load_app(monkeypatch, tmp_path)
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/api/v1/status").status_code == 401
    assert client.get("/api/v1/status", headers=headers()).status_code == 200


def test_task_checkpoint_persists_and_emits_event(monkeypatch, tmp_path):
    client, _ = load_app(monkeypatch, tmp_path)
    created = client.post("/api/v1/tasks", headers=headers(), json={"title":"Build world scene","payload":{"scene":"atrium"}})
    assert created.status_code == 201
    task_id = created.json()["id"]
    saved = client.put(f"/api/v1/tasks/{task_id}/checkpoint", headers=headers(),
                       json={"checkpoint":{"step":"geometry","done":3},"status":"running"})
    assert saved.status_code == 200
    item = client.get("/api/v1/tasks", headers=headers()).json()["items"][0]
    assert item["checkpoint"]["step"] == "geometry"
    events = client.get("/api/v1/events", headers=headers()).json()["items"]
    assert [e["event_type"] for e in events] == ["TaskCreated","TaskCheckpointed"]


def test_terminal_task_cannot_be_reopened_or_overwritten(monkeypatch, tmp_path):
    client, _ = load_app(monkeypatch, tmp_path)
    created = client.post("/api/v1/tasks", headers=headers(),
                          json={"title":"Finish deployment checklist"})
    task_id = created.json()["id"]
    completed = client.put(f"/api/v1/tasks/{task_id}/checkpoint", headers=headers(),
                            json={"checkpoint":{"step":"done"},"status":"completed"})
    assert completed.status_code == 200

    reopened = client.put(f"/api/v1/tasks/{task_id}/checkpoint", headers=headers(),
                          json={"checkpoint":{"step":"restart"},"status":"running"})
    assert reopened.status_code == 409

    item = client.get("/api/v1/tasks", headers=headers()).json()["items"][0]
    assert item["status"] == "completed"
    assert item["checkpoint"] == {"step":"done"}
    events = client.get("/api/v1/events", headers=headers()).json()["items"]
    assert [event["event_type"] for event in events] == ["TaskCreated", "TaskCheckpointed"]


def test_failed_task_cannot_be_reopened(monkeypatch, tmp_path):
    client, _ = load_app(monkeypatch, tmp_path)
    created = client.post("/api/v1/tasks", headers=headers(),
                          json={"title":"Failed task"})
    task_id = created.json()["id"]
    failed = client.put(f"/api/v1/tasks/{task_id}/checkpoint", headers=headers(),
                        json={"checkpoint":{"reason":"test failure"},"status":"failed"})
    assert failed.status_code == 200

    reopened = client.put(f"/api/v1/tasks/{task_id}/checkpoint", headers=headers(),
                          json={"checkpoint":{"retry":True},"status":"queued"})
    assert reopened.status_code == 409
    item = client.get("/api/v1/tasks", headers=headers()).json()["items"][0]
    assert item["status"] == "failed"
    assert item["checkpoint"] == {"reason":"test failure"}


def test_world_revision_and_agent_state(monkeypatch, tmp_path):
    client, _ = load_app(monkeypatch, tmp_path)
    first = client.put("/api/v1/world/entities/scene:atrium", headers=headers(),
                       json={"entity_type":"scene","data":{"objects":[]}})
    second = client.put("/api/v1/world/entities/scene:atrium", headers=headers(),
                        json={"entity_type":"scene","data":{"objects":[{"id":"core"}]}})
    assert first.json()["revision"] == 1
    assert second.json()["revision"] == 2
    assert client.get("/api/v1/world/entities/scene:atrium", headers=headers()).json()["data"]["objects"][0]["id"] == "core"
    assert client.put("/api/v1/agents/jarvis", headers=headers(),
                      json={"status":"idle","data":{"mode":"local-first"}}).status_code == 200


def test_world_scene_objects_revisions_and_conflict(monkeypatch, tmp_path):
    client, _ = load_app(monkeypatch, tmp_path)
    created = client.post("/api/v1/world/scenes", headers=headers(),
                          json={"name":"Central Atrium","description":"Main headquarters"})
    assert created.status_code == 201
    scene_id = created.json()["scene_id"]
    assert created.json()["revision"] == 1

    obj = {"object_id":"central-core","asset":"assets/core.glb",
           "position":[0,1,0],"rotation":[0,0,0],"scale":[1,1,1],
           "properties":{"interactive":True}}
    placed = client.put(f"/api/v1/world/scenes/{scene_id}/objects/central-core",
                        headers=headers(), json={"object":obj,"expected_revision":1})
    assert placed.status_code == 200
    assert placed.json()["revision"] == 2

    stale = client.put(f"/api/v1/world/scenes/{scene_id}/objects/central-core",
                       headers=headers(), json={"object":obj,"expected_revision":1})
    assert stale.status_code == 409

    scene = client.get(f"/api/v1/world/scenes/{scene_id}", headers=headers()).json()
    assert scene["revision"] == 2
    assert scene["data"]["objects"][0]["object_id"] == "central-core"

    deleted = client.delete(f"/api/v1/world/scenes/{scene_id}/objects/central-core",
                            headers=headers(), params={"expected_revision":2})
    assert deleted.status_code == 200
    assert deleted.json()["revision"] == 3

    snapshot = client.get("/api/v1/world/snapshot", headers=headers()).json()
    assert snapshot["schema_version"] == 1
    assert any(item["entity_id"] == f"scene:{scene_id}" for item in snapshot["entities"])


def test_quest_gateway_is_private_by_default(monkeypatch, tmp_path):
    client, _ = load_app(monkeypatch, tmp_path)
    assert client.get("/auth/me").json()["authenticated"] is False
    assert client.get("/api/vr/session").status_code == 401
    assert client.get("/api/vr/world/snapshot").status_code == 401
    assert client.get("/api/vr/events").status_code == 401


def test_quest_gateway_does_not_claim_oauth_is_configured_without_secrets(monkeypatch, tmp_path):
    for key in ("GITHUB_OAUTH_CLIENT_ID", "GITHUB_OAUTH_CLIENT_SECRET",
                "GHOSTCORP_OWNER_GITHUB_LOGIN", "GHOSTCORP_SESSION_SECRET",
                "GHOSTCORP_PUBLIC_ORIGIN"):
        monkeypatch.delenv(key, raising=False)
    client, _ = load_app(monkeypatch, tmp_path)
    assert client.get("/auth/status").json()["configured"] is False
    assert client.get("/auth/github/start").status_code == 503


def test_owner_vr_snapshot_excludes_non_world_records(monkeypatch, tmp_path):
    monkeypatch.setenv("GITHUB_OAUTH_CLIENT_ID", "test-client")
    monkeypatch.setenv("GITHUB_OAUTH_CLIENT_SECRET", "test-oauth-secret")
    monkeypatch.setenv("GHOSTCORP_OWNER_GITHUB_LOGIN", "founder-test")
    monkeypatch.setenv("GHOSTCORP_SESSION_SECRET", "test-session-secret-long-enough-for-ci")
    monkeypatch.setenv("GHOSTCORP_PUBLIC_ORIGIN", "https://ghostcorp.example")
    client, _ = load_app(monkeypatch, tmp_path)

    scene = client.post("/api/v1/world/scenes", headers=headers(),
                        json={"name": "Research Lab"}).json()
    client.put("/api/v1/world/entities/customer:private",
               headers=headers(),
               json={"entity_type": "customer", "data": {"email": "private@example.invalid"}})

    import app.vr_auth as vr_auth
    signed = vr_auth.sign_session("founder-test", int(time.time()) + 3600)
    cookie = {"__Host-ghostcorp_owner": signed}
    snapshot = client.get("/api/vr/world/snapshot", cookies=cookie)
    assert snapshot.status_code == 200
    entities = snapshot.json()["entities"]
    assert any(item["entity_id"] == "scene:" + scene["scene_id"] for item in entities)
    assert all(item["entity_type"] in ("world", "scene") for item in entities)
    assert all("customer" not in item["entity_id"] for item in entities)


def test_owner_conversation_archive_encrypts_deduplicates_and_deletes(monkeypatch, tmp_path):
    monkeypatch.setenv("GHOSTCORP_OWNER_GITHUB_LOGIN", "founder-test")
    monkeypatch.setenv("GHOSTCORP_SESSION_SECRET", "test-session-secret-long-enough-for-ci")
    client, main = load_app(monkeypatch, tmp_path)

    import app.vr_auth as vr_auth
    signed = vr_auth.sign_session("founder-test", int(time.time()) + 3600)
    owner_cookie = {"__Host-ghostcorp_owner": signed}

    payload = {
        "source": "chatgpt_export",
        "external_id": "conversation-001",
        "title": "GhostCorp planning",
        "started_at": "2026-12-03T12:00:00Z",
        "messages": [
            {"role": "user", "content": "Build the GhostCorp memory chamber."},
            {"role": "assistant", "content": "Keep it inside the existing VR world."}
        ]
    }

    denied = client.post("/api/vr/conversations", json=payload)
    assert denied.status_code == 401

    imported = client.post("/api/vr/conversations", cookies=owner_cookie, json=payload)
    assert imported.status_code == 201
    conversation_id = imported.json()["conversation_id"]
    assert imported.json()["duplicate"] is False

    with main.db() as conn:
        row = conn.execute("SELECT * FROM conversations WHERE id=?", (conversation_id,)).fetchone()
        assert row is not None
        assert "Build the GhostCorp memory chamber" not in row["ciphertext"]
        assert "GhostCorp planning" not in str(dict(row))
        columns = {item["name"] for item in conn.execute("PRAGMA table_info(conversations)")}
        assert "title" not in columns and "external_id" not in columns

    listed = client.get("/api/vr/conversations", cookies=owner_cookie)
    assert listed.status_code == 200
    assert listed.json()["total"] == 1
    assert "messages" not in listed.json()["items"][0]

    opened = client.get(f"/api/vr/conversations/{conversation_id}", cookies=owner_cookie)
    assert opened.status_code == 200
    assert opened.json()["messages"][0]["content"] == "Build the GhostCorp memory chamber."

    duplicate = client.post("/api/vr/conversations", cookies=owner_cookie, json=payload)
    assert duplicate.status_code == 200
    assert duplicate.json()["duplicate"] is True
    assert duplicate.json()["conversation_id"] == conversation_id

    changed = {**payload, "messages": [{"role": "user", "content": "Different transcript."}]}
    conflict = client.post("/api/vr/conversations", cookies=owner_cookie, json=changed)
    assert conflict.status_code == 409

    deleted = client.delete(f"/api/vr/conversations/{conversation_id}", cookies=owner_cookie)
    assert deleted.status_code == 200
    assert client.get(f"/api/vr/conversations/{conversation_id}", cookies=owner_cookie).status_code == 404


def test_conversation_archive_fails_closed_without_encryption_key(monkeypatch, tmp_path):
    monkeypatch.setenv("GHOSTCORP_OWNER_GITHUB_LOGIN", "founder-test")
    monkeypatch.setenv("GHOSTCORP_SESSION_SECRET", "test-session-secret-long-enough-for-ci")
    client, _ = load_app(monkeypatch, tmp_path)
    import app.vr_auth as vr_auth
    signed = vr_auth.sign_session("founder-test", int(time.time()) + 3600)
    monkeypatch.delenv("GHOSTCORP_ARCHIVE_ENCRYPTION_KEY", raising=False)

    response = client.post("/api/vr/conversations", cookies={"__Host-ghostcorp_owner": signed}, json={
        "source": "ghostcorp", "external_id": "native-001", "title": "Native chat",
        "messages": [{"role": "user", "content": "hello"}]
    })
    assert response.status_code == 503
