# O'Tours & Travels website

Plain HTML and CSS, with one small script. No build step: open `index.html`, or upload the folder to any web host.

- `index.html`: home page with month finder, trip planner and contact details
- `international.html`, `domestic.html`, `wildlife.html`: packages
- `assets/style.css`: all styling. Brand colours are at the top.
- `assets/site.js`: WhatsApp planner, shortlist, rail buttons
- `assets/img/`: logo (SVG and transparent PNG, dark and light) and destination artwork

**Change a package:** find its `<article class="pack">`. In the route, `--n:2` is the number of nights and sets the length of the line; update the visible text to match, along with the total nights and the "Get price" message.

**Use a photo instead of artwork:** put the photo in `assets/img/` and change the `src` of that `<img>`.

**Change a best month:** edit the `m1` to `m12` classes on the home page rail, and the month strip on the package page.

The Mona Sans font is under the SIL Open Font License (`assets/fonts/OFL.txt`).
