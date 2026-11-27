# Anti-compression

The failure this skill exists to prevent: the student asks for a visual guide and gets a
pretty page that quietly teaches a third of the material. This file is the contract and the
mechanisms that enforce it.

## Contents
- Why it happens
- The contract
- The mechanisms, strongest first
- Sizing a job and splitting it
- Long-output protocol (one response is not enough)
- Revising without shrinking
- Banned patterns

## Why it happens

1. **Markup competes with prose for the output budget.** In hand-written explainer pages,
   measured output is roughly half SVG, a third CSS and tags, and only about a fifth text.
   The model protects the code (it is checkable) and squeezes the explanation.
2. **"UI copy" habits.** Visual design skills cap words per screen, per card, per slide.
   Applied to a study guide, those caps delete teaching.
3. **One giant generation.** A whole course in one response hits the output limit, and the
   model compresses the later chapters to fit, or stops with "the rest is similar".
4. **Regeneration drift.** Rewriting a whole page to fix one part shortens everything.

## The contract

- **Retention default: complete.** Every content page of the source is taught and cited, or
  listed in `skip` with a reason. Every definition, condition, exception, number, figure and
  worked example that a student could be examined on survives.
- **Compression only on request.** "Quick", "cram", "summary", "one page", "cheat sheet",
  "TL;DR" switch to `quick` depth. Nothing else does: not page length, not design taste.
- **Presentation may reorganise, fold or illustrate content. It may not delete it.** A deep
  dive hides text until opened; it does not mean the text can be shorter or missing.
- **Scope before depth.** If something has to give (the user wants it today and the source
  is 400 pages), cover fewer chapters fully and say which remain, rather than everything
  shallowly. Never silently.

## The mechanisms, strongest first

1. **Content and presentation are separate.** You write Markdown; `build_guide.py` writes the
   page from a fixed shell. Nothing you write is spent on CSS, and the renderer cannot
   summarise. The shell is never regenerated or restyled per guide.
2. **One file per chapter, one chapter per pass.** Each `content/NN-*.md` is written in its
   own response (or by its own subagent). No single output has to hold the course.
3. **A coverage gate against the source.** `extract_source.py` records every page, bold term,
   number and figure page. `check_guide.py` fails the build when content pages are not cited
   (default floor 90%) and lists missing terms, numbers and figure pages. Coverage is checked
   by a script, never by asking yourself whether you covered everything.
4. **Depth floors per section.** The checker fails sections far below the floor for the
   chosen depth, which catches the "heading plus two sentences" section.
5. **Plan first.** `plan.md` assigns every page to a chapter before any writing, so
   omissions show up as empty rows, not as surprises.
6. **Targeted repair.** Fix the one section or chapter file that is wrong; never regenerate
   the whole guide to fix a part.

## Sizing a job and splitting it

Count before you write (`source/manifest.json` has words and pages per file).

| Source size | Plan |
|---|---|
| under ~15 pages or ~6k words | one or two chapter files; you can write them yourself in sequence |
| 15-80 pages | one chapter file per lecture or source chapter; write in order, one per response |
| 80-300 pages | as above, and delegate chapters to subagents in parallel if you can (subagent-brief.md); review each |
| over 300 pages, or a whole course | agree the first unit with the user, build it fully, then continue unit by unit; one project per unit if the page would pass ~1.5 MB |

A chapter file is usually 1,500 to 6,000 words of teaching. If a chapter grows past about
8,000 words, split it into two files at a natural boundary instead of tightening it.

Use the manifest's `chunks` (from the PDF outline) as the first draft of chapter
boundaries. Slides: one chapter per lecture deck. Textbook: one per chapter, or per major
section for dense chapters.

## Long-output protocol

When a response is getting long, before quality drops:

1. Finish the current section completely. Never cut a section in half; never shorten the
   remaining sections to fit them in.
2. Save the file (Track A) or end the message at a clean section boundary (Track B).
3. End with exactly: `[PAUSED — X of Y sections complete. Next: <section name>]`
   (Track B: "Send 'continue' to resume.").
4. On continue: resume at the named section, at the same depth, with no recap. Remove the
   marker before building; the checker fails on a leftover `[PAUSED`.

Do not warn in advance about length limits and do not ask whether to continue mid-chapter;
the system handles limits, and warning invites trimming.

## Revising without shrinking

- To deepen or fix: edit the specific `.md` file, rebuild, re-check.
- To add material from new sources: extract them as new `S*` ids, add rows to `plan.md`,
  and backfill the content where it belongs in the existing chapters, not as an appendix
  of patches. Refactoring may deduplicate; it may not let knowledge silently shrink.
- After any revision, compare section word counts in `dist/*.report.json` with the previous
  build. A section that lost more than a few percent needs a reason.

## Banned patterns

These are hard failures in the content (the checker flags most of them):

- "for brevity", "in the interest of space", "the rest follows the same pattern",
  "similarly for the remaining", "and so on" in place of content, "left as an exercise",
  "beyond the scope of this guide" for material that is in the source
- "TODO", "TBD", "[insert ...]", lorem ipsum, "..." standing in for omitted content
- showing the first and last cases and skipping the middle ones
- replacing a worked example with "apply the same steps"
- a formula with no explanation of its symbols, or "it can be shown that"
- chat language in the guide: "Let me know if you want more", "I can expand on this"
- production language in the guide: "this HTML page", "generated by AI"
