// GhostCorp Quest owner-only world bridge.
// Private world data is fetched only after the server confirms the owner session.
// Never expose the backend bearer token or persist private snapshots in browser storage.
const statusNode = document.getElementById("agentStatus");
const signInLink = document.getElementById("ownerSignIn");
const POLL_MS = 15000;
let stopped = false;
let timer = null;
let inFlight = false;
let eventCursor = null;
let dailyGuidance = null;

function label(value) {
  if (statusNode) statusNode.textContent = value;
}
function showSignIn(show) {
  if (signInLink) signInLink.hidden = !show;
}
function publishEmptyWorld() {
  window.dispatchEvent(new CustomEvent("ghostcorp:world-snapshot", {
    detail: { schema_version: 1, entities: [], count: 0, event_cursor: 0 }
  }));
}
async function getJson(path) {
  const response = await fetch(path, {
    credentials: "same-origin",
    cache: "no-store",
    headers: { "Accept": "application/json" }
  });
  if (response.status === 401 || response.status === 403) {
    throw new Error("OWNER_SESSION_REQUIRED");
  }
  if (!response.ok) throw new Error("BACKEND_" + response.status);
  const type = response.headers.get("content-type") || "";
  if (!type.includes("application/json")) throw new Error("BACKEND_NOT_JSON");
  return response.json();
}
function countSceneObjects(entities) {
  return entities.reduce((total, entity) => {
    if (entity?.entity_type !== "scene" || !entity.data || typeof entity.data !== "object") return total;
    return total + (Array.isArray(entity.data.objects) ? entity.data.objects.length : 0);
  }, 0);
}
async function syncOnce() {
  const config = await getJson("/auth/status");
  if (!config || config.configured !== true) {
    eventCursor = null;
    showSignIn(false);
    label("BACKEND ROUTE FOUND · OWNER SIGN-IN NOT CONFIGURED");
    publishEmptyWorld();
    return;
  }

  const auth = await getJson("/auth/me");
  if (!auth || auth.authenticated !== true) {
    eventCursor = null;
    showSignIn(true);
    label("OWNER SIGN-IN REQUIRED · PRIVATE WORLD LOCKED");
    publishEmptyWorld();
    return;
  }

  showSignIn(false);

  // Fetch incremental events before the snapshot. The snapshot remains the
  // authoritative render state; events are notifications for other UI modules.
  if (eventCursor !== null) {
    try {
      const eventBatch = await getJson("/api/vr/events?after=" + encodeURIComponent(String(eventCursor)));
      if (eventBatch && Array.isArray(eventBatch.items)) {
        for (const item of eventBatch.items) {
          window.dispatchEvent(new CustomEvent("ghostcorp:world-event", { detail: item }));
          if (Number.isSafeInteger(item.seq)) eventCursor = Math.max(eventCursor, item.seq);
        }
      }
    } catch (error) {
      // Snapshot synchronization can still succeed if the event feed is temporarily unavailable.
    }
  }

  const snapshot = await getJson("/api/vr/world/snapshot");
  if (!snapshot || !Array.isArray(snapshot.entities) || !Number.isSafeInteger(snapshot.event_cursor)) {
    throw new Error("INVALID_WORLD_SNAPSHOT");
  }
  window.dispatchEvent(new CustomEvent("ghostcorp:world-snapshot", { detail: snapshot }));
  eventCursor = Math.max(eventCursor ?? 0, snapshot.event_cursor);

  try {
    const guidance = await getJson("/api/vr/numerology/guidance");
    dailyGuidance = guidance;
    window.dispatchEvent(new CustomEvent("ghostcorp:numerology-guidance", { detail: guidance }));
  } catch (error) {
    // Numerology is optional and must never prevent the core world from loading.
  }

  const scenes = snapshot.entities.filter(entity => entity?.entity_type === "scene").length;
  const objects = countSceneObjects(snapshot.entities);
  label("OWNER VERIFIED · SCENES " + scenes + " · WORLD OBJECTS " + objects + (dailyGuidance ? " · DAY " + dailyGuidance.daily_number + " · " + dailyGuidance.theme : ""));
}
async function tick() {
  if (stopped || inFlight) return;
  inFlight = true;
  try {
    await syncOnce();
  } catch (error) {
    if (String(error.message).includes("OWNER_SESSION_REQUIRED")) {
      eventCursor = null;
      showSignIn(true);
      label("OWNER SIGN-IN REQUIRED · PRIVATE WORLD LOCKED");
      publishEmptyWorld();
    } else {
      showSignIn(false);
      label("BACKEND UNAVAILABLE · PRIVATE WORLD NOT CACHED");
    }
  } finally {
    inFlight = false;
    if (!stopped) timer = setTimeout(tick, POLL_MS);
  }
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
