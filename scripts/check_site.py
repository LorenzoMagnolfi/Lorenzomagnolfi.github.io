"""Smoke-test the rendered Jekyll site using only the Python standard library."""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def values(self, attr):
        return [attrs[attr] for _, attrs in self.tags if attr in attrs]


def check(root):
    for path in ["index.html", "research/index.html", "cv/index.html",
                 "sitemap/index.html", "terms/index.html", "404.html"]:
        page = Page(root / path)
        ids = page.values("id")
        assert len(set(ids)) == len(ids), f"Duplicate ID on {path}"
        assert len([t for t, _ in page.tags if t == "h1"]) == 1, path
        for ref in page.values("aria-controls") + page.values("aria-labelledby"):
            assert ref in ids, f"Missing target {ref} on {path}"
        for link in page.values("href") + page.values("src") + page.values("data"):
            url = urlsplit(link)
            if url.scheme in {"mailto", "https", "http"}:
                continue
            if link.startswith("#"):
                assert url.fragment in ids, f"Unknown fragment {link} on {path}"
                continue
            assert link.startswith("/"), f"Unexpected link {link} on {path}"
            target = root / unquote(url.path).lstrip("/")
            if target.is_dir():
                target = target / "index.html"
            assert target.is_file(), f"Broken link {link} on {path}"
        if path == "index.html":
            assert sum(t == "article" for t, _ in page.tags) == 3, "Expected three featured papers"
        if path == "research/index.html":
            assert {"published-papers", "working-papers", "work-in-progress", "software"} <= set(ids)
            assert sum(t == "article" for t, _ in page.tags) >= 21, "Incomplete research list"
            targets = page.values("aria-controls")
            assert len(set(targets)) == len(targets), "Duplicate summary controls"
            group = None
            papers = summaries = 0
            for tag, attrs in page.tags:
                if tag == "section":
                    group = attrs.get("id")
                elif tag == "article" and group in {"working-papers", "published-papers"}:
                    papers += 1
                elif "summary" in attrs.get("class", "").split():
                    assert group in {"working-papers", "published-papers"}, f"Unexpected summary in {group}"
                    assert attrs["id"] in targets, "Summary missing its control"
                    summaries += 1
            assert len(targets) == summaries == papers >= 17, "Missing or unexpected summary controls"
        print(f"Checked {path}")


if __name__ == "__main__":
    check(Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
