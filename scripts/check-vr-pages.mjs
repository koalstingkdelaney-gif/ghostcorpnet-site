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
    "BACKEND NOT DEPLOYED",
    "manifest.webmanifest",
    "serviceWorker.register",
    "OPEN GITHUB EDITOR",
    "INSTALL / UPDATE",
    "world-connection.js",
    "ghostcorp:world-snapshot",
    "renderRemoteWorld",
    "moveVelocity",
    "ghostcorpAtriumEnvironment",
    "scene.environment=ghostcorpAtriumEnvironmentMap",
    "scene.environmentIntensity=.78"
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
    if (page === "vr/index.html") {
      if (/connectPrivateAgentPresence|\/api\/world\/snapshot/.test(html)) {
        fail("vr/index.html must not contain the obsolete duplicate private presence poller");
      }
      if (!html.includes("ghostcorpAtriumEnvironmentMap")) {
        fail("vr/index.html must provide the Quest-safe atrium reflection environment");
      }
    }
    for (const token of expected[page] || []) {
      if (!html.toLowerCase().includes(token.toLowerCase())) {
        fail(page + " is missing expected feature marker: " + token);
      }
    }
    const links = [...html.matchAll(/(?:href|src)=["']([^"'#]+)["']/gi)]
      .map(match => match[1])
      .filter(link => link.startsWith("./"));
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

  const assetManifestPath = path.join(root, "vr/assets/atrium/asset-manifest.json");
  if (!fs.existsSync(assetManifestPath)) fail("Missing atrium asset manifest: vr/assets/atrium/asset-manifest.json");
  else {
    try {
      const assetManifest = JSON.parse(fs.readFileSync(assetManifestPath, "utf8"));
      const allowedLicenses = new Set(assetManifest.policy?.license_allowlist || []);
      if (assetManifest.schema_version !== 1 || assetManifest.scene !== "headquarters-atrium") {
        fail("Atrium asset manifest schema or scene identifier is invalid");
      }
      if (assetManifest.policy?.runtime_downloads !== false) {
        fail("Atrium production assets must be stored and reviewed locally, not hotlinked at runtime");
      }
      if (!Array.isArray(assetManifest.assets) || assetManifest.assets.length < 1) {
        fail("Atrium asset manifest must list at least one reviewed candidate");
      } else {
        for (const asset of assetManifest.assets) {
          if (!asset.id || !asset.source?.startsWith("https://") || !allowedLicenses.has(asset.license)) {
            fail("Atrium asset candidate is missing a secure source or approved license: " + (asset.id || "unknown"));
          }
          const allowedStatuses = new Set(["approved-candidate-not-imported", "reference-only-not-imported", "imported-verified"]);
          if (!allowedStatuses.has(asset.status)) {
            fail("Atrium asset status must distinguish candidates from verified imports: " + asset.id);
          }
          if (asset.status === "imported-verified" && (!asset.local_path || !asset.sha256)) {
            fail("Verified atrium imports require a local path and SHA-256: " + asset.id);
          }
          if (asset.download_metadata) {
            const model = asset.download_metadata.model;
            if (!model?.url?.startsWith("https://") || !/^[a-f0-9]{32}$/i.test(model.md5 || "")) {
              fail("Atrium download metadata must include a secure model URL and MD5 checksum: " + asset.id);
            }
            for (const [filePath, file] of Object.entries(asset.download_metadata.includes || {})) {
              if (!filePath || !file?.url?.startsWith("https://") || !/^[a-f0-9]{32}$/i.test(file.md5 || "")) {
                fail("Atrium texture/buffer metadata is missing a secure URL or MD5 checksum: " + asset.id);
              }
            }
          }
        }
      }
      console.log("PASS: vr/assets/atrium/asset-manifest.json");
    } catch (error) { fail("Invalid atrium asset manifest JSON: " + error.message); }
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
  if (fs.existsSync(serviceWorkerPath)) {
    const serviceWorker = fs.readFileSync(serviceWorkerPath, "utf8");
    const serviceWorkerFile = path.join(temp, "sw.js");
    fs.writeFileSync(serviceWorkerFile, serviceWorker);
    const swCheck = spawnSync(process.execPath, ["--check", serviceWorkerFile], { encoding: "utf8" });
    if (swCheck.status !== 0) fail("vr/sw.js syntax error:\n" + (swCheck.stderr || swCheck.stdout));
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
    if (bridgeCheck.status !== 0) fail("vr/world-connection.js syntax error:\n" + (bridgeCheck.stderr || bridgeCheck.stdout));
    else console.log("PASS: vr/world-connection.js");
    for (const token of [
      "/auth/status", "/auth/me", "/api/vr/world/snapshot", "/api/vr/events",
      "ghostcorp:world-snapshot", "OWNER SIGN-IN NOT CONFIGURED",
      "OWNER_SESSION_REQUIRED", "PRIVATE WORLD NOT CACHED", "event_cursor"
    ]) {
      if (!bridge.includes(token)) fail("Quest bridge missing owner-session/world-sync marker: " + token);
    }
    if (bridge.includes('"/api/world/snapshot"')) fail("Quest bridge calls the obsolete world snapshot route");
    if (bridge.includes("localStorage.setItem") || bridge.includes("localStorage.getItem")) fail("Quest bridge must not persist private world snapshots in browser storage");
    if (!bridge.includes("Array.isArray(snapshot.entities)")) fail("Quest bridge must validate the backend world snapshot schema");
    if (!bridge.includes('new CustomEvent("ghostcorp:world-snapshot"')) fail("Quest bridge must publish snapshots to the VR renderer");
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
