Paste the text below into a Claude chat that edits the "Groundline Diagrams" artifact, and attach `diagram-tags.md` from this folder. The chat ends each round of edits with a change list. Add or update the boards it names with `add_board.py`, then run the importer.

---

Some context before I ask for diagram edits. The case study website now pulls its diagrams straight from this artifact, and the Google Doc decides where each one goes. Please follow these rules so the three stay in sync.

**How the website finds a diagram**

- Each board's name is its file name without `-light.dc.html`, for example `Our-omission-steps`. In the Google Doc, a paragraph like `[DIAGRAM: Our-omission-steps]` places that board on the site. The attached file lists every board, its tag and the doc section it belongs to.
- The site uses the board's caption, unless the doc's tag gives one. Keep the caption as the last element in the board, either a `<div class="cap">` after the drawing or a `<figcaption>`, so the site can find it.
- Each board is a light and dark pair. The site builds its dark mode from the dark file, so change both files together.

**Rules for edits**

1. Don't rename or delete a board unless I ask. A renamed board breaks its tag in the doc. If a rename is needed, tell me the old and new names.
2. Name a new board `Section-short-description`, with the section prefix from its page: Intro, Problem, Existing, Our, Integrations, Decisions or Research.
3. Keep using the design system: Space Grotesk, the existing colour tokens, the violet-to-cyan gradient only for the logo and its line. Covered, partial and missing always show their icon and a word, never colour alone.
4. If you change a number, label or step name in a diagram, say so. The doc text has to match it.

**After each round of edits**, end your reply with a short change list I can pass on:

- Changed: board names, and what changed in each
- New: board names, and the section each one is meant for
- Renamed or removed: old name and new name
- Numbers or labels changed: old and new values
- Still unverified: any numbers you're unsure of

Please confirm you've understood. Don't edit anything yet.
