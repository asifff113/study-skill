# Subagent brief: writing one chapter

Use when a course is too long to write in one sequence (anti-compression.md, Sizing). Write
`00-start-here.md` and the most important chapter yourself first: they set the standard and
the notation. Then give each helper one chapter (or two or three short ones), all started in
the same turn, with the brief below filled in. Keep writing while they work.

Each helper writes only its own file. You review every file before building:

1. Read the helper's "unsure" list first and check those points against the pages.
2. Spot-check the key formulas, numbers and definitions against the cited pages; recompute
   one worked example.
3. Grep for notation clashes across chapters (the same symbol meaning two things).
4. Rebuild and run `check_guide.py`; send a failing file back with the exact fix lines.

---

## Brief (copy, fill the brackets)

You are writing one chapter of a study guide, as a Markdown file that a build script turns
into an interactive HTML page. Do not write any HTML or CSS.

**Your file:** `[PROJECT]/content/[NN-slug].md`. Write only this file.

**Your source pages:** `[S1 p.40-62]`. The page texts are `[PROJECT]/source/S1/p040.md ...
p062.md`. These pages carry figures or are scanned; open the renders and teach what they show:
`[PROJECT]/source/S1/img/[p044.png, p051.png]`. Read every page in your range before writing.

**Reader:** `[level, background, goal, exam format]`. **Language:** `[en]`.
**Depth:** `[deep]`: every idea on these pages taught in full; at least `[280]` teaching
words per `##` section; never summarise, never "for brevity", never skip the middle cases.

**Must teach (from plan.md):** `[list of key ideas, figures to redraw, formulas]`.
**Notation and conventions already fixed:** `[symbols, units, terms from earlier chapters]`.
**Do not cover (other chapters own it):** `[...]`; link to it in words instead.

**Format:** follow `[SKILL_DIR]/references/content-format.md` exactly. Read
`[SKILL_DIR]/references/pedagogy.md` before writing. One `#` heading for the chapter
(`# [Chapter title]`), one `##` per concept. Per concept: why it matters (`:::intuition`),
plain statement then `:::definition` then "in words", mechanism (`:::steps` for
derivations), a worked example with every intermediate state (`:::example`), the common
mistake (`:::contrast` or `:::pitfall`), and `:::check` questions with full answers. Every
equation in a `:::formula` with each symbol and a `Read aloud:` line. End the chapter with
`:::cards` and, for exam courses, `:::exam`. Cite every factual paragraph with `[[S1 p.N]]`.
Mark anything not in the pages with `:::extra`. Never invent numbers, quotes or pages.

**Figures:** where the pages rely on a diagram, redraw it as inline SVG in a `:::figure`
following `[SKILL_DIR]/references/diagrams.md` (claim-sentence caption, CSS classes for
colour, title and desc, prefixed ids like `c[NN]f1`).

**Return:** the file path, the list of pages you cited, and a short list of anything you were
unsure about (unreadable text, possible source errors, formulas you could not verify).
