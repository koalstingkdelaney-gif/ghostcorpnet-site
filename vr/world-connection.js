// GhostCorp Quest private world bridge.
// Public visitors never request or receive private world data. The browser only
// receives a short-lived HttpOnly owner session; the backend keeps API secrets.
// PRIVATE DATA NOT CACHED: snapshots and events remain in memory for this tab only.
const statusNode = document.getElementById("agentStatus");
const signInLink = document.getElementById("ownerSignIn");
const signOutButton = document.getElementById("ownerSignOut");
const POLL_MS = 5000;
const MAX_ENTITIES = 1000;
const MAX_EVENTS = 200;

let stopped = false;
let timer = null;
let inFlight = false;
let csrfToken = "";
let eventCursor = 0;

function label(value) {
  if (statusNode) statusNode.textContent = value;
}
function showSignIn(show) {
  if (signInLink) signInLink.hidden = !show;
}
function showSignOut(show) {
  if (signOutButton) signOutButton.hidden = !show;
}
async function getJson(path) {
  const response = await fetch(path, {
    method: "GET",
    credentials: "same-origin",
    cache: "no-store",
    headers: { Accept: "application/json" },
    signal: AbortSignal.timeout(8000)
  });
  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    const error = new Error(payload?.detail || ("HTTP " + response.status));
    error.status = response.status;
    throw error;
  }
  return payload;
}
function validSnapshot(snapshot) {
  if (!snapshot || snapshot.schema_version !== 1 || !Array.isArray(snapshot.entities)) return false;
  if (snapshot.entities.length > MAX_ENTITIES || !Number.isSafeInteger(snapshot.event_cursor) || snapshot.event_cursor < 0) return false;
  if (!Number.isSafeInteger(snapshot.count) || snapshot.count !== snapshot.entities.length) return false;
  return snapshot.entities.every((entity) =>
    entity && typeof entity === "object" &&
    typeof entity.entity_id === "string" && entity.entity_id.length > 0 && entity.entity_id.length <= 200 &&
    (entity.entity_type === "world" || entity.entity_type === "scene") &&
    entity.data && typeof entity.data === "object" && !Array.isArray(entity.data) &&
    Number.isSafeInteger(entity.revision) && entity.revision >= 1 &&
    Number.isFinite(entity.updated_at)
  );
}
function validEvents(payload) {
  return payload && Array.isArray(payload.items) && payload.items.length <= MAX_EVENTS &&
    payload.items.every((event) =>
      event && typeof event === "object" &&
      Number.isSafeInteger(event.seq) && event.seq > 0 &&
      typeof event.event_id === "string" &&
      typeof event.event_type === "string" &&
      event.payload && typeof event.payload === "object" && !Array.isArray(event.payload)
    );
}
function lockPrivateView(message, needsSignIn = false) {
  showSignIn(needsSignIn);
  showSignOut(false);
  csrfToken = "";
  eventCursor = 0;
  label(message);
}
async function syncOnce() {
  const status = await getJson("/auth/status");
  if (!status || status.configured !== true) {
    lockPrivateView("OWNER SIGN-IN NOT CONFIGURED");
    return;
  }

  const me = await getJson("/auth/me");
  if (!me || me.authenticated !== true || typeof me.csrf_token !== "string" || me.csrf_token.length < 20) {
    lockPrivateView("OWNER_SESSION_REQUIRED", true);
    return;
  }
  csrfToken = me.csrf_token;
  showSignIn(false);
  showSignOut(true);

  const session = await getJson("/api/vr/session");
  if (!session || session.authenticated !== true || session.role !== "owner") {
    lockPrivateView("OWNER_SESSION_REQUIRED", true);
    return;
  }

  const snapshot = await getJson("/api/vr/world/snapshot");
  if (!validSnapshot(snapshot)) {
    lockPrivateView("PRIVATE WORLD SNAPSHOT INVALID — ACCESS LOCKED");
    throw new Error("Quest world snapshot schema validation failed");
  }
  window.dispatchEvent(new CustomEvent("ghostcorp:world-snapshot", { detail: snapshot }));
  eventCursor = Math.max(eventCursor, snapshot.event_cursor);
  label("PRIVATE OWNER SESSION · WORLD SYNCED · " + snapshot.count + " ENTITIES");

  const events = await getJson("/api/vr/events?after=" + encodeURIComponent(eventCursor) + "&limit=" + MAX_EVENTS);
  if (!validEvents(events)) throw new Error("Quest world event schema validation failed");
  for (const event of events.items) {
    window.dispatchEvent(new CustomEvent("ghostcorp:world-event", { detail: event }));
    eventCursor = Math.max(eventCursor, event.seq);
  }
}
async function tick() {
  if (stopped || inFlight) return;
  inFlight = true;
  try {
    await syncOnce();
  } catch (error) {
    if (error.status === 401 || error.status === 403) {
      lockPrivateView("OWNER_SESSION_REQUIRED", true);
    } else if (error.status === 503) {
      lockPrivateView("BACKEND NOT DEPLOYED — PRIVATE DATA LOCKED");
    } else {
      lockPrivateView("PRIVATE WORLD SYNC UNAVAILABLE — ACCESS LOCKED");
    }
  } finally {
    inFlight = false;
    if (!stopped) timer = setTimeout(tick, POLL_MS);
  }
}
if (signOutButton) signOutButton.addEventListener("click", async () => {
  signOutButton.disabled = true;
  try {
    const response = await fetch("/auth/logout", {
      method: "POST",
      credentials: "same-origin",
      cache: "no-store",
      headers: { "X-CSRF-Token": csrfToken, Accept: "application/json" }
    });
    if (!response.ok) throw new Error("Owner sign-out failed");
    lockPrivateView("OWNER_SESSION_REQUIRED", true);
  } catch (error) {
    label("OWNER SIGN-OUT FAILED — SESSION STILL ACTIVE");
  } finally {
    signOutButton.disabled = false;
  }
});
window.addEventListener("online", () => {
  if (timer) clearTimeout(timer);
  tick();
});
window.addEventListener("pagehide", () => {
  stopped = true;
  if (timer) clearTimeout(timer);
  csrfToken = "";
  eventCursor = 0;
});
tick();
