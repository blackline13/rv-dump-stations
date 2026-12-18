# Washington, Oregon and California RV Dump Stations

[Explore the directory](https://blackline13.github.io/rv-dump-stations/) or [download the records](https://blackline13.github.io/rv-dump-stations/data.html).

An independent, free regional directory. The map, fonts, filters and data ship with the site. No API key, account or database server is required for visitors.

Choose [California](https://blackline13.github.io/rv-dump-stations/california.html), [Oregon](https://blackline13.github.io/rv-dump-stations/oregon.html) or [Washington](https://blackline13.github.io/rv-dump-stations/washington.html) for a state-specific map and route guides. Downloads under `data/` use the file names `stations`, `washington`, `oregon` and `california` with CSV, JSON and GeoJSON extensions. A free dump listing can still have parking or access conditions.

## Update

1. Check the facility operator and any current closure notice. Change the record in `stations.json` and its `checked` date only after rechecking. Keep its `id` unchanged to preserve URLs. Keep separate approaches for divided highways.
2. Run `python build.py` with Python 3.10+ from the project folder. The script uses the standard library. If retiring a page, review inbound links and remove the retired HTML file from `docs/stations` or keep the historical listing marked closed.
3. Open `docs/index.html` or run `python -m http.server 8080 --bind 127.0.0.1 --directory docs` locally. Check search, directions, source links, closures and totals before committing the source and updated `docs` together.
4. GitHub Pages serves the `docs` directory on the main branch. For a different site address, change the base URL and the public issue link in `build.py`, then rebuild.

## Data conventions

Keep the Search Console HTML verification file, BingSiteAuth.xml and the IndexNow verification file in the published project root. The build leaves them in place. Both sitemap.xml and its plain-text counterpart sitemap.txt use the same list of canonical URLs. Notify IndexNow only about changed URLs on future updates.

- `status` is a snapshot of dump availability. An open park does not prove its dump is open. Use `unknown` without reliable confirmation and `seasonal` for date-dependent restrictions.
- `fee` is the listed dump charge in USD. Zero requires an explicit source. Null means unknown. Keep `feeNote` and `access` attached for day-pass requirements, exceptions and future rates.
- `lat` and `lng` are approximate facility or address coordinates. `locationSource` is their provenance. Records marked `station` use agency dump station points. Follow posted signs for the actual inlet.
- The map uses regional terrain rasters derived from numerical [Mapzen terrain data](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) and simplified [Natural Earth](https://www.naturalearthdata.com/) vectors. Coverage is for trip planning. Full credits appear on the [data page](https://blackline13.github.io/rv-dump-stations/data.html).
- The list and individual pages work with JavaScript disabled. Every page has a canonical URL and links to data. `sitemap.xml` enumerates the pages. `llms.txt` is a supplementary directory index. Search engine discovery, indexing and citations are independent decisions by their providers.

The directory is a dated research snapshot. Review station status frequently, especially before seasonal changes. Corrections are welcome via public issues with a link to the operator.
