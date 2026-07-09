# Goosekit Free Tools Reset Report - 2026-07-09

## Summary

Reset pass completed on branch `free-tools-reset`.

The site now keeps the free-tool surfaces as the crawlable core, removes residual ad tags, and marks old commercial/support offer pages as non-indexable. Free tool pages remain focused on browser-based utility, no signup, and internal discovery.

## Changes

- Removed remaining ad placements and ad-loader scripts from blog pages that still contained `async-ad`, `adsbygoogle`, or `pagead2` references.
- Added `noindex, follow` to legacy paid/commercial support pages:
  - Ship It Kit sales/setup pages
  - Stripe/Supabase billing support pages
  - Next.js/Supabase/Stripe setup-help page
- Added robots exclusions for the same legacy commercial page groups.
- Refreshed sitemap `lastmod` dates for hot free-tool pages, key directory pages, and blog pages touched during this reset.
- Confirmed that `/api/` and `/pro/` already redirect users toward free tools and stay `noindex, follow`.

## Verification

- Static HTTP smoke test passed for:
  - `/`
  - `/tools/`
  - `/all-tools/`
  - `/json/`
  - `/regex/`
  - `/jwt/`
  - `/hash/`
  - `/base64/`
  - `/screenshot/`
  - `/api/`
  - `/pro/`
  - `/robots.txt`
  - `/sitemap.xml`
- Critical pages have one H1, a meta description, and a canonical link.
- Internal link scan on homepage, directory pages, and hot tools found 0 missing local links.
- `sitemap.xml` parses as valid XML.
- `node --check` passed for:
  - `site-header.js`
  - `site-header-homefix.js`
  - `posthog.js`
- Chromium headless smoke test passed for the same critical pages using an isolated temporary Jim profile under `/tmp`.

## Remaining Risks

- This is a static-site reset, not a full browser interaction QA of every tool.
- The old commercial pages still exist for separation/history, but are noindexed and blocked from robots crawl paths.
- No PR opened automatically; branch is ready for review.

## Recommended Next Action

Deploy this branch, then submit the refreshed sitemap and the hot free-tool URLs to the existing IndexNow/Search Console workflow.
