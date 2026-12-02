// Three numbers, before and after, each saying what it measures (the user's
// review). Every number comes from the export; the detail is on /results/.
import Link from "next/link";
import { best, dateFilter, naive, pct, type Rate } from "@/lib/results";

function Tile({ title, was, now }: { title: string; was: Rate; now: Rate }) {
  return (
    <div>
      <span className="k">{title}</span>
      <div className="pair">
        <span className="was num">{pct(was.p)}</span>
        <span className="arrow" aria-hidden="true">→</span>
        <span className="num">{pct(now.p)}</span>
      </div>
    </div>
  );
}

export function StatTiles() {
  const vc = "version-change", er = "expert-ruling";
  return (
    <section aria-label="Measured results">
      <div className="proof">
        <Tile title="Outdated rule shown first" was={naive.groups[vc].outdated_above_hit5} now={dateFilter.groups[vc].outdated_above_hit5} />
        <Tile title="Right rule found, version changes" was={naive.groups[vc].at5} now={best.groups[vc].at5} />
        <Tile title="Right rule found, expert rulings" was={naive.groups[er].at5} now={best.groups[er].at5} />
      </div>
      <p className="proof-note">Naive search against rb_errata, on 224 labelled questions, top 5 results. <Link href="/results/">All results and how they were measured</Link></p>
    </section>
  );
}
