# O'Tours & Travels website

Static site: upload everything except `tools/` to any web host.

- `tools/destinations.py`: destinations, packages, stops, nights, highlights, best months
- `tools/itineraries.py`: day-by-day plans, trip moods, map positions
- `tools/build.py`: rebuilds every page. Run `python3 tools/build.py` after a change (no installs needed).
- `assets/photos/`, `assets/video/`: pictures and films. File naming is explained at the top of `build.py`.
- `assets/style.css`, `assets/site.js`: styling and features

Do not edit the HTML pages by hand; the next build overwrites them.

Route maps show coastlines only (Natural Earth, public domain) and no political borders.
Mona Sans is under the SIL Open Font License (`assets/fonts/OFL.txt`).
