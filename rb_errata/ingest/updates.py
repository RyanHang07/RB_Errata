"""Slice 18: notice, register and size up a new Core Rules version.

Radiance was in force for 18 days before anything here noticed it. A new
version now takes this path, each step a make target:

1. `make check-updates`: the registry (data/sources.yaml) against Riot's
   Rules Hub. Exits 0 when up to date, 1 when the registry is behind, and 2
   when the hub could not be read: a check that saw nothing never says "up to
   date" (A62; the fan mirror it also read vanished and it went on reporting
   up to date).
2. `make add-version V=1.6 NOTES=<patch notes url> [PDF=<Riot CDN url>]`:
   downloads the PDF from Riot's CDN, checks that its SHA-1 is the one in the
   file name, and appends a validated registry entry. Without PDF it takes
   the one PDF on the Rules Hub that the registry lacks.
3. `make fetch dates`, then `make version-impact V=1.5`: what the new version
   changes, which labelled questions cite rules it touches, and the
   meaning-flipping changes to draft version-change questions from.
4. `make ingest`, `make recall METHOD=as-of`, `make mcp-check`, as before.

Until step 4, search_rules warns that a newer version is not ingested
(tools.freshness). Nothing here writes labels: a version-change question
needs the check A44 added (the whole old version and the FAQs of its window),
which is a person's job.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from enum import IntEnum
from pathlib import Path

import httpx
import yaml

from rb_errata.ingest import sources
from rb_errata.ingest.sources import CDN, RulesDoc, vkey

RULES_HUB = "https://playriftbound.com/en-us/rules-hub/"
IMPACT = Path("evals/impact")
_UA = {"User-Agent": "rb_errata (Riftbound rules research; non-commercial)"}
_CDN_PDF = re.compile(r"news_live/([0-9a-f]{40})\.pdf")
_CDN_URL = re.compile(re.escape(CDN) + r"/([0-9a-f]{40})\.pdf")
_NOTES = re.compile(r'href="([^"]*core-rules[^"]*patch-notes[^"]*)"')


# --- pure parts (unit-tested) --------------------------------------------------


class Check(IntEnum):
    """`make check-updates` exit codes: a scheduled job alerts on anything but 0."""

    CURRENT = 0
    BEHIND = 1
    UNKNOWN = 2  # nothing could be checked: never reported as up to date


def verdict(hub_read: bool, new_pdfs: list[str]) -> Check:
    """Pure: what a check that did or did not read the hub may conclude."""
    if new_pdfs:
        return Check.BEHIND
    return Check.CURRENT if hub_read else Check.UNKNOWN


def cdn_sha1(url: str) -> str:
    """The SHA-1 a Riot CDN PDF URL names, or SystemExit. Riot names these files by hash."""
    m = _CDN_URL.fullmatch(url.strip())
    if m is None:
        raise SystemExit(f"PDF={url!r}: expected Riot's CDN, like {CDN}/<40 hex>.pdf")
    return m[1]


def hub_links(html: str, registered_sha1: set[str]) -> tuple[list[str], list[str]]:
    """From a Rules Hub page: CDN PDF hashes not registered, and patch-notes links."""
    pdfs = sorted(set(_CDN_PDF.findall(html)) - registered_sha1)
    notes = sorted({u if u.startswith("http") else "https://playriftbound.com" + u
                    for u in _NOTES.findall(html)})  # fmt: skip
    return pdfs, notes


def entry_block(
    version: str, name: str, sha1: str, urls: list[str], notes: str, provenance: str
) -> str:
    """The YAML text appended to the registry. Appended, not re-dumped, so the
    file's comments survive; the caller validates the whole file before writing."""
    lines = [
        "",
        f'- version: "{version}"',
        f"  name: {name}" if name else "  name: null",
        f"  sha1: {sha1}",
        "  urls:",
        *[f"    - {u}" for u in urls],
        f"  patch_notes: {notes}",
        f"  provenance: {provenance}",
    ]
    return "\n".join(lines) + "\n"


