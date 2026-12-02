// The home page (A61): one claim, one example, three numbers, and links into
// the docs. Everything longer lives in the docs, so the page doesn't repeat it.
import Link from "next/link";
import { Redline } from "@/components/hero/redline";
import { StatTiles } from "@/components/stat-tiles";
import { Button } from "@/components/ui/button";
import { findPage } from "@/lib/docs";

const NEXT = ["installation", "claude-desktop", "local-app", "how-it-works"];

export default function Home() {
  return (
    <main>
      <section className="hero-band" aria-label="Introduction">
        <div className="hero-inner">
          <div className="hero">
            <h1>Rules change.<br /><em>Search engines don&apos;t notice.</em></h1>
            <p>Ask a Riftbound rules question with a date. rb_errata answers from the rules in force that day and cites the exact rule and version. It runs on your own computer.</p>
            <div className="actions">
              <Button href="/docs/installation/" variant="magic">Get started</Button>
              <Button href="/docs/how-it-works/">How it works</Button>
            </div>
          </div>
          <Redline />
        </div>
      </section>

      <div className="landing">
        <StatTiles />
        <nav className="links" aria-label="Documentation">
          {NEXT.map((slug) => {
            const { page } = findPage(slug)!;
            return (
              <Link key={slug} href={`/docs/${slug}/`}>
                <b>{page.title}</b>
                <span>{page.lede}</span>
              </Link>
            );
          })}
        </nav>
      </div>
    </main>
  );
}
