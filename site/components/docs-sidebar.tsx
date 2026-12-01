// Docs navigation. Rendered on the server by each docs page, which knows its
// own slug, so the current page is marked without client-side JavaScript.
import Link from "next/link";
import { NAV } from "@/lib/docs";

export function DocsSidebar({ current }: { current: string }) {
  return (
    <aside className="sidebar" aria-label="Documentation">
      {NAV.map((g) => (
        <div key={g.group}>
          <h4>{g.group}</h4>
          {g.pages.map((p) => (
            <Link key={p.slug} href={`/docs/${p.slug}/`} aria-current={p.slug === current ? "page" : undefined}>
              {p.title}
            </Link>
          ))}
        </div>
      ))}
      <h4>Measured</h4>
      <Link href="/results/">Results</Link>
    </aside>
  );
}