def check_new(version: str, notes: str, registry: tuple[RulesDoc, ...]) -> None:
    """Refuse a version that is not strictly newer, or notes that are not Riot's."""
    if not re.fullmatch(r"\d+\.\d+", version):
        raise SystemExit(f"V={version!r}: expected MAJOR.MINOR, like 1.5")
    newest = registry[-1].version
    if vkey(version) <= vkey(newest):
        raise SystemExit(f"V={version}: the registry already reaches v{newest}")
    if not notes.startswith("https://playriftbound.com/"):
        # The effective date is parsed from this page (A16); a fan site's
        # summary is not the announcement.
        raise SystemExit("NOTES must be Riot's patch notes page on playriftbound.com")


# --- network ---------------------------------------------------------------------


def _client() -> httpx.Client:
    return httpx.Client(headers=_UA, follow_redirects=True, timeout=120)


def check_updates() -> tuple[list[str], Check]:
    """Report lines, and what the check could conclude."""
    registry = sources.load(sources.REGISTRY)
    registered = [d.version for d in registry]
    lines = [f"registry: v{registered[0]} to v{registered[-1]} ({len(registered)} versions)"]
    pdfs: list[str] = []
    hub_read = False
    with _client() as client:
        try:
            html = client.get(RULES_HUB).raise_for_status().text
        except httpx.HTTPError as exc:
            lines.append(f"Riot's Rules Hub unreachable from here ({type(exc).__name__}: {exc})")
        else:
            hub_read = True
            pdfs, notes = hub_links(html, {d.sha1 for d in registry})
            for h in pdfs:
                lines.append(f"NEW  the Rules Hub links a PDF not in the registry: {CDN}/{h}.pdf")
            known = {d.patch_notes for d in registry}
            for u in notes:
                if u not in known:
                    lines.append(f"     patch notes not in the registry: {u}")
    result = verdict(hub_read, pdfs)
    if result is Check.BEHIND:
        lines.append("Next: make add-version V=<version> NOTES=<Riot patch notes url>")
    elif result is Check.UNKNOWN:
        lines.append("COULD NOT CHECK: nothing was compared, so this is not 'up to date'. "
                     "Run it from a machine that can reach playriftbound.com.")  # fmt: skip
    else:
        lines.append("up to date (Riot's Rules Hub lists no PDF the registry lacks)")
    return lines, result


def _hub_pdf(client: httpx.Client, registry: tuple[RulesDoc, ...]) -> str:
    """The one Rules Hub PDF the registry lacks, as a CDN URL."""
    try:
        html = client.get(RULES_HUB).raise_for_status().text
    except httpx.HTTPError as exc:
        why = type(exc).__name__
        raise SystemExit(f"Riot's Rules Hub unreachable ({why}); pass PDF=") from None
    pdfs, _ = hub_links(html, {d.sha1 for d in registry})
    if len(pdfs) != 1:
        found = ", ".join(pdfs) or "none"
        raise SystemExit(f"the Rules Hub lists {len(pdfs)} unregistered PDFs ({found}); pass PDF=")
    return f"{CDN}/{pdfs[0]}.pdf"


