# Case study importer

The case study on the site is generated from the case study Google Doc. This folder holds the script that does it, the diagram boards it draws from, and notes for keeping the doc, the diagrams and the site in step.

Three sources feed the case study:

- **The Google Doc** has the text and decides where each diagram goes, using `[DIAGRAM: …]` tags.
- **The "Groundline Diagrams" Claude artifact** holds the diagrams. Each one is a board with a light and a dark version. `boards/` keeps a copy of each board the site uses.
- **This repo** turns the two into the page. It also has a few visuals of its own, such as the step strip in `js/pipeline.js`.

## Files

| File | What it is |
|---|---|
| `import_case_study.py` | The importer. It reads a `.docx` export of the doc and rewrites the case study in `index.html` and the diagram styles in `css/diagrams.css`. |
| `add_board.py` | Adds or updates boards in `boards/` from their light and dark files. |
| `boards/` | One `<name>-light.dc.html` file per board, plus `dark-wrappers.json` with each board's dark colours. |
| `diagram-tags.md` | Every board's tag, grouped by doc section, ready to copy into the doc. |
| `diagram-chat-prompt.md` | A prompt for a Claude chat that edits the diagrams, so it keeps board names stable and reports its changes. |
| `out/` | The report from your last run. Not tracked. |

The importer needs only Python 3, with no packages to install.

## Import a new draft

1. In the Google Doc, open the tab to import and choose **File → Download → Microsoft Word (.docx)**.
2. From the repo root, run:

   ```sh
   python3 -I tools/case-study-import/import_case_study.py "path/to/Case Study.docx"
   ```

3. Read `out/last-import.md`. It lists each figure and its section, what changed since your last run, boards no tag uses, and warnings. Fix what it flags, in the doc or in `boards/`, and run it again.
4. Look at the page. Run `python3 -m http.server` and open it at 1440px and 390px wide, in light and dark mode.
5. Commit `index.html` and `css/diagrams.css`, along with any changes in `boards/`.

Don't edit the case study block in `index.html` or the generated block at the end of `css/diagrams.css` by hand. The next import overwrites both. Change the doc, a board or the importer instead.

## Placing diagrams

A paragraph in the doc that holds only a tag places a diagram there:

```text
[DIAGRAM: Our-omission-steps]                     the board, with its own caption
[DIAGRAM: Our-omission-steps | Caption text]      the doc's caption instead
[DIAGRAM: Decisions-tier-table | wide]            wider than the text column
[DIAGRAM: TODO what it should show]               a dashed placeholder
```

- The name is the board's file name without `-light.dc.html`. Capitals don't matter.
- A name with no board in `boards/` becomes a placeholder, and the report says so. Either the name is misspelled or the board still needs adding.
- The site numbers figures in order, so the doc shouldn't.
- Images in the doc are always ignored.

`diagram-tags.md` lists every tag.

## Add or update a board

The boards live in the "Groundline Diagrams" artifact, under `project/`. Each board is a pair of files: `<name>-light.dc.html` and `<name>-dark.dc.html`.

1. Get both files for each new or changed board. Claude Code can download them from the artifact if you give it the board names.
2. Run:

   ```sh
   python3 -I tools/case-study-import/add_board.py path/to/files-or-folder
   ```

   It copies the light file into `boards/` and saves the dark colours in `boards/dark-wrappers.json`.
3. Run the importer.

Don't rename a board in `boards/`. The doc's tags use the name, so renaming one breaks every tag that names it. If a board must be renamed, change the artifact, the doc's tags and `boards/` together.

## Settings in the importer

Near the top of `import_case_study.py`:

- **`DROP_TABLES`**: doc tables the site leaves out because boards show the same numbers. Remove a line to bring a table back.
- **`HOOKS`**: visuals in this repo that depend on headings in the doc, and the heading ids they need. The report warns when one of those headings is gone. Update the list when the visual changes.
- **`CAPTIONS`**: fallback captions for boards that have none.
- **`IMAGES`, `REPLACE`, `AFTER` and `WIDE`**: the old way of placing diagrams, by mapping the doc's images to boards. They apply only to a doc with no tags. The current doc has tags, so these are only kept for older drafts.

## How the importer handles the draft

- Headings become numbered sections (`1. Introduction`, `1.1 …`), and every heading gets an id. The sidebar outline is built from the h2 and h3 headings.
- A heading with more than 20 words is treated as body text, since it was most likely styled as a heading by mistake. An empty heading is skipped.
- Draft leftovers such as word counts and `[TODO …]` notes stay on the page, marked with `class="draft-note"` so they are easy to find and remove later.
- The doc's Todo list, a "Todo" Heading 1 and everything under it up to the next heading, is left out.
- Footnotes become numbered notes at the end of the case study.
- Board animations play once, when the figure scrolls into view, through `js/diagrams.js`. Board colours are mapped to the site's tokens, so dark mode follows the site's toggle.

## Working with the diagram chat

If a Claude chat edits the diagrams, start it with `diagram-chat-prompt.md` and attach `diagram-tags.md`. The prompt asks it to keep board names stable and to finish each round with a change list. The list names the boards to add or update with `add_board.py`, and any changed numbers or labels the doc text has to match.
