# How oronorte.com is organized

One homepage per language: `/` (EN), `/es/`, `/pt/`. Each is generated; don't edit them by hand.

| What you want to change | Edit this | Then |
|---|---|---|
| Opening (intro, 3D jewel, "open all night" hero, 2:47 a.m. story, moving words) text | `_src/v2/strings.json` (en / es / pt) | `python3 _tools/build_home.py` |
| Opening layout / styles | `_src/v2/home_top.html`, `_src/v2/home_top.css` | build |
| Opening motion (scroll, story, loader) | `assets/v2/home.js` | none |
| 3D jewel model / lighting | `_src/v2/scene.js` | bundle with esbuild to `assets/v2/scene.min.js` (command in DESIGN.md / premium-website-build skill), no rebuild of pages needed |
| "Platform" button + "Explore the full platform" shortcuts | `_src/classic/*.html` (nav) and `_src/v2/home_top.html` + `strings.json` (v_p*) | build |
| Everything below the opening (NORTE section, outcomes, 3D engine, tour, command center, agents, finder, pricing, FAQ, waitlist, footer) | `_src/classic/en.html` (+ `es.html`, `pt.html`; their text lives in the `T = {en,es,pt}` object inside each) | build |
| Founder video (next to the letter) | `media/web/founder-{en,es}.mp4` + `.jpg` posters; markup in `_src/classic/*.html` (`.fvid`) | build |
| Statistics page (EN / ES) | `STATS` in `_tools/build_stats.py` (every number keeps its source link) | `python3 _tools/build_stats.py` |
| Service pages: NORTE (EN/ES), NORTE by business type (restaurants, salons, auto repair, home services), AI agent team plans and websites (prices from the web studio price list) | `IND`, `FACTS`, `PLANS` in `_tools/build_services.py` (facts must match the homepage offer) | `python3 _tools/build_services.py`, then add new pages to `sitemap.xml` and `llms.txt` |
| SEO titles / descriptions for the homepages | `META` in `_tools/build_home.py` | build |
| Share images | `og-en.jpg`, `og-es.jpg`, `og-pt.jpg` (1200x630) | none |

Other pages are plain files: `/pilot/` (fit check), `/support/` (Ask NORTE demo), `/start/` (AI-readiness quiz), `/org-chart/`, `privacy.html`, `terms.html`.
`/platform/` and `/preview/` only forward to the homepage (old links keep working).

Before publishing: run the checks in DESIGN.md (phone 390x844 + desktop screenshots, `_tools/a11y_audit.py`, no console errors). Update `sitemap.xml` lastmod when pages change.

Search engines: `robots.txt` names the AI crawlers; `.github/workflows/indexnow.yml` sends every sitemap URL to IndexNow (Bing and others) after each sitemap change. The key file is `<key>.txt` at the root; don't delete it.
