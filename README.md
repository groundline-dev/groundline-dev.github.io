# Groundline website

This repo holds the Groundline website. The landing page, the case study, the team and the acknowledgements are all on one scrolling page.
It's plain HTML, CSS and JavaScript with no build step, and GitHub Pages serves it straight from this repo.

## Preview locally

Open `index.html` in a browser, or run a small server from the repo root:

```
python3 -m http.server 8000
```

Then visit http://localhost:8000.

## Files

| File | What it holds | Edit it when |
|---|---|---|
| `index.html` | All page content, in blocks marked with comments | Writing content, adding a section |
| `css/tokens.css` | Groundline colours (light and dark), font, sizes | The design system changes |
| `css/site.css` | Header, sidebar outline, case study, team, acknowledgements, footer | Changing shared layout |
| `css/landing.css` | Landing page only, every rule scoped under `#welcome` | Replacing the landing page |
| `js/site.js` | All behaviour (see below) | Rarely |
| `css/pipeline.css`, `js/pipeline.js` | Prototype: the step strip and fact card beside the evaluator steps in 5.3 | Changing or removing the prototype |
| `tools/case-study-import/` | The importer that builds the case study from the Google Doc, and the diagram boards it uses | Importing a new draft, adding a diagram |
| `assets/` | Logo files and favicon; put images here | Adding images |
| `.nojekyll` | Tells GitHub Pages to serve files as they are | Never |

## How the page behaves

- A violet underline sits under the header tab for the section on screen and slides along as you scroll.
- On desktop, a sidebar outline slides in for the case study. It's built from the case study's `<h2>` and `<h3>` headings, and a section's subtopics open when the reader reaches it.
- The logo's underline drops down the outline, growing toward the next heading as you read.
- As the sidebar slides in, the header logo burrows into its line and pops up again in the sidebar.
- On a phone, an "Outline" button opens the outline as a drawer. The header logo's line loops down into a reading-progress line and erases itself after the case study.
- Clicking any Groundline logo scrolls back to the top.
- The page follows the visitor's light or dark system setting. The sun/moon button in the header switches theme, and the browser remembers the choice (`localStorage` key `gl-theme`). Switching back to the system's theme clears it.

## Settings

These are attributes on `<body>` in `index.html`:

| Attribute | Values | Default |
|---|---|---|
| `data-line` | `drop` (line drops down the outline) · `static` (line stays under the logo) | `drop` |
| `data-dot` | `gradient` · `accent` (colour of the outline's active dot) | `gradient` |
| `data-handoff` | `burrow` · `slide` · `scroll` · `off` (header-to-sidebar logo animation) | `burrow` |
| `data-align` | `center` · `left` (case study column) | `center` |

To force a theme for everyone, add `data-theme="dark"` or `data-theme="light"` to `<html>`. A visitor's saved toggle choice still overrides it.

## Common edits

### Write the case study

The case study is written in a Google Doc and imported into the page. The import rewrites everything between `<!-- BEGIN CASE STUDY` and `<!-- END CASE STUDY -->` inside `<article id="cs-content">`, plus the generated block at the end of `css/diagrams.css`, so hand edits in either place are lost at the next import. To change the case study, change the Google Doc. How to import a draft, place diagrams and add boards is in [`tools/case-study-import/README.md`](tools/case-study-import/README.md).

The import follows these rules. Follow them too if you edit the case study by hand:

- `<h2>` starts a section and `<h3>` a subsection. Number them in the text ("2.3 Scoring coverage"). The outline copies them as written.
- Give each heading a short `id` so links stay stable. Headings without one get an id made from their text.
- Figures look like `<figure class="fig"><img src="assets/diagram.svg" alt="…"><figcaption>…</figcaption></figure>`.
- An SVG loaded with `<img>` can't read the page's colours, so diagrams that should follow light and dark are inline SVG in `<figure class="fig dg" data-dg>`. Their styles are in `css/diagrams.css`, scoped under `.dg` and coloured from `css/tokens.css`. `js/diagrams.js` plays each animation once when it scrolls into view and adds a Replay button. To make a new one, copy an existing diagram, such as the System overview figures, and give its marker and title ids a new prefix (`dg4-`).
- In charts, use `--accent` for Groundline and `--chart-other` for everything else. Use `--chart-1` to `--chart-4` when each series needs its own colour, and `--chart-ramp-1` to `--chart-ramp-6` for amounts, low to high.
- Wrap tables in `<div class="tbl">`.
- Put code in `<pre><code>`.

### Add a section

1. Copy the "NEW SECTION TEMPLATE" near the bottom of `index.html`. Give it a new `id` and the same value in `data-section`.
2. If it should have a tab, add `<a href="#your-id" data-nav="your-id">Tab name</a>` to the header `<nav>`, before the GitHub link.

The underline, the mobile drawer and the active tab pick up the new section without any script changes.

### Replace the landing page

Replace everything between `<!-- BEGIN LANDING PAGE -->` and `<!-- END LANDING PAGE -->`, then replace the contents of `css/landing.css`. The exact rules are in CLAUDE.md, so you can hand the job to Claude: "Port the landing page in `<path>` into this site following CLAUDE.md."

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
