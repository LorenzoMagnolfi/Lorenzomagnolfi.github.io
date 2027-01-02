"""Smoke-test the rendered Jekyll site using only the Python standard library."""

import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.structured = []
        self.in_structured = False
        self.links = []  # (attributes, text) of every <a>
        self.open_links = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.structured.append("")
            self.in_structured = True
        if tag == "a":
            self.open_links.append([attrs, ""])

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_structured = False
        if tag == "a" and self.open_links:
            self.links.append(tuple(self.open_links.pop()))

    def handle_data(self, data):
        if self.in_structured:
            self.structured[-1] += data
        for link in self.open_links:
            link[1] += data

    def values(self, attr):
        return [attrs[attr] for _, attrs in self.tags if attr in attrs]


def check(root):
    from xml.etree import ElementTree
    from paper_aliases import ALIASES

    papers = sorted(p.relative_to(root).as_posix() for p in root.glob("research/*/index.html"))
    assert len(papers) >= 16, "Missing paper pages"
    urls = {node.text for node in ElementTree.parse(root / "sitemap.xml").iterfind(".//{*}loc")}
    for old, current in ALIASES.items():
        data = (root / old).read_bytes()
        assert data.startswith(b"%PDF") and data == (root / "files/papers" / current).read_bytes(), old
    for path in papers + ["index.html", "research/index.html", "bio/index.html", "cv/index.html",
                 "sitemap/index.html", "privacy/index.html", "404.html"]:
        page = Page(root / path)
        if path in papers:
            article = json.loads(page.structured[0])
            assert len(article["abstract"].strip()) > 100, f"Missing abstract on {path}"
            assert sum(tag == "h2" for tag, _ in page.tags) == 1, path
            assert sum(a.get("class") == "paper-abstract" for _, a in page.tags) == 1, path
            html = (root / path).read_text(encoding="utf-8")
            assert "<h2>Abstract</h2>" in html and "<h2>Summary</h2>" not in html, path
            assert article["url"] in urls and article["url"].endswith("/" + path[:-10]), path
            meta = {a.get("name"): a.get("content") for tag, a in page.tags if tag == "meta"}
            assert article["headline"] == meta["citation_title"] and article["headline"], path
            assert len(article["author"]) >= 2 and meta["citation_publication_date"], path
            if "citation_pdf_url" in meta:
                assert (root / urlsplit(meta["citation_pdf_url"]).path.lstrip("/")).is_file(), path
            # The header marks Research as the current section of a paper page.
            current = [a.get("href") for tag, a in page.tags if tag == "a" and a.get("aria-current")]
            assert current == ["/research/"], f"Research is not marked as current on {path}"
            # Papers and outside links open in a new tab, as they do on the research page.
            for attrs, _ in page.links:
                href = attrs.get("href", "")
                if href.startswith(("http", "/files/papers/")):
                    assert attrs.get("target") == "_blank" and "noopener" in attrs.get("rel", ""), \
                        f"{href} on {path} should open in a new tab"
        ids = page.values("id")
        assert len(set(ids)) == len(ids), f"Duplicate ID on {path}"
        assert len([t for t, _ in page.tags if t == "h1"]) == 1, path
        for ref in page.values("aria-controls") + page.values("aria-labelledby"):
            assert ref in ids, f"Missing target {ref} on {path}"
        for attrs, text in page.links:
            # Icon-only links must still carry a name for screen readers.
            assert text.strip() or attrs.get("aria-label"), f"Unnamed link {attrs.get('href')} on {path}"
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
        previews = [a["content"] for _, a in page.tags if a.get("property") == "og:image"]
        assert len(previews) == 1, f"Expected one preview image on {path}"
        image = root / unquote(urlsplit(previews[0]).path).lstrip("/")
        assert image.is_file(), f"Missing preview image {previews[0]} on {path}"
        for block in page.structured:
            json.loads(block)  # raises if the structured data is not valid JSON
        if path == "index.html":
            assert sum(t == "article" for t, _ in page.tags) == 3, "Expected three featured papers"
            assert len(page.structured) == 1, "Expected structured data on the homepage"
            assert sum(t == "svg" for t, _ in page.tags) >= 3, "Expected the profile icons"
        if path == "bio/index.html":
            assert len({a.get("href") for a, _ in page.links} & {"/" + p[:-10] for p in papers}) >= 5
            fallbacks = sum(a.get("href") == "/research/" for a, _ in page.links)
            assert fallbacks == 1, "Unexpected generic research link on Bio"
        if path == "research/index.html":
            assert {"/" + p[:-10] for p in papers} <= set(page.values("href")), "Unlinked paper"
            assert {"published-papers", "working-papers", "work-in-progress", "software"} <= set(ids)
            assert sum(t == "article" for t, _ in page.tags) >= 21, "Incomplete research list"
            targets = page.values("aria-controls")
            assert len(set(targets)) == len(targets), "Duplicate summary controls"
            group = None
            paper_count = summaries = 0
            for tag, attrs in page.tags:
                if tag == "section":
                    group = attrs.get("id")
                elif tag == "article" and group in {"working-papers", "published-papers"}:
                    paper_count += 1
                elif "summary" in attrs.get("class", "").split():
                    assert group in {"working-papers", "published-papers"}, f"Unexpected summary in {group}"
                    assert attrs["id"] in targets, "Summary missing its control"
                    summaries += 1
            assert len(targets) == summaries == paper_count >= 17, "Missing or unexpected summary controls"
        print(f"Checked {path}")
    assert (root / "terms/index.html").is_file(), "Missing redirect from the old /terms/ address"


if __name__ == "__main__":
    check(Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
