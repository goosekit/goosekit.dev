#!/bin/bash
# Goosekit free-tools audit guard.
#
# The current Goosekit posture is free, browser-based tools first:
# no checkout, pricing, paid offer, or sales-helper links should be promoted
# from the main free tool surfaces.

ROOT="${1:-$HOME/goosekit.dev}"
FAILED=0
PASSED=0

pass() { echo "  OK  $1"; PASSED=$((PASSED+1)); }
fail() { echo "  FAIL $1"; FAILED=$((FAILED+1)); }

echo "============================================="
echo "Goosekit - Free Tools Regression Audit"
echo "Root: $ROOT"
echo "============================================="
echo ""

FREE_SURFACES="
index.html
all-tools/index.html
tools/index.html
tools/for-developers/index.html
tools/for-designers/index.html
tools/for-students/index.html
base64/index.html
json/index.html
hash/index.html
text-case/index.html
diff/index.html
json-yaml/index.html
image-to-pdf/index.html
regex/index.html
jwt/index.html
password/index.html
sql-formatter/index.html
"

COMMERCIAL_HREF_PATTERN='href="(/ship-it-kit/|/ship-it-kit-|/go/ship-it-kit/|/go/billing-reliability/|/billing-health-support/|/billing-reconciliation-query-builder/|/nextjs-supabase-stripe-setup-help/|/stripe-[^"]*|https://shipitstudio\.lemonsqueezy\.com|https://[^"]*gumroad)'
COMMERCIAL_COPY_PATTERN='checkout|buy now|buy it|get access|pricing|paid offer|EUR|€[0-9]|Lemon Squeezy|Gumroad'

echo "--- Check 1: free surfaces do not promote paid paths ---"
for rel in $FREE_SURFACES; do
  file="$ROOT/$rel"
  if [[ ! -f "$file" ]]; then
    fail "$rel missing"
    continue
  fi

  if grep -Eiq "$COMMERCIAL_HREF_PATTERN" "$file"; then
    fail "$rel has commercial href"
    grep -Ein "$COMMERCIAL_HREF_PATTERN" "$file" | head -3 | sed 's/^/    /'
  else
    pass "$rel has no commercial href"
  fi
done

echo ""
echo "--- Check 2: core tool hero copy stays free-first ---"
CORE_TOOLS="base64 json hash text-case diff json-yaml image-to-pdf regex jwt password sql-formatter"
for page in $CORE_TOOLS; do
  file="$ROOT/$page/index.html"
  if [[ ! -f "$file" ]]; then
    fail "$page/index.html missing"
    continue
  fi

  head_chunk="$(sed -n '1,220p' "$file")"
  if echo "$head_chunk" | grep -Eiq "$COMMERCIAL_COPY_PATTERN"; then
    fail "$page hero/head contains commercial copy"
    echo "$head_chunk" | grep -Ein "$COMMERCIAL_COPY_PATTERN" | head -3 | sed 's/^/    /'
  elif echo "$head_chunk" | grep -Eiq 'free|no signup|browser|client-side|offline|privacy|no upload'; then
    pass "$page is free/privacy positioned"
  else
    fail "$page lacks obvious free/privacy positioning in head"
  fi
done

echo ""
echo "--- Check 3: local linked assets exist ---"
missing_refs=$(
  python3 - "$ROOT" <<'PY'
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import sys

root = Path(sys.argv[1])

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self.refs.append(attrs["href"])
        if tag == "link" and attrs.get("href"):
            self.refs.append(attrs["href"])
        if tag == "script" and attrs.get("src"):
            self.refs.append(attrs["src"])

for html in root.rglob("index.html"):
    if ".git" in html.parts:
        continue
    parser = Links()
    parser.feed(html.read_text(errors="ignore"))
    for ref in parser.refs:
        if ref.startswith(("http:", "https:", "mailto:", "tel:", "#", "data:", "javascript:")):
            continue
        path = urlparse(ref).path
        if not path or path.startswith("//"):
            continue
        target = root / path.lstrip("/") if path.startswith("/") else html.parent / path
        if target.is_dir():
            target = target / "index.html"
        if not target.exists():
            print(f"{html.relative_to(root)} -> {ref}")
PY
)

if [[ -n "$missing_refs" ]]; then
  fail "missing local references found"
  echo "$missing_refs" | head -20 | sed 's/^/    /'
else
  pass "all local links/assets resolve"
fi

echo ""
echo "============================================="
echo "Summary: $PASSED passed, $FAILED failed"
echo "============================================="

if [[ $FAILED -gt 0 ]]; then
  exit 1
fi

exit 0
