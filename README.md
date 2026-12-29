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

Start the no-cache development server with:

```bash
cd /d/Projects/jg/jungegrueneluzern.ch
python serve.py 8471
```

Useful URLs:

- Maline page (Site-Root): http://localhost:8471/
- Ideen-Galerie: http://localhost:8471/ideas/
- Wahlen page: http://localhost:8471/ideas/lu-header-footer/wahlen.html

- Kandidat*innen-Karten: http://localhost:8471/ideas/kandidatinnen-karten/

The server was responding with HTTP 200 at the last check.

### Repository map

#### Root gallery

- `index.html`
- `ideas/assets/gallery.js` — idea registry and card rendering.
- `ideas/assets/style.css` — gallery styles.
- The lu-header-footer gallery card reads **“Design einer möglichen Integration in Webseite”**.

#### `ideas/lu-header-footer/`

Fallback header/footer in the style of `https://jungegruene.ch/lu/`.

- `index.html` redirects to `wahlen.html`.
- `wahlen.html` is the main page.
- `style.css` contains shared tokens, fonts, header/navigation, flyouts, and footer.
- `wahlen.css` contains the Wahlen page layout, image cards, embedded candidate cards, and topics.
- `wahlen.js` contains flyout and embedded-view behavior.
- `fab.css` contains the Maline floating action button and native popover.
- `research/jungegruene-lu-header-footer.md` documents the TYPO3/Tailwind research.

Important Wahlen behavior:

- Two square image cards: Regierungsrat and Kantonsrat.
- Clicking **Kantonsrat** embeds the Kandidat*innen-Karten full-width inside the Wahlen page.
- There is intentionally **no back button**; reload the page to return to the two cards.
- The topics section is titled **“Wofür wir stehen”** and contains nine cards from jungegruene.ch/lu.
- Topic cards are left-aligned, 75% width, alternating green/magenta, with white descriptions.
- On hover, topic cards grow 1rem to the right.
- Fonts: Bowlby One SC for display text, Mada for body text.
- The Maline FAB is fixed at the bottom right and uses the native Popover API without JavaScript. Its facts/topics are still lorem ipsum placeholders.

#### Site-Root (`index.html`)

Candidate page for Maline Zimmermann (live at the site root).

- `index.html`, `style.css`, `maline.js`, `images/malinezimmermann.ch/`, `fonts/`.
- Navigation uses a white sticky 64px bar, logo and section links on the left, Instagram icon on the right, and magenta hover underline at the bottom edge.
- The **Themen** section contains three real topic cards:
  - Die Klimakrise ist die grösste Krise der Menschheit.
  - Mietpreise
  - Sexuelle Selbstbestimmung ist keine Privatsache.
- These cards are square, one per row, with full borders on all sides, alternating green and magenta.
- They are expandable/collapsible using native `<details>` and `<summary>`, closed by default, with a +/− indicator.
- The four lorem ipsum Themen cards were removed. Other lorem ipsum content on the page remains placeholder content.
- The AI note is inside the single page footer.

#### `ideas/limesurvey/`

LimeSurvey test clients (JgLuPledgeApi plugin): `limeSurveyClientTest.html` (API/JSON), `api-demo.html` (XLS demo), plus `vendor/` and `data/`.

#### `ideas/kandidatinnen-karten/`

Candidate card view.

- `index.html`, `style.css`, `kandidaten.js`.
- Cards are generated from `data/kandidaten.json`.
- `tools/build_kandidaten.py` builds the JSON from the Excel file and overrides.
- All candidates currently use `images/maline-zimmermann.webp` as a placeholder portrait.
- Layout is centered, maximum four cards per row.
- The map tab is hidden; map loading code remains in `kandidaten.js`.

#### Other ideas

- `ideas/fab-maline/` — original standalone FAB demo.
- `ideas/kanton-karte/` — hidden from the gallery.
- `ideas/karten-erstellung/` — existing idea.

### Git state

- Check `git status` and `git log` for the current branch and commits.
- Local uncommitted change: `.gitignore` adds `infrastructure.md` to the ignore list.
- Untracked local file: `ideas/lu-header-footer/images/IMG_3173-min.png` (original PNG source; the converted WebP is committed). Do not commit it unless explicitly requested.

### Explicit user preferences to preserve

- No visible “Wahlen” heading; a visually hidden `<h1>` is used for accessibility.
- No back button for the embedded candidate cards.
- Topic descriptions are always white.
- Image cards on the Wahlen page have no rounded corners.
- Maline Themen cards have no rounded corners and one card per row.
