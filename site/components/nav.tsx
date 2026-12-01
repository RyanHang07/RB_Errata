// Top nav. A server component: no client-side JavaScript of its own (A60).
// The sliding underline and the search menu were removed with the debloat;
// with eight docs pages the sidebar is the index.
import Link from "next/link";
import { REPO } from "@/lib/github";

export function Nav() {
  return (
    <header className="nav">
      <div className="nav-inner">
        <Link className="brand" href="/">
          {/* A page with one line struck (red) and one inserted (green): an erratum. */}
          <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="2.5" width="16" height="19" rx="1.5" fill="none" stroke="currentColor" strokeWidth="1.6" /><path d="M7.5 8h9" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" opacity=".45" /><path d="M7.5 12h9" stroke="var(--del)" strokeWidth="1.8" strokeLinecap="round" /><path d="M7.5 16h6" stroke="var(--ins)" strokeWidth="1.8" strokeLinecap="round" /></svg>
          <span className="brand-name">rb_errata</span>
        </Link>
        <nav className="nav-links" aria-label="Main">
          <Link href="/docs/">Docs</Link>
          <Link href="/results/">Results</Link>
          <Link href="/docs/changelog/" className="opt">Changelog</Link>
        </nav>
        <div className="nav-right">
          <a className="icon-btn" href={`https://github.com/${REPO}`} aria-label="GitHub repository">
            <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 .5a11.5 11.5 0 0 0-3.64 22.41c.58.1.79-.25.79-.56v-2c-3.2.7-3.88-1.37-3.88-1.37-.53-1.33-1.28-1.69-1.28-1.69-1.05-.71.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.83 1.19 3.09 0 4.41-2.69 5.39-5.25 5.67.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 12 .5Z" /></svg>
          </a>
        </div>
      </div>
    </header>
  );
}
