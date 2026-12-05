import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const html = readFileSync("system-hub/index.html", "utf8");
const manifestText = readFileSync("system-hub/manifest.webmanifest", "utf8");
const worker = readFileSync("system-hub/sw.js", "utf8");
const home = readFileSync("index.html", "utf8");

const scripts = [...html.matchAll(/<script>([\\s\\S]*?)<\\/script>/g)];
assert.equal(scripts.length, 1, "System Hub should have one inline application script");
new vm.Script(scripts[0][1], { filename: "system-hub/index.html inline script" });
new vm.Script(worker, { filename: "system-hub/sw.js" });

const manifest = JSON.parse(manifestText);
assert.equal(manifest.start_url, "/system-hub/");
assert.equal(manifest.scope, "/system-hub/");
assert.equal(manifest.display, "standalone");
assert.match(home, /href="\\/system-hub\\/"/, "main navigation should link to System Hub");
assert.match(html, /consent:true/, "installation enrollment must require explicit consent");
assert.match(html, /X-Installation-Token/, "heartbeats must authenticate with an installation token");
assert.match(worker, /skipWaiting/);
assert.match(worker, /clients\\.claim/);
assert.match(worker, /startsWith\("\\/api\\\/"\)/, "API responses must not be cached by the service worker");

console.log("System Hub static checks passed.");
