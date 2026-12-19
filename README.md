# Washington, Oregon and California RV Dump Stations

[Explore the directory](https://blackline13.github.io/rv-dump-stations/) or [download the records](https://blackline13.github.io/rv-dump-stations/data.html).

An independent, free regional directory. The map, fonts, filters and data ship with the site. Browsing works offline after download. The hosted site uses an optional Supabase collector for visit reports and aggregate statistics.

Choose [California](https://blackline13.github.io/rv-dump-stations/california.html), [Oregon](https://blackline13.github.io/rv-dump-stations/oregon.html) or [Washington](https://blackline13.github.io/rv-dump-stations/washington.html) for a state-specific map and route guides. Downloads under `data/` use the file names `stations`, `washington`, `oregon` and `california` with CSV, JSON and GeoJSON extensions. A free dump listing can still have parking or access conditions.

## Update

1. Check the facility operator and any current closure notice. Change the record in `stations.json` and its `checked` date only after rechecking. Keep its `id` unchanged to preserve URLs. Keep separate approaches for divided highways.
2. Run `python build.py` with Python 3.10+ from the project folder. The script uses the standard library. If retiring a page, review inbound links and remove the retired HTML file from `docs/stations` or keep the historical listing marked closed.
3. Open `docs/index.html` or run `python -m http.server 8080 --bind 127.0.0.1 --directory docs` locally. Check search, directions, source links, closures and totals before committing the source and updated `docs` together.
4. GitHub Pages serves the `docs` directory on the main branch. For a different site address, change the base URL and the public issue link in `build.py`, then rebuild.

## Sitemap checks

The existing XML and text feeds list all canonical HTML pages. The additional [sitemap index](https://blackline13.github.io/rv-dump-stations/sitemap-index.xml) separates station pages for WA, OR and CA from maps, guides and other site pages. All four files sit at the project root. Submit the index once to monitor discovery by group. The build regenerates each file from the same data. Run python verify.py to check coverage and uniqueness before publishing.

## Data conventions

Keep the Search Console HTML verification file, BingSiteAuth.xml and the IndexNow verification file in the published project root. The build leaves them in place. Both sitemap.xml and its plain-text counterpart sitemap.txt use the same list of canonical URLs. Notify IndexNow only about changed URLs on future updates.

- `status` is a snapshot of dump availability. An open park does not prove its dump is open. Use `unknown` without reliable confirmation and `seasonal` for date-dependent restrictions.
- `fee` is the listed dump charge in USD. Zero requires an explicit source. Null means unknown. Keep `feeNote` and `access` attached for day-pass requirements, exceptions and future rates.
- `lat` and `lng` are approximate facility or address coordinates. `locationSource` is their provenance. Records marked `station` use agency dump station points. Follow posted signs for the actual inlet.
- The map uses regional terrain rasters derived from numerical [Mapzen terrain data](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) and simplified [Natural Earth](https://www.naturalearthdata.com/) vectors. Coverage is for trip planning. Full credits appear on the [data page](https://blackline13.github.io/rv-dump-stations/data.html).
- The list and individual pages work with JavaScript disabled. Every page has a canonical URL and links to data. `sitemap.xml` enumerates the pages. `llms.txt` is a supplementary directory index. Search engine discovery, indexing and citations are independent decisions by their providers.

The directory is a dated research snapshot. Review station status frequently, especially before seasonal changes. Corrections are welcome via public issues with a link to the operator.

## Trip planning

The [trip guides](https://blackline13.github.io/rv-dump-stations/guides.html) combine city comparisons, day visits, waived dump fees and highway guides. City links select the exact city field. The regular search field also matches nearby station names and addresses. Day-visit and free guides omit reported closures. Check status and seasonal restrictions separately.

- `allDay` describes dump hours. Unknown values are null. A 24-hour store alone does not qualify.
- `potable` describes drinking water on the property. Consult `waterNote` and ask about seasonal service and RV fills. Consult `lengthNote` for the scope of any rig size figure.
- `phoneLabel` identifies the office serving the station. `visitSources` lists supporting URLs separated by a vertical bar.
- Run `python verify.py` after building. This checks HTML links, guides, structured data, phone fields, sponsorship labels and all exports offline.

## Corrections and privacy

The published site sends visitor-approved observations to a private Supabase review queue. Review reports against operator sources. A GitHub draft is available for offline copies, JavaScript-free browsers and unconfirmed delivery. Posting a GitHub issue requires sign-in and makes it public. No report directly changes the catalog.

The collector accepts an anonymous insert through a publishable key. It checks dates, amounts and target identifiers against the directory. Private tables contain unlinked daily event totals and structured visit reports. The site cannot read these tables. The [privacy page](https://blackline13.github.io/rv-dump-stations/privacy.html) provides an opt-out and local export. Search Console and Bing Webmaster Tools provide separate external search reports.

When adding new IDs or filters, run `python targets.py` and refresh the private allowlist. Review the hosted migration history before changing the backend. The optional collector is limited to the production site in the browser code. A static copy needs no secret keys.

## Local service listings

The directory is informational. It does not accept bookings or payments. Unpaid service searches open Google Maps. The empty `partners.json` file keeps commercial placements off. For an approved placement the generator requires the exact state code, city, name, HTTPS website, category (campground, pump or rental) and type (sponsored or affiliate). Verify the operator, placement terms, hosting policy and required disclosures before activating any link. Listings are labeled and kept separate from the station rankings.
