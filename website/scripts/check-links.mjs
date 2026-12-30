/**
 * Fails the build when a link inside dist/ leads nowhere: a missing page, a
 * missing file, or a heading that does not exist. Other sites are not checked.
 */
import { existsSync, readFileSync, readdirSync } from "node:fs";
import path from "node:path";

const BASE = "/microsoft-agent-framework-workshop/";
const dist = path.resolve("dist");
// Built separately by .github/workflows/docs.yml, so it may not be here.
const ELSEWHERE = [`${BASE}demo/`];

const pages = readdirSync(dist, { recursive: true }).filter((file) => file.endsWith(".html"));
const html = new Map(pages.map((page) => [page, readFileSync(path.join(dist, page), "utf8")]));
const problems = [];
let checked = 0;

for (const [page, content] of html) {
  const here = new URL(BASE + page.replace(/index\.html$/, ""), "http://site");
  for (const [, raw] of content.matchAll(/\s(?:href|src)="([^"]*)"/g)) {
    const url = new URL(raw.replaceAll("&amp;", "&"), here);
    if (url.host !== "site" || !url.protocol.startsWith("http")) continue;
    if (ELSEWHERE.includes(url.pathname)) continue;
    checked++;

    if (!url.pathname.startsWith(BASE)) {
      problems.push(`${page}: ${raw} is outside the site`);
      continue;
    }
    let file = decodeURIComponent(url.pathname.slice(BASE.length));
    if (file === "" || file.endsWith("/")) file += "index.html";
    if (!existsSync(path.join(dist, file))) {
      problems.push(`${page}: ${raw} does not exist`);
    } else if (url.hash && html.has(file)) {
      const id = decodeURIComponent(url.hash.slice(1));
      if (!html.get(file).includes(`id="${id}"`)) problems.push(`${page}: ${raw} has no such heading`);
    }
  }
}

console.log(`${pages.length} pages, ${checked} internal links, ${problems.length} problems`);
if (problems.length) {
  console.error(problems.join("\n"));
  process.exit(1);
}
