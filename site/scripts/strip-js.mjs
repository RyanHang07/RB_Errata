// Post-build step (A60): remove Next.js's client runtime from the static
// export. The site has no interactive parts (no "use client" components), so
// the runtime only took over navigation: about 570 KB of JavaScript per page,
// plus a second copy of each page's content as inline script data. Without
// it, links are ordinary page loads and every page is plain HTML and CSS.
//
// Guarded: if any component is marked "use client", the build fails here
// instead of shipping a page whose interactive part silently does nothing.
import { readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const OUT = "out";
const walk = (dir) =>
  readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });

const sources = ["app", "components"].flatMap(walk).filter((f) => /\.(t|j)sx?$/.test(f));
const client = sources.filter((f) => /^\s*["']use client["']/m.test(readFileSync(f, "utf8")));
if (client.length) {
  console.error(`strip-js: client components need the runtime, not stripping: ${client.join(", ")}`);
  process.exit(1);
}

let before = 0, after = 0;
for (const file of walk(OUT).filter((f) => f.endsWith(".html"))) {
  const html = readFileSync(file, "utf8");
  const stripped = html
    .replace(/<script\b[^>]*>[\s\S]*?<\/script>/g, "")
    .replace(/<link\b[^>]*\bas="script"[^>]*\/?>/g, "")
    .replace(/<link\b[^>]*\brel="modulepreload"[^>]*\/?>/g, "");
  before += html.length;
  after += stripped.length;
  writeFileSync(file, stripped);
}
const js = walk(OUT).filter((f) => f.endsWith(".js"));
const jsBytes = js.reduce((n, f) => n + statSync(f).size, 0);
for (const f of js) rmSync(f);
// Next's flight-data files (.txt) exist only for the runtime's navigation.
const txt = walk(OUT).filter((f) => f.endsWith(".txt") && !f.endsWith("riot.txt"));
for (const f of txt) rmSync(f);
console.log(`strip-js: HTML ${before} -> ${after} bytes; removed ${js.length} JS files (${jsBytes} bytes) and ${txt.length} data files`);
