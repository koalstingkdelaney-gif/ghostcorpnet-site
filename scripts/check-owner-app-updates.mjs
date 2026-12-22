import fs from "node:fs";
import { spawnSync } from "node:child_process";

const fail = message => { console.error("FAIL:", message); process.exitCode = 1; };
const read = path => fs.readFileSync(path, "utf8");
const actionPath = "vr/action-center.html";
const swPath = "vr/sw.js";
const workflowPath = ".github/workflows/deploy-pages.yml";

for (const path of [actionPath, swPath, workflowPath, "vr/owner-app.webmanifest", "vr/owner-app-version.json"]) {
  if (!fs.existsSync(path)) fail("Missing owner app update file: " + path);
}

if (fs.existsSync(actionPath)) {
  const html = read(actionPath);
  for (const marker of [
    'rel="manifest" href="./owner-app.webmanifest"',
    'id="appUpdateStatus"',
    'id="appBuild"',
    'id="installOwnerApp"',
    'id="applyOwnerUpdate"',
    "navigator.serviceWorker.register('./sw.js'",
    "./owner-app-version.json",
    "beforeinstallprompt"
  ]) if (!html.includes(marker)) fail("Owner Action Center missing update feature: " + marker);
}
if (fs.existsSync("vr/owner-app.webmanifest")) {
  try {
    const manifest = JSON.parse(read("vr/owner-app.webmanifest"));
    if (manifest.start_url !== "/vr/action-center.html" || manifest.scope !== "/vr/") fail("Owner app manifest has incorrect start URL or scope");
    if (!manifest.icons?.some(icon => icon.src === "./icon.svg")) fail("Owner app manifest icon is missing");
  } catch (error) { fail("Invalid owner app manifest: " + error.message); }
}
if (fs.existsSync(swPath)) {
  const sw = read(swPath);
  const temp = ".owner-app-sw-check.js";
  fs.writeFileSync(temp, sw);
  const result = spawnSync(process.execPath, ["--check", temp], { encoding: "utf8" });
  fs.rmSync(temp, { force: true });
  if (result.status !== 0) fail("Owner app service worker syntax error: " + (result.stderr || result.stdout));
  for (const marker of [
    'url.pathname.startsWith("/api/")',
    'url.pathname.startsWith("/auth/")',
    "owner-app-version.json",
    "request.mode === \"navigate\"",
    "self.skipWaiting()",
    "self.clients.claim()"
  ]) if (!sw.includes(marker)) fail("Service worker missing update/privacy marker: " + marker);
}
if (fs.existsSync(workflowPath)) {
  const workflow = read(workflowPath);
  for (const marker of [
    "node scripts/check-owner-app-updates.mjs",
    "_site/vr/owner-app-version.json",
    "GITHUB_SHA",
    "ghostcorp-vr-"
  ]) if (!workflow.includes(marker)) fail("Pages deployment workflow missing auto-update step: " + marker);
}
if (!process.exitCode) console.log("GhostCorp owner app update checks passed.");
