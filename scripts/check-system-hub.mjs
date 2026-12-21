import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import vm from "node:vm";

// Legacy filename retained to avoid breaking workflow references. The former
// /system-hub/ app was removed; the current private PWA lives under /admin-app/.
// These checks validate only the static app shell, not auth configuration,
// Worker availability, or the security of the admin-key fallback.
const html = readFileSync("admin-app/index.html", "utf8");
const manifestText = readFileSync("admin-app/manifest.webmanifest", "utf8");
const worker = readFileSync("admin-app/admin-sw.js", "utf8");
const home = readFileSync("index.html", "utf8");
const login = readFileSync("admin-login.html", "utf8");

const scriptStart = html.indexOf("<script>") + "<script>".length;
const scriptEnd = html.indexOf("</script>", scriptStart);
assert.ok(scriptStart >= "<script>".length && scriptEnd > scriptStart, "admin PWA inline script must exist");
new vm.Script(html.slice(scriptStart, scriptEnd), { filename: "admin-app/index.html inline script" });
new vm.Script(worker, { filename: "admin-app/admin-sw.js" });

const manifest = JSON.parse(manifestText);
assert.equal(manifest.display, "standalone");
assert.equal(manifest.scope, "./");
assert.equal(manifest.start_url, "./index.html");
assert.ok(html.includes('rel="manifest" href="./manifest.webmanifest"'));
assert.ok(html.includes('navigator.serviceWorker.register("./admin-sw.js")'));
assert.ok(html.includes('name="robots" content="noindex, nofollow"'));
assert.ok(home.includes('href="admin-login.html"'), "main navigation should link to the current admin login route");
assert.ok(login.includes("/auth/google/start"), "login page should expose the configured OAuth entry point");

for (const icon of manifest.icons || []) {
  assert.ok(existsSync("admin-app/" + icon.src.replace(/^\.\//, "")), "manifest icon must exist: " + icon.src);
}
assert.ok(worker.includes("self.skipWaiting()"));
assert.ok(worker.includes("self.clients.claim()"));
assert.ok(worker.includes('if (e.request.method !== "GET") return'), "service worker must not cache non-GET requests");
assert.ok(worker.includes("if (url.origin !== self.location.origin) return"), "service worker must not cache cross-origin Worker/API responses");
assert.ok(!html.includes("/system-hub/"), "removed System Hub path must not be referenced by the current admin PWA");

console.log("Admin PWA static checks passed. Authentication, Worker configuration, and production operation are not verified by this script.");
