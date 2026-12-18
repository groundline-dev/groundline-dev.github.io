# Instructions for Claude: Groundline website

This repo is a static GitHub Pages site with no build step. Read README.md for the file layout.
The page's behaviour (sidebar outline, dropping line, nav underline, logo handoff, mobile drawer and progress line) lives in `js/site.js`. It depends on the ids, classes and data attributes listed below. Keep them intact.
Don't add `Co-authored-by` lines yourself; the `.githooks/commit-msg` hook adds the team's.

## Porting a landing page into this site

When asked to copy or port a landing page in:

1. **Replace only the landing block.** In `index.html`, replace the content between `<!-- BEGIN LANDING PAGE -->` and `<!-- END LANDING PAGE -->`. The block must stay one `<section id="welcome" data-section="welcome">…</section>`. Put the landing page's content inside it. Don't add attributes `site.js` relies on elsewhere.
2. **Drop the landing page's own chrome.** Leave out its header, nav bar, logo bar, footer, `<html>`, `<head>` and `<body>`. The site's header, footer and logo are kept as they are.
3. **Styles go in `css/landing.css`, scoped.** Replace that file's contents with the landing page's CSS, and prefix every selector with `#welcome`. For example, `.hero h1` becomes `#welcome .hero h1`, and `body` or `html` rules become `#welcome` rules. Don't add global resets. Don't edit `css/site.css` or `css/tokens.css` for the landing page.
4. **Use the design tokens.** Replace hard-coded colours with the variables in `css/tokens.css` (`--bg`, `--raised`, `--ink`, `--muted`, `--line`, `--line-s`, `--accent`, `--on-accent`, the status colours). Dark mode then works automatically. Use `var(--font)` for type.
5. **Leave room for the fixed header.** The header is `var(--hh)` tall (69px) and fixed. The landing section's top padding must be at least `var(--hh)`.
6. **Scripts.** Put the landing page's JavaScript in a new `js/landing.js`, loaded with `defer` after `js/site.js`. Wrap it in a function so it adds no globals. Query only inside `#welcome`, and never re-bind the header, sidebar or scroll behaviour.
7. **Assets.** Copy images and other files into `assets/landing/` and update their paths.
8. **Links.** The "read the case study" call to action should link to `#case-study`. Logos linking home should use `href="#top" data-totop`.
9. **Check it.** Serve the repo (`python3 -m http.server`) and open it at desktop width (1440px) and phone width (390px). Confirm that:
   - the Welcome tab is underlined at the top;
   - scrolling into the case study moves the underline to "Case study", slides in the sidebar and burrows the logo;
   - the outline's dots follow the headings and the line drops as you read;
   - on a phone, "Outline" opens the drawer and the logo's line loops into the progress line;
   - the browser console shows no errors.

## Must stay unchanged

- **Header:** `.hdr`, `#brand` (with `data-lockup` and `data-totop`), `.nav` and its `a[data-nav]` tabs, `.gh` (the GitHub link), `#navind`, `#obtn`, `#themebtn` (the light/dark toggle) and the theme script in `<head>`.
- **Progress line:** `#prog`, `#loop`, `#loopp`, `#loopg`.
- **Sidebar:** `#sb`, `#sbin`, `#sbx`, `#sblogo`, `#track`, `#fill`, `#toc`, `.sb-nav`, `#scrim`.
- **Logo:** `<template id="gl-lockup">`. Its `.lkb` group, `.ulr` line and `__` id placeholders are used by the animations.
- **Main and case study:** `<main id="top">`, `#case-study` with `data-section="case-study"`, `#cs-content` (its `h2`/`h3` build the outline). Inside `#cs-content`, the content between `<!-- BEGIN CASE STUDY` and `<!-- END CASE STUDY -->` is generated from the Google Doc draft by `tools/case-study-import/import_case_study.py` (see the README there); change the doc, a board or the importer, not the output. The same goes for the generated block at the end of `css/diagrams.css`.
- **Settings:** the `<body>` attributes `data-line`, `data-dot`, `data-handoff`, `data-align`.

## Adding a section

Copy the NEW SECTION TEMPLATE comment in `index.html`, then give it a unique `id` and a matching `data-section`. For a header tab, add `<a href="#id" data-nav="id">Name</a>` before the `.gh` link. No JavaScript changes are needed.

## Style rules (Groundline design system)

- **Type:** Space Grotesk only. Headings are bold or semibold with tight letter-spacing. Body text is 16/24 and small text is 14/20.
- **Gradient:** the violet-to-cyan gradient belongs to the logo and its line. Don't add other gradients or use brand-violet or brand-cyan for text. Use `--accent` for links and buttons.
- **Status colours:** covered, partial and missing always appear with their icon and a word (`<span class="badge" data-ic="missing">Missing</span>`), never colour alone.
- **Spacing and corners:** spacing in 4px steps. Use radius 6px for controls and 12px for cards.
- **Voice:** plain and precise, no hype.
