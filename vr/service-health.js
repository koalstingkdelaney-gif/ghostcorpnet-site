// GhostCorp Render service health bridge.
// Read-only public checks only. No backend credentials or private payloads.
const HEALTH_URL = "https://ghostcorp-service-health.ghostcorpnet.workers.dev/health";
const POLL_MS = 60_000;
const REQUEST_TIMEOUT_MS = 9_000;
let timer = null;
let stopped = false;
let inFlight = false;

function renderBadge(node, data) {
  if (!node) return;
  const summary = data?.summary || {};
  const live = Number(summary.live || 0);
  const total = Number(summary.total || 0);
  const status = data?.status || "offline";
  if (status === "operational" && total > 0 && live === total) {
    node.textContent = `SERVERS ${live}/${total} LIVE`;
    node.style.color = "#39ff88";
  } else if (live > 0) {
    node.textContent = `SERVERS ${live}/${total} · DEGRADED`;
    node.style.color = "#ffbd79";
  } else {
    node.textContent = "SERVERS OFFLINE";
    node.style.color = "#ffb020";
  }
  const checks = Array.isArray(data?.services) ? data.services : [];
  node.title = checks.length
    ? checks.map(item => `${item.name}: ${item.status}${item.http_status ? " (" + item.http_status + ")" : ""}`).join("\n")
    : "Service health check unavailable";
  node.dataset.checkedAt = data?.checked_at || "";
}

async function check() {
  const node = document.getElementById("serviceHealthBadge");
  if (!node || inFlight || stopped) return;
  inFlight = true;
  try {
    const response = await fetch(HEALTH_URL, {
      method: "GET",
      cache: "no-store",
      headers: { Accept: "application/json" },
      signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS)
    });
    if (!response.ok) throw new Error("Health bridge returned " + response.status);
    const data = await response.json();
    if (!data || data.service !== "GhostCorp Service Health Bridge" || !data.summary) {
      throw new Error("Unexpected health response");
    }
    renderBadge(node, data);
  } catch {
    node.textContent = "SERVERS CHECK UNAVAILABLE";
    node.style.color = "#ffb020";
    node.title = "Could not reach the read-only service health bridge. This does not prove the services are down.";
  } finally {
    inFlight = false;
    if (!stopped) timer = setTimeout(check, POLL_MS);
  }
}

window.addEventListener("online", () => {
  if (timer) clearTimeout(timer);
  check();
});
window.addEventListener("pagehide", () => {
  stopped = true;
  if (timer) clearTimeout(timer);
});
check();
