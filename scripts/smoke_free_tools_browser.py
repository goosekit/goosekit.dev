#!/usr/bin/env python3
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen
import sys

PAGES = [
    "/",
    "/tools/",
    "/all-tools/",
    "/use-cases/",
    "/compare/",
    "/json/",
    "/json-to-typescript/",
    "/json-yaml/",
    "/regex/",
    "/base64/",
    "/jwt/",
    "/diff/",
    "/url-encode/",
    "/curl-converter/",
    "/screenshot/",
    "/image-compressor/",
    "/pdf-editor/",
]


class SmokeParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self._in_title = False
        self.h1_count = 0

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True
        elif tag == "h1":
            self.h1_count += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def main():
    base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8765"
    failures = []
    for path in PAGES:
        url = base + path
        try:
            with urlopen(url, timeout=5) as response:
                status = response.status
                html = response.read().decode("utf-8", errors="ignore")
        except Exception as exc:
            failures.append(f"{path}: request failed: {exc}")
            continue
        parser = SmokeParser()
        parser.feed(html)
        if status != 200:
            failures.append(f"{path}: HTTP {status}")
        if not parser.title.strip():
            failures.append(f"{path}: missing title")
        if parser.h1_count < 1:
            failures.append(f"{path}: missing h1")
    if failures:
        print("FAILURES")
        print("\n".join(failures))
        return 1
    print(f"OK: smoke-tested {len(PAGES)} critical pages at {base}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
