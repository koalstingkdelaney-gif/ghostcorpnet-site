import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";

const root = process.cwd();
const pages = [
  "vr/index.html",
  "vr/chat.html",
  "vr/action-center.html",
  "vr/project-board.html"
];
const expected = {
  "vr/index.html": [
    "navigator.xr.requestSession('immersive-vr'",
    "workspaceTargets",
    "function visitRoom(",
    "function interact(",
    "intersectObject(floor",
    "./project-board.html",
    "PRIVATE · OWNER ACCESS",
    "STANDBY — FEED OFFLINE",
    "manifest.webmanifest",
    "serviceWorker.register",
    "OPEN GITHUB EDITOR",
    "INSTALL / UPDATE",
    "world-connection.js",
    "ghostcorp:world-snapshot",
    "renderRemoteWorld",
    "moveVelocity"
  ],
  "vr/project-board.html": [
    "ghostcorp-project-board-v1",
    "Export backup",
    "Import backup",
    "localStorage"
  ],
  "vr/chat.html": [
    "navigator.gpu",
    "new Worker('./ai/worker.js'",
    "SmolLM2-360M-Instruct-q4f32_1-MLC"
  ],
  "vr/action-center.html": [
    "/api/owner/action-center",
    "backend is not connected"
  ]
};

function fail(message) {
  console.error("FAIL:", message);
  process.exitCode = 1;
}
const temp = fs.mkdtempSync(path.join(os.tmpdir(), "ghostcorp-vr-"));
try {
  for (const page of pages) {
    const file = path.join(root, page);
    if (!fs.existsSync(file)) {
      fail("Missing page: " + page);
      continue;
    }
    const html = fs.readFileSync(file, "utf8");
    for (const token of expected[page] || []) {
      if (!html.toLowerCase().includes(token.toLowerCase())) {
        fail(page + " is missing expected feature marker: " + token);
      }
    }
    const links = [...html.matchAll(/(?:href|src)=["']([^"'#]+)["']/gi)]
      .map(match => match[1])
      .filter(link => link.startsWith("./") && !/^\.\//.test(link.slice(0, 2)) === false);
    for (const link of links) {
      const target = path.resolve(path.dirname(file), link.split(/[?#]/)[0]);
      if (link.endsWith(".html") && !fs.existsSync(target)) {
        fail(page + " links to missing local page: " + link);
      }
    }

    let index = 0;
    const scripts = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)];
    for (const match of scripts) {
      const attrs = match[1];
      const source = match[2].trim();
      if (!source || /\bsrc\s*=/.test(attrs) || /type=["']importmap["']/.test(attrs)) continue;
      const isModule = /type=["']module["']/.test(attrs);
      const extension = isModule ? ".mjs" : ".js";
      const tempFile = path.join(temp, path.basename(page).replace(".html", "") + "-" + index++ + extension);
      fs.writeFileSync(tempFile, source);
      const check = spawnSync(process.execPath, ["--check", tempFile], { encoding: "utf8" });
      if (check.status !== 0) fail(page + " inline JavaScript syntax error:\n" + (check.stderr || check.stdout));
    }
    console.log("PASS:", page, "parsed", scripts.length, "script block(s)");
  }


  const manifestPath = path.join(root, "vr/manifest.webmanifest");
  const iconPath = path.join(root, "vr/icon.svg");
  const serviceWorkerPath = path.join(root, "vr/sw.js");
  if (!fs.existsSync(manifestPath)) fail("Missing PWA manifest: vr/manifest.webmanifest");
  if (!fs.existsSync(iconPath)) fail("Missing PWA icon: vr/icon.svg");
  if (!fs.existsSync(serviceWorkerPath)) fail("Missing service worker: vr/sw.js");
  if (fs.existsSync(manifestPath)) {
    try {
      const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
      if (manifest.start_url !== "/vr/" || manifest.scope !== "/vr/") fail("PWA manifest must be scoped to /vr/");
      if (!Array.isArray(manifest.icons) || !manifest.icons.some(icon => icon.src === "./icon.svg")) fail("PWA manifest icon is missing");
    } catch (error) { fail("Invalid PWA manifest JSON: " + error.message); }
  }
  const worldManifestPath = path.join(root, "vr/world-manifest.json");
  if (!fs.existsSync(worldManifestPath)) fail("Missing universe manifest: vr/world-manifest.json");
  else {
    try {
      const worldManifest = JSON.parse(fs.readFileSync(worldManifestPath, "utf8"));
      const worlds = worldManifest.worlds;
      const ids = Array.isArray(worlds) ? worlds.map(world => world.id) : [];
      const requiredWorlds = ["city", "hq", "frontier", "grid", "arcade", "marketplace", "dream-realm"];
      if (worldManifest.schema_version !== 1) fail("Universe manifest schema_version must be 1");
      if (worldManifest.visual_direction?.profile !== "hybrid") fail("Universe visual direction must be hybrid");
      if (requiredWorlds.some(id => !ids.includes(id))) fail("Universe manifest is missing one or more required world systems");
      if (new Set(ids).size !== ids.length) fail("Universe world IDs must be unique");
      if (!Array.isArray(worldManifest.genesis_route) || worldManifest.genesis_route.length < 5) fail("Genesis route must define at least five ordered destinations");
      if (worldManifest.security?.public_worlds_must_not_enumerate_private_assets !== true) fail("Universe manifest must preserve public/private asset isolation");
      if (worldManifest.security?.private_business_data_requires_server_authorization !== true) fail("Private business data must require server authorization");
      if (worldManifest.integration_contract?.manifest_is_descriptive_not_authoritative !== true) fail("Universe manifest must not be treated as an authorization source");
      console.log("PASS: vr/world-manifest.json");
    } catch (error) { fail("Invalid universe manifest: " + error.message); }
  }

  if (fs.existsSync(serviceWorkerPath)) {
    const serviceWorker = fs.readFileSync(serviceWorkerPath, "utf8");
    const serviceWorkerFile = path.join(temp, "sw.js");
    fs.writeFileSync(serviceWorkerFile, serviceWorker);
    const swCheck = spawnSync(process.execPath, ["--check", serviceWorkerFile], { encoding: "utf8" });
    if (swCheck.status !== 0) fail("vr/sw.js syntax error:\\n" + (swCheck.stderr || swCheck.stdout));
    else console.log("PASS: vr/sw.js");
    for (const token of ['"/api/"', '"/auth/"', "skipWaiting", "clients.claim"]) {
      if (!serviceWorker.includes(token)) fail("vr/sw.js missing safety/update marker: " + token);
    }
  }

  const bridgePath = path.join(root, "vr/world-connection.js");
  if (!fs.existsSync(bridgePath)) fail("Missing Quest world connection bridge: vr/world-connection.js");
  else {
    const bridge = fs.readFileSync(bridgePath, "utf8");
    const bridgeFile = path.join(temp, "world-connection.mjs");
    fs.writeFileSync(bridgeFile, bridge);
    const bridgeCheck = spawnSync(process.execPath, ["--check", bridgeFile], { encoding: "utf8" });
    if (bridgeCheck.status !== 0) fail("vr/world-connection.js syntax error:\\n" + (bridgeCheck.stderr || bridgeCheck.stdout));
    else console.log("PASS: vr/world-connection.js");
    for (const token of ["WORKER_URL", "/vr/live-data.json", "ghostcorp:agent-snapshot", "snap.generated_at", "snap.metrics", "ageMin > 30", "FEED OFFLINE — STANDBY"]) {
      if (!bridge.includes(token)) fail("Quest bridge missing owner-session/sync marker: " + token);
    }
    if (bridge.includes("localStorage.setItem") || bridge.includes("localStorage.getItem")) fail("Quest bridge must not persist private agent snapshots in browser storage");
    if (!bridge.includes('typeof snap.generated_at !== "string"') || !bridge.includes('typeof snap.metrics !== "object"')) fail("Quest bridge must validate the public live-feed timestamp and metrics schema");
  }

  const worker = fs.readFileSync(path.join(root, "vr/ai/worker.js"), "utf8");
  const workerFile = path.join(temp, "worker.mjs");
  fs.writeFileSync(workerFile, worker);
  const workerCheck = spawnSync(process.execPath, ["--check", workerFile], { encoding: "utf8" });
  if (workerCheck.status !== 0) fail("vr/ai/worker.js syntax error:\n" + (workerCheck.stderr || workerCheck.stdout));
  else console.log("PASS: vr/ai/worker.js");
} finally {
  fs.rmSync(temp, { recursive: true, force: true });
}
if (!process.exitCode) console.log("GhostCorp VR static smoke checks passed.");