def add_version(
    version: str,
    notes: str,
    pdf: str | None = None,
    name: str = "",
    registry_path: Path = sources.REGISTRY,
) -> list[str]:
    registry = sources.load(registry_path)
    check_new(version, notes, registry)
    with _client() as client:
        url = pdf or _hub_pdf(client, registry)
        sha1 = cdn_sha1(url)
        r = client.get(url)
        if r.status_code != 200:
            raise SystemExit(f"Riot's CDN returned {r.status_code} for {url}")
    got = hashlib.sha1(r.content).hexdigest()
    if got != sha1:
        # Riot names CDN files by SHA-1, so other bytes under that name are not its file.
        raise SystemExit(f"{url}: downloaded SHA-1 {got} does not match the file name")
    text = registry_path.read_text() + entry_block(
        version, name, sha1, [url], notes, "cdn-verified"
    )
    sources.parse(yaml.safe_load(text))  # the whole registry must still load
    registry_path.write_text(text)
    return [
        f"registered v{version} ({name or 'unnamed'}): sha1 {sha1}, from Riot's CDN",
        "Next, in order:",
        "  make fetch dates            # download it, parse its effective date",
        f"  make version-impact V={version}  # what it changes, which labels it touches",
        "  make ingest                 # embed (cached text is not re-embedded)",
        "  make recall METHOD=as-of    # the question set on the new corpus",
        "  make mcp-check              # the server against that run",
    ]


# --- version-impact ----------------------------------------------------------------


def impact(version: str) -> list[str]:
    """What `version` changes against the version before it, as refs and counts."""
    from rb_errata import tools
    from rb_errata.ingest.align import align, flip_score, normalise
    from rb_errata.labels.review import load_questions

    registry = sources.load(sources.REGISTRY)
    versions = [d.version for d in registry]
    if version not in versions or versions.index(version) == 0:
        raise SystemExit(f"v{version} is not a registered version with a predecessor")
    prev = versions[versions.index(version) - 1]
    old, new = tools.rules(prev), tools.rules(version)
    matches, added = align(list(old.values()), list(new.values()))
    status: dict[str, tuple[str, str | None]] = {}
    for m in matches:
        if m.new is None:
            status[m.old.number] = ("removed", None)
        elif normalise(m.old.text) != normalise(m.new.text):
            status[m.old.number] = ("changed", m.new.number)
        else:
            kind = "unchanged" if m.old.number == m.new.number else "renumbered"
            status[m.old.number] = (kind, m.new.number)
    changed = [m for m in matches if m.new is not None and status[m.old.number][0] == "changed"]
    removed = [n for n, (k, _) in status.items() if k == "removed"]

    touched: dict[str, list[str]] = {}
    for q in load_questions():
        hits = []
        for ref in q["expect_sources"]:
            if ref.startswith(f"core@{prev}:"):
                kind, to = status.get(ref.split(":", 1)[1], ("missing", None))
                if kind in ("changed", "removed"):
                    hits.append(f"{ref} {kind}" + (f" -> core@{version}:{to}" if to else ""))
        if hits:
            touched.setdefault(q["stratum"], []).append(f"{q['id']}: {'; '.join(hits)}")

    by_stratum: dict[str, int] = {}
    for q in load_questions():
        if any(r.startswith(f"core@{prev}:") for r in q["expect_sources"]):
            by_stratum[q["stratum"]] = by_stratum.get(q["stratum"], 0) + 1
    flips = sorted(changed, key=lambda m: -flip_score(m.old.text, m.new.text))  # type: ignore[union-attr]
    lines = [
        f"# Impact of core@{version} against core@{prev}",
        "",
        "Generated by `make version-impact`. Refs and counts only; rule text stays local.",
        "",
        f"Rules: {len(changed)} changed, {len(added)} added, {len(removed)} removed "
        f"(matched by wording, never by number; A15).",
        "",
        f"## Labelled questions citing a v{prev} rule that changed or was removed",
        "",
        "Their labels are dated before this version, so they stay right; a question "
        "dated after it would have to be rechecked.",
        "",
        f"| stratum | questions citing v{prev} | touched |",
        "|---|---|---|",
        *[f"| {s} | {n} | {len(touched.get(s, []))} |" for s, n in by_stratum.items()],
        "",
        *[f"- {line}" for s in by_stratum for line in touched.get(s, [])],
        "",
        "## Changes to draft version-change questions from",
        "",
        "Meaning-flipping wording first (may/must, not). A draft becomes a label only",
        "after the A44 check: the whole old version, and the FAQs published in its window.",
        "",
        "| old | new | flip score |",
        "|---|---|---|",
        *[f"| core@{prev}:{m.old.number} | core@{version}:{m.new.number} | "  # type: ignore[union-attr]
          f"{flip_score(m.old.text, m.new.text)} |" for m in flips[:25]],  # type: ignore[union-attr]
    ]  # fmt: skip
    return lines


