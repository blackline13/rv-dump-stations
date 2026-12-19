# Washington, Oregon and California RV Dump Stations

[Explore the directory](https://rvdumpfinder.pages.dev/) or [download the records](https://rvdumpfinder.pages.dev/data).

An independent, free regional directory. The map, fonts, filters and data ship with the site. The site uses extensionless URLs at the domain root. The hosted site uses an optional Supabase collector for visit reports and aggregate statistics.

Choose [California](https://rvdumpfinder.pages.dev/california), [Oregon](https://rvdumpfinder.pages.dev/oregon) or [Washington](https://rvdumpfinder.pages.dev/washington) for a state-specific map and route guides. Downloads under `data/` use the file names `stations`, `washington`, `oregon` and `california` with CSV, JSON and GeoJSON extensions. A free dump listing can still have parking or access conditions.

## Build and release

Use Python 3.10+ with the standard library. Run these commands from the repository root.

```sh
python build_release.py
```

The script runs `build.py` and `verify.py` in a temporary directory. It checks links, anchors, structured data, datasets, maps and redirects. It does not deploy or contact external services.

- Upload `.release/cloudflare-pages.zip` to the existing Cloudflare Pages project for [rvdumpfinder.pages.dev](https://rvdumpfinder.pages.dev/). The ZIP contains the contents of `.release/dist/` at its root.
- Review the old-to-new URL pairs in `.release/mapping.csv` and the HTML redirects in `.release/legacy-docs/`. Leave `.release/` out of version control.
- After checking the new destinations, run `python build_release.py --write-docs` if the redirect pages need updating. Review the diff before committing. Both commands rebuild the ZIP.

GitHub Pages serves `docs/` on the main branch. Each historical HTML page provides a canonical URL, immediate meta refresh and a fallback link. On HTTPS, JavaScript also carries query strings and fragments to the new page. These are HTML redirects. GitHub Pages returns HTTP 200.

Keep the original GitHub Pages sitemaps, Google and Bing verification files, IndexNow key and static resources in `docs/`. Only the historical HTML pages listed in `docs/sitemap.txt` are replaced by `--write-docs`. Running `python build.py` directly in this checkout would overwrite those redirects.

## Updating records

Check operator notices before changing `stations.json` and the `checked` date. Preserve station IDs and separate directions on divided highways. The release fails if a historical page loses its destination. New Cloudflare pages need no legacy redirect.

The [sitemap](https://rvdumpfinder.pages.dev/sitemap.xml) and [sitemap index](https://rvdumpfinder.pages.dev/sitemap-index.xml) cover the current site. Submit changed URLs only when using IndexNow.

## Data conventions

- `status` is a snapshot of dump availability. An open park does not prove its dump is open. Use `unknown` without reliable confirmation and `seasonal` for date-dependent restrictions.
- `fee` is the listed dump charge in USD. Zero requires an explicit source. Null means unknown. Keep `feeNote` and `access` attached for day-pass requirements, exceptions and future rates.
- `lat` and `lng` are approximate facility or address coordinates. `locationSource` is their provenance. Records marked `station` use agency dump station points. Follow posted signs for the actual inlet.
- The map uses regional terrain rasters derived from numerical [Mapzen terrain data](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) and simplified [Natural Earth](https://www.naturalearthdata.com/) vectors. Coverage is for trip planning. Full credits appear on the [data page](https://rvdumpfinder.pages.dev/data).
- The list and individual pages work with JavaScript disabled. Every page has a canonical URL and links to data. `sitemap.xml` enumerates the pages. `llms.txt` is a supplementary directory index. Search engine discovery, indexing and citations are independent decisions by their providers.

The directory is a dated research snapshot. Review station status frequently, especially before seasonal changes. Corrections are welcome via public issues with a link to the operator.

## Trip planning

The [trip guides](https://rvdumpfinder.pages.dev/guides) combine city comparisons, day visits, waived dump fees and highway guides. City links select the exact city field. The regular search field also matches nearby station names and addresses. Day-visit and free guides omit reported closures. Check status and seasonal restrictions separately.

- `allDay` describes dump hours. Unknown values are null. A 24-hour store alone does not qualify.
- `potable` describes drinking water on the property. Consult `waterNote` and ask about seasonal service and RV fills. Consult `lengthNote` for the scope of any rig size figure.
- `phoneLabel` identifies the office serving the station. `visitSources` lists supporting URLs separated by a vertical bar.

## Corrections and privacy

The published site sends visitor-approved observations to a private Supabase review queue. Review reports against operator sources. A GitHub draft is available for offline copies, JavaScript-free browsers and unconfirmed delivery. Posting a GitHub issue requires sign-in and makes it public. No report directly changes the catalog.

The browser submits same-origin events to the Pages Function. A server-only credential authorizes validated writes. Browser access to private metrics and reports is not granted. Event totals represent actions, not unique people.

When adding new IDs or filters, run `python targets.py` and refresh the private allowlist. Review the hosted migration history before changing the backend. The optional collector is limited to the production site in the browser code. A static copy needs no secret keys.

## Local service listings

The directory is informational. It does not accept bookings or payments. Unpaid service searches open Google Maps. The empty `partners.json` file keeps commercial placements off. For an approved placement the generator requires the exact state code, city, name, HTTPS website, category (campground, pump or rental) and type (sponsored or affiliate). Verify the operator, placement terms, hosting policy and required disclosures before activating any link. Listings are labeled and kept separate from the station rankings.

## Pages deployment (v8)
Run python build_release.py. The output includes _worker.js, _routes.json and _headers. Deploy the dist directory with Pages advanced mode. Configure the write-only RV_WRITE_V8 secret in production outside Git. Never bundle credentials or owner reports. Keep fail-open static asset delivery enabled.
Browser counters are opt-in. One trusted interaction on an opted-in page is evidence of activity, not proof of identity. Automated requests are reported separately. A named crawler is only network-matched when its address is within the corresponding published ranges. Missing lists and failures downgrade the result to name only. No crawler receives special access.
