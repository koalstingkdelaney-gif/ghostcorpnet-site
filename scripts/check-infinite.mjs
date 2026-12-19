import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const page = readFileSync("infinite/index.html", "utf8");
const home = readFileSync("index.html", "utf8");
const sitemap = readFileSync("sitemap.xml", "utf8");

assert.match(page, /<html lang="en">/);
assert.match(page, /<title>GhostCorp Infinite/);
assert.match(page, /https:\/\/ghostcorpnet\.com\/infinite\//);
assert.match(page, /id="challengeForm"/);
assert.match(page, /minlength="20"/);
assert.match(page, /maxlength="2000"/);
assert.match(page, /\/api\/public\/problem-submissions/);
assert.match(page, /contact_permission:permission\.checked/);
assert.match(page, /website:website\.value/);
assert.match(page, /COPY MY DRAFT/);
assert.match(page, /data\.accepted!==true/);
assert.match(page, /Your draft has not been submitted/);
assert.match(home, /href="\/infinite\/">GHOSTCORP INFINITE/);
assert.match(home, /href="\/infinite\/"[^>]*>OPEN INFINITE/);
assert.match(sitemap, /https:\/\/ghostcorpnet\.com\/infinite\//);

for (const forbidden of ["FEDERATION_ADMIN_TOKEN", "PUBLIC_FEEDBACK_RATE_SECRET", "GITHUB_TOKEN", "Authorization: Bearer"]) {
  assert.equal(page.includes(forbidden), false, `Public page must not contain ${forbidden}`);
}

console.log("GhostCorp Infinite static contract checks passed.");
