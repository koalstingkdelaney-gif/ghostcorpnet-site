// GhostCorp Quest agent presence bridge — V7.
// The old bridge polled /auth/status + /api/world/snapshot, backend routes
// that were never built, so it always reported the backend unavailable.
// It now polls the live business-data feed (rotation tier 1 Workers
// /live-data, tier 5 static /vr/live-data.json) and drives the HUD's
// #agentStatus pill + the ghostcorp:agent-snapshot event with REAL counts.
// Never caches private snapshots in localStorage. No sign-in is needed:
// the feed carries public business counts only, never private data.
const statusNode = document.getElementById("agentStatus");
const signInLink = document.getElementById("ownerSignIn");
const POLL_MS = 30000;
let stopped = false;
let timer = null;
let inFlight = false;

const WORKER_URL = "https://kestrelattice-approvals.ghostcorpnet.workers.dev/live-data";

function label(value) {
  if (statusNode) statusNode.textContent = value;
}
function showSignIn(show) {
  if (signInLink) signInLink.hidden = !show;
}
function asOf(iso) {
  const d = new Date(iso);
  return d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "UTC" }) + " UTC";
}
async function fetchLive() {
  for (const u of [WORKER_URL, "/vr/live-data.json"]) {
    try {
      const r = await fetch(u, { cache: "no-store", headers: { Accept: "application/json" }, signal: AbortSignal.timeout(6000) });
      if (!r.ok) continue;
      const snap = await r.json();
      if (!snap || typeof snap.generated_at !== "string" || !snap.metrics || typeof snap.metrics !== "object") continue;
      const ageMin = (Date.now() - Date.parse(snap.generated_at)) / 60000;
      if (!isFinite(ageMin) || ageMin < 0 || ageMin > 30) continue;
      return snap;
    } catch (e) { /* next endpoint */ }
  }
  return null;
}
async function syncOnce() {
  showSignIn(false);
  const snap = await fetchLive();
  if (!snap) {
    label("FEED OFFLINE — STANDBY · NO ACTIVITY FAKED");
    window.dispatchEvent(new CustomEvent("ghostcorp:agent-snapshot", {
      detail: { live: false, agents: [], counts: { total: 0, live: 0 } }
    }));
    return;
  }
  const m = snap.metrics, fmt = (n) => Number(n || 0).toLocaleString("en-US");
  const recent = Array.isArray(snap.recent) ? snap.recent : [];
  label("LIVE · LEADS " + fmt(m.leads_total) + " · IDEAS " + (m.ideas_built ?? "—") + "/" + (m.ideas_total ?? "—") + " · SENT " + fmt(m.outreach_sent_total) + " · AS OF " + asOf(snap.generated_at));
  window.dispatchEvent(new CustomEvent("ghostcorp:agent-snapshot", {
    detail: { live: true, generated_at: snap.generated_at, metrics: m, recent, agents: recent.map((e) => e.bot), counts: { total: Number.isFinite(Number(m.agents_total ?? m.agent_count)) ? Math.max(0, Number(m.agents_total ?? m.agent_count)) : recent.length, live: recent.length } }
  }));
}
async function tick() {
  if (stopped || inFlight) return;
  inFlight = true;
  try {
    await syncOnce();
  } catch (error) {
    showSignIn(false);
    label("FEED OFFLINE — STANDBY · NO ACTIVITY FAKED");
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
