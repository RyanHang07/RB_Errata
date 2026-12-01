// Docs navigation: one list drives the sidebar, the ⌘K menu, the pager and
// the static routes, so a page can never be in one and missing from another.
export type DocPage = { slug: string; title: string; lede: string };
export type DocGroup = { group: string; pages: DocPage[] };

// Sections share one accent (A58): the per-section domain hues were the
// game's own colour code, which the resemblance rule rules out.
export const NAV: DocGroup[] = [
  { group: "Start", pages: [
    { slug: "introduction", title: "Introduction", lede: "A rules assistant for Riftbound that answers as of a date, with versioned citations." },
    { slug: "installation", title: "Installation", lede: "Set up the database, the models and the rules on your computer." },
  ] },
  { group: "Use", pages: [
    { slug: "claude-desktop", title: "Claude Desktop", lede: "Give Claude the rules tools through MCP. Runs locally; nothing leaves your machine." },
    { slug: "local-app", title: "Local web app", lede: "Ask questions in your browser, against the copy on your own machine." },
    { slug: "tools", title: "Tools", lede: "The five tools, their inputs, outputs and errors." },
  ] },
  { group: "Background", pages: [
    { slug: "how-it-works", title: "How it works", lede: "Versions, dates, and why a date filter beats a smarter search." },
    { slug: "new-versions", title: "New rules versions", lede: "How a new expansion's rules are noticed, checked and added." },
    { slug: "changelog", title: "Changelog", lede: "What changed in the tool, newest first." },
  ] },
];

export const PAGES = NAV.flatMap((g) => g.pages.map((p) => ({ ...p, group: g.group })));

export function findPage(slug: string) {
  const i = PAGES.findIndex((p) => p.slug === slug);
  return i < 0 ? null : { page: PAGES[i], prev: PAGES[i - 1] ?? null, next: PAGES[i + 1] ?? null };
}

export const slugify = (s: string) =>
  s.toLowerCase().replace(/[`*]/g, "").replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
