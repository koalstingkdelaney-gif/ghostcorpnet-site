// GhostCorp Quest private-world bridge.
// Public business metrics are handled by the existing page feed. This bridge
// is exclusively for owner-authenticated world/scene data and never persists
// private snapshots in localStorage, sessionStorage, IndexedDB, or the service worker.
const statusNode = document.getElementById("agentStatus");
const signInLink = document.getElementById("ownerSignIn");
const signOutButton = document.getElementById("ownerSignOut");
const POLL_MS = 5000;
let stopped = false;
let timer = null;
let inFlight = false;
let hasSnapshot = false;
let eventCursor = 0;

class GatewayError extends Error {
  constructor(message, status = 0) {
    super(message);
    this.status = status;
  }
}

function label(value) {
  if (statusNode) statusNode.textContent = value;
}
function visible(node, show) {
  if (!node) return;
  node.hidden = !show;
  node.style.display = show ? "" : "none";
}
function clearPrivateWorld() {
  hasSnapshot = false;
  eventCursor = 0;
  window.dispatchEvent(new CustomEvent("ghostcorp:world-snapshot", {
    detail: { schema_version: 1, entities: [], count: 0, event_cursor: 0 }
  }));
}
async function requestJson(url, options = {}) {
  let response;
  try {
    response = await fetch(url, {
      ...options,
      credentials: "same-origin",
      cache: "no-store",
      headers: { Accept: "application/json", ...(options.headers || {}) },
      signal: AbortSignal.timeout(8000)
    });
  } catch (error) {
    throw new GatewayError("Owner gateway is unreachable");
  }
  let body;
  try { body = await response.json(); } catch (error) {
    throw new GatewayError("Owner gateway returned invalid JSON", response.status);
  }
  if (!response.ok) {
    throw new GatewayError(body && body.detail ? String(body.detail) : "Owner gateway request failed", response.status);
  }
  return body;
}
function validSnapshot(snapshot) {
  if (!snapshot || snapshot.schema_version !== 1 || !Array.isArray(snapshot.entities)) return false;
  if (!Number.isSafeInteger(snapshot.count) || snapshot.count !== snapshot.entities.length) return false;
  if (!Number.isSafeInteger(snapshot.event_cursor) || snapshot.event_cursor < 0) return false;
  return snapshot.entities.every((entity) =>
    entity && typeof entity.entity_id === "string" &&
    (entity.entity_type === "world" || entity.entity_type === "scene") &&
    entity.data && typeof entity.data === "object" && !Array.isArray(entity.data) &&
    Number.isSafeInteger(entity.revision) && entity.revision >= 1 &&
    typeof entity.updated_at === "number" && Number.isFinite(entity.updated_at)
  );
}
function validEvents(payload) {
  if (!payload || !Array.isArray(payload.items)) return false;
  let previousSequence = eventCursor;
  return payload.items.every((event) => {
    if (!event || !Number.isSafeInteger(event.seq) || event.seq <= previousSequence ||
        event.schema_version !== 1 || typeof event.event_id !== "string" ||
        typeof event.event_type !== "string" || !event.event_type ||
        !event.payload || typeof event.payload !== "object" || Array.isArray(event.payload)) {
      return false;
    }
    previousSequence = event.seq;
    return true;
  });
}
function requireOwner() {
  visible(signInLink, true);
  visible(signOutButton, false);
  clearPrivateWorld();
  label("OWNER SESSION REQUIRED · PRIVATE DATA LOCKED");
}
async function syncOnce() {
  const config = await requestJson("/auth/status");
  if (config.configured !== true) {
    visible(signInLink, false);
    visible(signOutButton, false);
    clearPrivateWorld();
    label("OWNER SIGN-IN NOT CONFIGURED · PRIVATE DATA LOCKED");
    return;
  }

  const me = await requestJson("/auth/me");
  if (me.authenticated !== true) {
    requireOwner();
    return;
  }
  visible(signInLink, false);
  visible(signOutButton, true);

  const session = await requestJson("/api/vr/session");
  if (session.authenticated !== true || session.role !== "owner") {
    requireOwner();
    return;
  }

  if (!hasSnapshot) {
    const snapshot = await requestJson("/api/vr/world/snapshot");
    if (!validSnapshot(snapshot)) {
      clearPrivateWorld();
      label("INVALID WORLD SNAPSHOT · PRIVATE SYNC BLOCKED");
      return;
    }
    eventCursor = snapshot.event_cursor;
    hasSnapshot = true;
    window.dispatchEvent(new CustomEvent("ghostcorp:world-snapshot", { detail: snapshot }));
    label("PRIVATE WORLD SYNCED · " + snapshot.count + " WORLD RECORDS");
  }

  const events = await requestJson("/api/vr/events?after=" + encodeURIComponent(eventCursor));
  if (!validEvents(events)) throw new GatewayError("Owner event stream schema is invalid");
  let receivedEvents = false;
  for (const event of events.items) {
    if (event.seq <= eventCursor) continue;
    eventCursor = event.seq;
    receivedEvents = true;
    window.dispatchEvent(new CustomEvent("ghostcorp:world-event", { detail: event }));
  }

  // The current scene renderer consumes complete snapshots, not incremental
  // mutations. Refresh after new events so Quest visibly reflects later edits.
  if (receivedEvents) {
    const refreshed = await requestJson("/api/vr/world/snapshot");
    if (!validSnapshot(refreshed)) {
      clearPrivateWorld();
      throw new GatewayError("Refreshed world snapshot schema is invalid");
    }
    eventCursor = Math.max(eventCursor, refreshed.event_cursor);
    window.dispatchEvent(new CustomEvent("ghostcorp:world-snapshot", { detail: refreshed }));
    label("PRIVATE WORLD UPDATED · " + refreshed.count + " WORLD RECORDS");
  }
}
async function tick() {
  if (stopped || inFlight) return;
  inFlight = true;
  try {
    await syncOnce();
  } catch (error) {
    if (error.status === 401 || error.status === 403) {
      requireOwner();
    } else {
      clearPrivateWorld();
      visible(signInLink, false);
      visible(signOutButton, false);
      label("OWNER GATEWAY OFFLINE · PRIVATE DATA LOCKED");
    }
  } finally {
    inFlight = false;
    if (!stopped) timer = setTimeout(tick, POLL_MS);
  }
}
if (signOutButton) {
  signOutButton.addEventListener("click", async () => {
    try { await requestJson("/auth/logout", { method: "POST" }); } catch (error) { /* local view still locks */ }
    requireOwner();
    if (timer) clearTimeout(timer);
    tick();
  });
}
window.addEventListener("online", () => {
  if (timer) clearTimeout(timer);
  tick();
});
window.addEventListener("pagehide", () => {
  stopped = true;
  if (timer) clearTimeout(timer);
});
tick();