def fresh_count(target: list[str], earlier: set[str]) -> int:
    """How many of a version's chunks had to be embedded fresh. Pure.

    The embedding cache is keyed by a chunk's text, so a chunk came from the
    cache exactly when an earlier version has one with identical text. Every
    copy of a new text counts, as in the ingest (pipeline._embed_all)."""
    return sum(1 for h in target if h not in earlier)


def reuse(version: str) -> str:
    """The ingest's "N embedded, M from cache" for `version`, recounted from
    the database (A59: Radiance's line was never seen)."""
    from rb_errata import config, db

    doc_id = f"core@{version}"
    settings = config.load()
    with db.connect(settings) as conn:
        rows = conn.execute(
            "SELECT document_id, content_hash FROM chunks WHERE model_digest = "
            "(SELECT model_digest FROM chunks WHERE document_id = %s LIMIT 1)",
            (doc_id,),
        ).fetchall()
    target = [str(h) for d, h in rows if d == doc_id]
    if not target:
        raise SystemExit(f"{doc_id}: no chunks in the database; run `make ingest`")
    earlier = {
        str(h)
        for d, h in rows
        if str(d).startswith("core@") and vkey(str(d).split("@")[1]) < vkey(version)
    }
    fresh = fresh_count(target, earlier)
    return (f"{doc_id}: {len(target)} chunks, {fresh} embedded fresh "
            f"({fresh / len(target):.0%}), {len(target) - fresh} from cache")  # fmt: skip


def write_impact(version: str) -> Path:
    IMPACT.mkdir(parents=True, exist_ok=True)
    out = IMPACT / f"core-{version}.md"
    out.write_text("\n".join(impact(version)) + "\n")
    return out


# --- one command for the whole path ------------------------------------------------


def integrate(
    version: str,
    notes: str,
    effective_file: Path = Path("data/effective_dates.json"),
    *,
    pdf: str | None = None,
    name: str = "",
) -> int:
    """Every step of the new-version path, each as its own process.

    Separate processes because `add-version` changes the registry that every
    module loads at import; an in-process chain would ingest with the old one.
    Stops at the first failing step, and before the database is rebuilt if the
    new version's effective date was not parsed: A16 would refuse it anyway,
    and a corpus rebuilt without it would only look up to date.
    """
    import sys

    def step(*args: str) -> int:
        print(f"\n=== make {' '.join(args)}", flush=True)
        return subprocess.run([sys.executable, "-m", "rb_errata.cli", *args]).returncode

    registered = [d.version for d in sources.load(sources.REGISTRY)]
    extra = [*(["--pdf", pdf] if pdf else []), *(["--name", name] if name else [])]
    if version not in registered and step("add-version", version, "--notes", notes, *extra):
        return 1
    for name in ("fetch", "dates"):
        if step(name):
            return 1
    dated = {r["version"]: r for r in json.loads(effective_file.read_text())}
    if dated.get(version, {}).get("status") != "known":
        reason = dated.get(version, {}).get("reason", "no row")
        print(f"\nSTOP: v{version}'s effective date was not parsed ({reason}).\n"
              "Run `make dates-debug` and paste its output; nothing was re-ingested.")  # fmt: skip
        return 1
    print(f"\nv{version} effective {dated[version]['effective']} ({dated[version]['basis']})")
    later: list[tuple[str, ...]] = [
        ("version-impact", version),
        ("ingest",),
        ("recall", "--method", "as-of"),
        ("mcp-check",),
    ]
    for args in later:
        if step(*args):
            return 1
    print(f"\nv{version} integrated. Commit data/, evals/ and push.")
    return 0
