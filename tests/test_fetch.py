import hashlib
from pathlib import Path

import httpx

from rb_errata.ingest.fetch import fetch_pdf
from rb_errata.ingest.sources import CORE_RULES, RulesDoc

GOOD = b"%PDF-1.7 the right bytes"
DOC = RulesDoc(
    "core", "9.9", hashlib.sha1(GOOD).hexdigest(),
    ("https://cdn.test/a.pdf", "https://mirror.test/a.pdf"), None, "test",
)  # fmt: skip


def client(responses: dict[str, tuple[int, bytes]]) -> httpx.Client:
    def handle(req: httpx.Request) -> httpx.Response:
        code, body = responses.get(str(req.url), (404, b""))
        return httpx.Response(code, content=body)

    return httpx.Client(transport=httpx.MockTransport(handle))


def test_wrong_bytes_are_refused_and_the_next_url_is_tried(tmp_path: Path) -> None:
    c = client({DOC.urls[0]: (200, b"tampered"), DOC.urls[1]: (200, GOOD)})
    line, url = fetch_pdf(DOC, c, tmp_path)
    assert url == DOC.urls[1] and line.startswith("obtained")
    assert (tmp_path / DOC.filename).read_bytes() == GOOD


def test_no_matching_source_fails_and_leaves_nothing_behind(tmp_path: Path) -> None:
    line, url = fetch_pdf(DOC, client({DOC.urls[0]: (200, b"tampered")}), tmp_path)
    assert line.startswith("FAILED") and url == ""
    assert list(tmp_path.iterdir()) == []


def test_every_source_is_pinned_and_served_by_riot() -> None:
    # A62: the fan mirror went away; Riot's CDN is the only source left.
    for doc in CORE_RULES:
        assert len(doc.sha1) == 40
        assert all(u.startswith("https://cmsassets.rgpub.io/") for u in doc.urls)
        assert doc.downloadable == (doc.provenance != "unavailable")


def test_unavailable_version_is_reported_missing_not_failed(tmp_path: Path) -> None:
    gone = RulesDoc("core", "9.8", DOC.sha1, (), None, "unavailable")
    line, url = fetch_pdf(gone, client({}), tmp_path)
    assert line.startswith("missing") and url == ""
    assert "refused" in line


def test_unavailable_version_uses_a_verified_local_copy(tmp_path: Path) -> None:
    gone = RulesDoc("core", "9.8", DOC.sha1, (), None, "unavailable")
    (tmp_path / gone.filename).write_bytes(GOOD)
    line, _ = fetch_pdf(gone, client({}), tmp_path)
    assert line.startswith("cached")
