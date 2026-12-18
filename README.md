# Groundline website

The Groundline site: a landing page, the case study, team and acknowledgements on one scrolling page.
It's plain HTML, CSS and JavaScript with no build step, served by GitHub Pages from this repo.

## Preview locally

Open `index.html` in a browser, or run a tiny server from the repo root:

```
python3 -m http.server 8000
```

Then visit http://localhost:8000.

## Files

| File | What it holds | Edit it when |
|---|---|---|
| `index.html` | All page content, in clearly marked blocks | Writing content, adding a section |
| `css/tokens.css` | Groundline colours (light and dark), font, sizes | The design system changes |
| `css/site.css` | Header, sidebar outline, case study, team, acknowledgements, footer | Changing shared layout |
| `css/landing.css` | Landing page only, every rule scoped under `#welcome` | Replacing the landing page |
| `js/site.js` | All behaviour (see below) | Rarely |
| `assets/` | Logo files and favicon; put images here | Adding images |
| `.nojekyll` | Tells GitHub Pages to serve files as they are | Never |

## What's built in

- **Nav underline.** A violet underline sits under the header tab for the section on screen, and slides as you scroll.
- **Sidebar outline (desktop).** It slides in for the case study and is built from the case study's `<h2>` and `<h3>` headings. A section's subtopics open when the reader reaches it.
- **Dropping line.** The logo's underline drops down the outline and grows toward the next heading as you read.
- **Logo handoff.** The header logo burrows into its line as the sidebar slides in, then pops up in the sidebar.
- **Mobile.** An "Outline" button opens the outline as a drawer. The header logo's line loops down into a reading-progress line, then erases itself after the case study.
- **Back to top.** Clicking any Groundline logo scrolls to the top of the page.
- **Light and dark.** The page follows the visitor's system setting. The sun/moon button in the header switches theme, and the choice is remembered in the browser (`localStorage` key `gl-theme`). Switching back to the system's theme clears the saved choice.

## Settings

These are attributes on `<body>` in `index.html`:

| Attribute | Values | Default |
|---|---|---|
| `data-line` | `drop` (line drops down the outline) · `static` (line stays under the logo) | `drop` |
| `data-dot` | `gradient` · `accent` (colour of the outline's active dot) | `gradient` |
| `data-handoff` | `burrow` · `slide` · `scroll` · `off` (header-to-sidebar logo animation) | `burrow` |
| `data-align` | `center` · `left` (case study column) | `center` |

To force a theme for everyone, add `data-theme="dark"` or `data-theme="light"` to `<html>` (a visitor's saved toggle choice still wins).

## Common edits

### Write the case study

The case study is written in a Google Doc and imported. Download it as .docx, then run
`python3 -I ignore/import/import_case_study.py "<path>.docx"`. It rewrites everything between `<!-- BEGIN CASE STUDY` and `<!-- END CASE STUDY -->` inside `<article id="cs-content">`, so hand edits there are lost on the next import. (The script lives in the gitignored `ignore/` folder for now.)

The rules below are what the import produces, and what to follow when editing by hand.

- `<h2>` starts a section and `<h3>` a subsection. Number them in the text ("2.3 Scoring coverage"). The outline copies them as written.
- Give each heading a short `id` so links stay stable. A missing one is made from the heading text.
- **Figures:** use `<figure class="fig"><img src="assets/diagram.svg" alt="…"><figcaption>…</figcaption></figure>`.
- **Diagrams that follow light and dark:** an SVG loaded with `<img>` can't read the page's colours, so diagrams are inline SVG in `<figure class="fig dg" data-dg>`. Their styles are in `css/diagrams.css` (everything scoped under `.dg`, colours from `css/tokens.css`), and `js/diagrams.js` plays each animation once when it scrolls into view and adds a Replay button. Copy an existing one, such as the System overview figures, and give its marker and title ids a new prefix (`dg4-`).
- **Chart colours:** use `--accent` for Groundline and `--chart-other` for everything else. `--chart-1` to `--chart-4` are for when each series needs its own colour, and `--chart-ramp-1` to `--chart-ramp-6` are for amounts, low to high.
- **Tables:** wrap them in `<div class="tbl">`.
- **Code:** use `<pre><code>`.

### Add a section

1. Copy the "NEW SECTION TEMPLATE" near the bottom of `index.html`. Give it a new `id` and the same value in `data-section`.
2. If it should have a tab, add `<a href="#your-id" data-nav="your-id">Tab name</a>` to the header `<nav>`, before the GitHub link.

The underline, the mobile drawer and the active-tab logic pick it up automatically.

### Replace the landing page

Replace everything between `<!-- BEGIN LANDING PAGE -->` and `<!-- END LANDING PAGE -->`. Then replace the contents of `css/landing.css`. **CLAUDE.md** has the exact rules, so you can hand the job to Claude: "Port the landing page in `<path>` into this site following CLAUDE.md."

### Team photos

Inside a `.photo` box, replace the initial with `<img src="assets/team/name.jpg" alt="">`.

## Committing

The `commit-msg` hook in `.githooks/` adds a `Co-authored-by` line for every other team member. Turn it on once per clone:

```
git config core.hooksPath .githooks
```

The hook recognizes you by `git config user.email`, so check that it matches your email in [.githooks/commit-msg](.githooks/commit-msg).

## Deploying

Push to `main`. GitHub Pages serves the repo root at https://groundline-dev.github.io (Settings → Pages → Deploy from a branch → `main` / root).
