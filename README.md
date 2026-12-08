# CP2K Website

Source repository for [cp2k.org](https://www.cp2k.org), built as a static site with [Astro](https://astro.build/).

## Content Migration Status

The website is currently being migrated from DokuWiki to Astro:

- **Current state:** Page sources still live in [`dokuwiki/pages/`](dokuwiki/pages/) in DokuWiki `.txt` format and must be converted into Astro Markdown files under `src/content/wiki/` by running [`./dokuwiki_to_astro.py`](dokuwiki_to_astro.py). Embedded images have already been copied to [`public/media/`](public/media/), while larger linked attachments (PDFs, tarballs, archives) remain hosted externally under `/_media/`.
- **Goal:** Over time, pages should be migrated from `dokuwiki/pages/` directly into `src/` (as native Markdown/Astro files) so they can be edited directly without the conversion step. Once all pages are migrated, `dokuwiki/` and `dokuwiki_to_astro.py` can be removed.

> **Note:** Until a page has been migrated to `src/`, edit its source in `dokuwiki/pages/` and re-run `./dokuwiki_to_astro.py` rather than editing the generated file in `src/content/wiki/`.

## Local Development

Requires Node.js (v22+) and Python 3.

```bash
# Install dependencies
npm install

# Convert DokuWiki pages into src/content/wiki/
./dokuwiki_to_astro.py

# Start the live-reload dev server (http://localhost:4321)
npm run dev
```

## Building the Static Site

```bash
./dokuwiki_to_astro.py
npm run build      # outputs static HTML to dist/
npm run preview    # serves dist/ locally at http://localhost:4321
```

## Container Build (`cp2k-ci`)

[`Dockerfile`](Dockerfile) (configured via [`cp2k-ci.conf`](cp2k-ci.conf)) converts the DokuWiki pages, builds the static site, and copies `dist/` to `/workspace/artifacts/`:

```bash
podman build -t cp2k-website .
```

## Repository Structure

```text
dokuwiki/pages/        Original DokuWiki .txt sources (to be migrated to src/)
dokuwiki_to_astro.py   Converts dokuwiki/pages/ -> src/content/wiki/
public/media/          Embedded static images served at /media/
src/
  content.config.ts    Astro content collection schema for wiki pages
  content/wiki/        Generated Markdown pages (and future migrated pages)
  layouts/             Page layouts (WikiLayout.astro)
  pages/               Astro routes ([...slug].astro)
  styles/              Global stylesheet
astro.config.mjs       Astro and KaTeX math configuration
Dockerfile             Container build for cp2k-ci
cp2k-ci.conf           cp2k-ci build configuration
```
