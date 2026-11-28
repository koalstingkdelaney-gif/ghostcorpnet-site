// GhostCorp Quest owner-only agent presence bridge.
// Private world data is fetched from the backend only after the verified
// owner session is confirmed. Never cache private snapshots in localStorage.
const statusNode = document.getElementById("agentStatus");
const signInLink = document.getElementById("ownerSignIn");
const POLL_MS = 15000;
let stopped = false;
let timer = null;
let inFlight = false;

function label(value) {
  if (statusNode) statusNode.textContent = value;
}
function showSignIn(show) {
  if (signInLink) signInLink.hidden = !show;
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
async function syncOnce() {
  const config = await getJson("/auth/status");
  if (!config || config.configured !== true) {
    showSignIn(false);
    label("BACKEND ROUTE FOUND · OWNER SIGN-IN NOT CONFIGURED");
    window.dispatchEvent(new CustomEvent("ghostcorp:agent-snapshot", {
      detail: { authenticated: false, agents: [], counts: { total: 0, live: 0, simulated: 0 } }
    }));
    return;
  }
  const auth = await getJson("/auth/me");
  if (!auth || auth.authenticated !== true) {
    showSignIn(true);
    label("OWNER SIGN-IN REQUIRED · PRIVATE AGENT DATA LOCKED");
    window.dispatchEvent(new CustomEvent("ghostcorp:agent-snapshot", {
      detail: { authenticated: false, agents: [], counts: { total: 0, live: 0, simulated: 0 } }
    }));
    return;
  }

  showSignIn(false);
  const snapshot = await getJson("/api/world/snapshot");
  if (!snapshot || !Array.isArray(snapshot.agents) || !snapshot.counts) {
    throw new Error("INVALID_WORLD_SNAPSHOT");
  }
  const counts = snapshot.counts;
  label("AGENTS " + counts.total + " · LIVE " + counts.live + " · SIMULATED " + counts.simulated);
  window.dispatchEvent(new CustomEvent("ghostcorp:agent-snapshot", {
    detail: { authenticated: true, ...snapshot }
  }));
}
async function tick() {
  if (stopped || inFlight) return;
  inFlight = true;
  try {
    await syncOnce();
  } catch (error) {
    if (String(error.message).includes("OWNER_SESSION_REQUIRED")) {
      showSignIn(true);
      label("OWNER SIGN-IN REQUIRED · PRIVATE AGENT DATA LOCKED");
      window.dispatchEvent(new CustomEvent("ghostcorp:agent-snapshot", {
        detail: { authenticated: false, agents: [], counts: { total: 0, live: 0, simulated: 0 } }
      }));
    } else {
      showSignIn(false);
      label("BACKEND UNAVAILABLE · PRIVATE DATA NOT CACHED");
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
