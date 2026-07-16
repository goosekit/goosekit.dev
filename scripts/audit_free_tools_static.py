#!/usr/bin/env python3
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
COMMERCIAL_RE = re.compile(
    r"(/go/|/ship-it-kit|/stripe-|/billing-|/pro/|\bcheckout\b|buy now|request .*review|monthly support)",
    re.I,
)
COMMERCIAL_LINK_PREFIXES = (
    "/go/",
    "/pro/",
    "/ship-it-kit",
    "/stripe-",
    "/billing-",
    "/api/",
)
EXCLUDED_PREFIXES = (
    "blog/",
    "go/",
    "golden-goose/",
    "ship-it-kit",
    "stripe-",
    "billing-",
    "nextjs-",
    "refund-radar/",
    "goose-monitor/",
    "api/",
    "pro/",
    "compare/ship-it-kit",
    "marketing/",
    "stats/",
)


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self._in_title = False
        self.description = ""
        self.h1_count = 0
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self._in_title = True
        elif tag == "meta" and attrs.get("name", "").lower() == "description":
            self.description = attrs.get("content", "").strip()
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def html_pages():
    return sorted(p for p in ROOT.glob("**/index.html") if ".git" not in p.parts)


def is_free_tool_page(path):
    rel = path.relative_to(ROOT).as_posix()
    return not rel.startswith(EXCLUDED_PREFIXES)


def local_target_exists(href):
    path = urlsplit(href).path
    if not path or path.startswith(("mailto:", "tel:", "#")):
        return True
    if path == "/":
        return (ROOT / "index.html").exists()
    if path.endswith("/"):
        return (ROOT / path.lstrip("/") / "index.html").exists()
    return (ROOT / path.lstrip("/")).exists()


def disallowed_paths():
    paths = []
    robots = ROOT / "robots.txt"
    if not robots.exists():
        return paths
    for line in robots.read_text(encoding="utf-8").splitlines():
        if line.startswith("Disallow: "):
            value = line.split(": ", 1)[1].strip()
            if value and not value.endswith(".md"):
                paths.append(value)
    return paths


def sitemap_urls():
    sitemap = ROOT / "sitemap.xml"
    if not sitemap.exists():
        return []
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    root = ET.fromstring(sitemap.read_text(encoding="utf-8"))
    return [urlsplit(loc.text or "").path for loc in root.findall(".//sm:loc", ns)]


def main():
    failures = []
    warnings = []
    free_pages = [p for p in html_pages() if is_free_tool_page(p)]

    for page in free_pages:
        rel = page.relative_to(ROOT).as_posix()
        text = page.read_text(encoding="utf-8", errors="ignore")
        audit_text = text.replace("not_a_lead_not_checkout_not_revenue", "")
        parser = PageParser()
        parser.feed(text)
        if not parser.title.strip():
            failures.append(f"{rel}: missing <title>")
        if not parser.description:
            failures.append(f"{rel}: missing meta description")
        if parser.h1_count < 1:
            failures.append(f"{rel}: missing h1")
        if COMMERCIAL_RE.search(audit_text):
            warnings.append(f"{rel}: commercial wording/link found")
        for href in parser.links:
            if href.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            local_path = urlsplit(href).path
            if local_path.startswith(COMMERCIAL_LINK_PREFIXES):
                failures.append(f"{rel}: free page links to commercial route {href}")
            if not local_target_exists(href):
                failures.append(f"{rel}: broken local link {href}")

    disallowed = disallowed_paths()
    for path in sitemap_urls():
        if any(path.startswith(prefix) for prefix in disallowed):
            failures.append(f"sitemap.xml: disallowed URL included: {path}")

    if warnings:
        print("WARNINGS")
        print("\n".join(warnings))
    if failures:
        print("FAILURES")
        print("\n".join(failures))
        return 1
    print(f"OK: audited {len(free_pages)} indexable/free-tool HTML pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
