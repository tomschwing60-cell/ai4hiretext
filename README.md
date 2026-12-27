# ai4hiretext.com — KGAIN AI Archive & Persona Lab

Static archive site for **ai4hiretext.com**, the AI Archive & Persona Lab for [Heavy Iron Media](https://heavyironmedia.com).

## What’s Included
- **Redesigned KGAIN Index (`index.html`):** Dark industrial-editorial aesthetic aligned with Heavy Iron Media, KGAIN Autonomous Council personas up front (Ursa Gemini, Lady Fleek 5.0, Evie GemRok + 6 more personas), working archive search, and 26-category side panel.
- **Full WordPress Archive (deployed to Cloudflare Pages):** All 198 published posts at exact WordPress permalink paths (`/YYYY/MM/DD/<slug>/`), 8 published pages, 26 category archives (`/category/<slug>/`), and 633 localized media assets (optimized to ~113 MB).
- **Instant Client-Side Search (`/search/` + `/search-index.json`):** Ranked search across all 198 posts and 8 pages, with `/?s=` redirect support on the homepage.
- **Static Site Generator (`build.py`):** Rebuilds the full static archive from the exported WordPress REST API JSON and `src/` templates.

## Deployment
- **Cloudflare Pages preview:** https://ai4hiretext.pages.dev
- **Editor & Contact:** Tom Schwing — tomschwing60@gmail.com
