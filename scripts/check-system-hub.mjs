import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import vm from "node:vm";

const home = readFileSync("index.html", "utf8");

if (!existsSync("system-hub/index.html")) {
  assert.equal(home.includes('href="/system-hub/"'), false,
    "homepage must not advertise System Hub before its app files exist");
  console.log("System Hub app is not present in this revision; static app checks skipped.");
  process.exit(0);
}

const html = readFileSync("system-hub/index.html", "utf8");
const manifestText = readFileSync("system-hub/manifest.webmanifest", "utf8");
const worker = readFileSync("system-hub/sw.js", "utf8");

const scriptStart = html.indexOf("<script>") + "<script>".length;
const scriptEnd = html.indexOf("</script>", scriptStart);
assert.ok(scriptStart >= "<script>".length && scriptEnd > scriptStart, "inline app script must exist");
new vm.Script(html.slice(scriptStart, scriptEnd), { filename: "system-hub/index.html inline script" });
new vm.Script(worker, { filename: "system-hub/sw.js" });

const manifest = JSON.parse(manifestText);
assert.equal(manifest.start_url, "/system-hub/");
assert.equal(manifest.scope, "/system-hub/");
assert.equal(manifest.display, "standalone");
assert.ok(home.includes('href="/system-hub/"'), "main navigation should link to System Hub");
assert.ok(html.includes("consent:true"), "installation enrollment must require explicit consent");
assert.ok(html.includes("X-Installation-Token"), "heartbeats must authenticate with an installation token");
assert.ok(html.includes("fleetBtn") && html.includes("revokeInstall"), "owner fleet view and revocation controls must exist");
assert.ok(worker.includes("skipWaiting()"));
assert.ok(worker.includes("self.clients.claim()"));
assert.ok(worker.includes('url.pathname.startsWith("/api/")'), "API responses must not be cached");

console.log("System Hub static checks passed.");
