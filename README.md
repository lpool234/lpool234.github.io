# Junge Grüne Luzern – README

## Contribution and administration

1. **Getting started:** A GitHub account is required. Send the email address associated with your GitHub account to the admin so you can be added to the project.
2. **Merging:** Do not merge into `main` (or `master`) without the admin’s permission. Changes should be proposed as a pull request and merged only after admin approval.
3. **Hosting and domain:** Hosting and domain linking are managed by the admin. Do not change hosting, DNS, or domain settings yourself.

By default, anybody cannot push directly to `main`. Only collaborators with write access can push. Other users can fork the repository and open pull requests.

## Project handoff for another Mistral instance

### Project

- Static GitHub Pages website for **Junge Grüne Luzern**.
- Repository: `https://github.com/lpool234/lpool234.github.io`
- Local checkout: `D:\Projects\jg\jungegrueneluzern.ch`
- Git Bash path: `/d/Projects/jg/jungegrueneluzern.ch`
- No build step, backend, CMS, or framework. Plain HTML, CSS, and JavaScript.
- Default branch: `main`.

### Conventions

- Read `AGENTS.md` first. German visible text and user-visible comments must use the Stern for gendering, e.g. `Kandidat*innen`.
- Keep each idea under `ideas/` self-contained where practical: own `index.html`, CSS, JS, and assets.
- Use local assets rather than hotlinking TYPO3 asset URLs.
- Present all images on websites only as WebP (`.webp`).
- The root gallery is rendered from `ideas/assets/gallery.js`; add new ideas there.

### Development server

Start the no-cache development server from this repo:

```bash
cd /d/Projects/jg/jungegrueneluzern.ch
python serve.py 8471
```

`serve.py` maps the sibling repos onto `/malinezimmermann.ch/` and `/jglu27.ch/`, so the gallery cards work locally.

Useful URLs:

- Ideen-Galerie (Site-Root): http://localhost:8471/
- Maline page: http://localhost:8471/malinezimmermann.ch/
- Wahlen 2027 ideas: http://localhost:8471/jglu27.ch/

The server was responding with HTTP 200 at the last check.

### Related repositories

- `D:\Projects\jg\malinezimmermann.ch` (GitHub: `lpool234/malinezimmermann.ch`, live: https://lpool234.github.io/malinezimmermann.ch/) — Kandidat*innen-Seite Maline Zimmermann, formerly the site root here.
- `D:\Projects\jg\jglu27.ch` (GitHub: `lpool234/jglu27.ch`, live: https://lpool234.github.io/jglu27.ch/) — Wahlen 2027 ideas formerly under `ideas/`: `lu-header-footer/` (incl. `wahlen.html`), `kandidatinnen-karten/`, `kandidatinnen-karten-v2/`.

The gallery cards for these repos link to `/malinezimmermann.ch/` and `/jglu27.ch/` when running locally (`serve.py` serves the sibling directories under those prefixes) and to the GitHub Pages URLs above when deployed.

### Repository map

#### Root gallery

- `index.html` — Ideen-Übersicht (Site-Root).
- `ideas/assets/gallery.js` — idea registry and card rendering.
- `ideas/assets/style.css` — gallery styles.

#### `ideas/limesurvey/`

LimeSurvey test clients (JgLuPledgeApi plugin): `limeSurveyClientTest.html` (API/JSON), `api-demo.html` (XLS demo), plus `vendor/` and `data/`.

#### Other ideas

- `ideas/fab-maline/` — original standalone FAB demo.
- `ideas/kanton-karte/` — hidden from the gallery.
- `ideas/karten-erstellung/` — existing idea.

### Git state

- Check `git status` and `git log` for the current branch and commits.
- Local uncommitted change: `.gitignore` adds `infrastructure.md` to the ignore list.

### Explicit user preferences to preserve

- No visible “Wahlen” heading; a visually hidden `<h1>` is used for accessibility.
- No back button for the embedded candidate cards.
- Topic descriptions are always white.
- Image cards on the Wahlen page have no rounded corners.
- Maline Themen cards have no rounded corners and one card per row.
