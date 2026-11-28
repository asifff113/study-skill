---
name: study-skill
description: Turn PDFs, lecture slides, notes, textbook chapters, papers or a bare topic into a full-depth, visual, interactive HTML study guide that teaches instead of summarizing - page-cited explanations, worked examples, formula breakdowns, diagrams, self-checks, flashcards, light/dark themes and print. Use whenever a student wants to study, revise, prepare for an exam, understand a document, or make notes, a study guide, a course, a cheat sheet or practice questions from material, even if they never say HTML. Writes Markdown, builds it with a bundled script, and checks coverage so nothing in the source is silently dropped.
license: MIT
compatibility: Full pipeline needs Python 3.8+ (stdlib) and file access (Claude Code, Codex, Cursor, Gemini CLI, Copilot, claude.ai with code execution). PyMuPDF improves PDF reading. Chat-only hosts use references/chat-mode.md.
---

# Study Skill

Build study guides a student can actually learn from: every idea in the source taught at
textbook depth, laid out like a well-edited book, with the visuals and practice that make it
stick. The output is one self-contained `.html` file (offline, light/dark, printable).

**The central design decision: you write teaching, a script writes the page.** When a model
hand-writes HTML, roughly four of every five output tokens go to markup, SVG coordinates and
CSS, and the explanation is what gets squeezed. So in this skill you never write a page. You
write canonical Markdown with a few study directives (`:::intuition`, `:::formula`,
`:::check` ...). `scripts/build_guide.py` turns it into the finished page using a fixed,
audited design system, and `scripts/check_guide.py` refuses to call the guide done until the
source is covered and no section has been compressed away.

## Non-negotiables

1. **Teach, don't summarize.** Default retention is everything in the source a student could
   be examined on: every definition, step, condition, exception, number, figure and worked
   example. Shorter output only when the user explicitly asks for it ("quick", "cram",
   "summary", "cheat sheet", "TL;DR"). A study guide is not a recap.
2. **Never trade prose for markup.** Write Markdown + directives only. Do not write HTML,
   CSS or JS for the page; do not restyle the shell. Raw HTML is allowed only inside
   `:::figure` (hand-made SVG).
3. **Split, never shrink.** Long material becomes more chapter files and more turns, never
   shorter explanations. Near an output limit, stop at a section boundary and continue
   (`references/anti-compression.md`). Never write "for brevity", "the rest is similar",
   "and so on" in place of content.
4. **Everything traceable, nothing invented.** Cite source pages inline as `[[S1 p.12]]`.
   Put anything you add beyond the source (background, your own example, an analogy) where it
   is clearly marked, in `:::extra` or labelled in the text. If the source is unreadable or
   contradicts itself, say so; never fill gaps with plausible fiction.
5. **Visuals show relationships; prose carries the explanation.** A figure must make a
   relationship, process, comparison or quantity easier to see. Every fact a figure encodes
   is also stated in the text, so print, screen readers and a skim all keep it.
6. **Done means checked.** Track A: `check_guide.py` passes and you have looked at the
   rendered page. Track B: the checklist in `references/chat-mode.md` is satisfied.

## When rules conflict

Apply this order, highest first:

**source fidelity and the user's explicit request → factual correctness and provenance →
explanation depth → accessibility and legibility → visual communication → interaction →
decoration.**

So: a "keep it short" design rule never deletes content (fold it into a deep dive instead);
a diagram never replaces the paragraph that explains it; a theme never lowers contrast; a
demo never stands in for the derivation. Rules borrowed from visual skills that cap words
per screen, per card or per slide apply only inside figures and captions, never to the body.

## Pick the track

| Host | Track |
|---|---|
| Can read/write files and run Python (Claude Code, Codex CLI, Cursor, Gemini CLI, Copilot agent, Windsurf, claude.ai or ChatGPT with code execution) | **A: full pipeline** below |
| Chat only, no code execution (plain web chat) | **B:** read `references/chat-mode.md` |

## Track A workflow

Scripts live in this skill's `scripts/` folder (call it `SKILL_DIR/scripts`). They need only
Python 3.8+; `pip install pymupdf` makes PDF extraction much better.

**0. Intake (one round of questions at most).** Infer from the request and files first. Ask
only what you cannot infer, in one message, with a recommended default for each:
- what to cover (which files or chapters) and the goal (exam? understanding? a project?);
- the reader's level and what they already know;
- depth: `deep` (default for "study guide from my PDFs"), `standard`, or `quick`;
- language: the guide's language (default: the source's), and whether they want a second
  language alongside it (for example English + বাংলা). If they mention two languages, set
  `"second_language"` and write a `:::tr` translation after every explanation.

Never ask about colours, layout or file format. Pick the palette yourself: `sketch` (the
hand-drawn notebook look: every section a bordered card, pastel highlights; best when the
student asks for something visual or beautiful, or for exam prep from slides), `paper`
(general, humanities), `slate` (math, science, engineering, code), `ink` (law, history,
literature). For slide-based courses with clear modules, also set `"chapter_tabs": true`.

**1. Set up and extract.**
```bash
python SKILL_DIR/scripts/new_guide.py PROJECT --title "..." --subject "..." --level "..." \
       --depth deep --palette slate --sources path/to/*.pdf
```
This writes `study.json`, `plan.md`, `content/00-start-here.md`, and `source/` with one small
text file per page, PNG renders of figure or scanned pages, and `source/manifest.json`.
Then **read every page file and look at every render** in `source/S*/img/`. Diagrams,
tables and scanned slides carry facts the text layer misses; this is the step people skip.
Details, OCR and odd inputs: `references/ingestion.md`.

**2. Plan before writing.** Fill `plan.md`: one row per chapter file, every content page
assigned to exactly one row, the key ideas each chapter must teach, figures to redraw,
formulas to break down, and dependency order (what must be understood first). Pages you
deliberately leave out (title page, admin, references) go in `study.json` `"skip"` with a
reason, e.g. `"S1 p.1-2: title and course logistics"`. Find the one mental model that ties
the material together and put it in `00-start-here.md`.

**3. Write the content, one chapter file per pass.** `content/01-<slug>.md`, `02-...`.
Use `#` for the chapter, `##` for each concept section. Teach each concept with the shape
below and the directives in the next table. Read `references/content-format.md` before the
first file and `references/pedagogy.md` before writing explanations. Write the first chapter
yourself; it sets the standard. For a long course, hand remaining chapters to subagents with
`references/subagent-brief.md`, then review every file they return against its pages.

**4. Add figures as a separate pass,** following `references/diagrams.md`, so drawing never
competes with explaining in the same output.

**5. Build and check, until it passes.**
```bash
python SKILL_DIR/scripts/build_guide.py PROJECT
python SKILL_DIR/scripts/check_guide.py PROJECT
```
Every FAIL has a `fix:` line. Fix the Markdown, rebuild, re-check. Typical fails: a page
never cited, a section under the depth floor, a placeholder or truncation phrase, an
unclosed directive. Fix by adding content, never by deleting a check or padding with filler.

**6. Look at it.** Open the built page in a browser if you have one (built-in browser,
Playwright, Chrome tools): desktop and ~390 px mobile, light and dark, one figure up close,
one stepper and one quiz exercised. Fix what you see in one batch, re-check once, stop.
Details: `references/quality.md`. If you cannot render, say that visual QA was not done.

**7. Deliver.** Give the file path (`PROJECT/dist/<title>.html`), what it covers, the
coverage line from the checker, anything skipped and why, and any source problems you
flagged. Offer the next step: deepen a chapter, add practice, or build the next unit.
To revise later, edit the chapter's `.md` file and rebuild. Never edit the HTML.

## The shape of a concept section

Use this order by default; drop a step only when it truly does not apply.

1. **Why it matters**: the problem or question this idea answers (`:::intuition`).
2. **The idea in plain words**, then the **formal statement** (`:::definition`), then the
   statement **read aloud** in words. Define every symbol and term at first use.
3. **How it works**: the mechanism, derivation or argument, with each step justified
   (a `:::steps` walkthrough or a `:::deep` derivation for long proofs).
4. **A worked example** with real numbers or a real case, every intermediate state shown
   (`:::example`), taken from the source when it has one.
5. **The common mistake** and the correct reasoning side by side (`:::contrast` or
   `:::pitfall`); boundaries and exceptions.
6. **Connections**: how it relates to neighbouring ideas; what it is not.
7. **Check yourself**: 2 to 5 questions that make the reader produce the idea, not recognise it
   (`:::check`, `:::quiz`). End each chapter with a `:::cards` set and, for exams, `:::exam`.

## Directives at a glance (full syntax: references/content-format.md)

| Directive | Use for |
|---|---|
| `:::intuition` `:::analogy` | why it matters, mental model, everyday hook (say where an analogy breaks) |
| `:::definition` `:::theorem` `:::rule` | the formal statement; shown in Skim mode |
| `:::formula` | an equation plus a line per symbol (`- $m$: mass (kg)`) and `Read aloud:` |
| `:::steps Title` | a numbered derivation or procedure, revealed step by step; `Why:` lines |
| `:::example Title` | a worked example with intermediate states |
| `:::pitfall` `:::contrast A \| B` | the classic error; mistake vs. correct side by side (`+++` splits columns) |
| `:::compare A \| B` | neutral side-by-side comparison |
| `:::deep Title` `:::proof` | full derivations and extra depth, folded but always in the page |
| `:::check` / `:::quiz` | `Q:`/`A:` self-checks with Got it/Shaky/Missed; MCQ with `- [x]` and `Why:` |
| `:::cards` `:::glossary` | `term :: meaning` flashcards (Anki export) or a glossary |
| `:::exam` `:::takeaway` `:::cheatsheet` | exam angle, key takeaway, dense revision block |
| `:::figure Claim sentence.` | inline SVG or an image; the caption states the claim |
| `:::extra` | material beyond the source (marked "Beyond the source") |
| `:::tr` | the explanation above, in the second language (Both / English / বাংলা switch) |
| `:::panels` `:::chain` `:::tabs` | 2-5 peer cards side by side; a lifecycle as chips; a diagram in 2-4 switchable variants |
| `:::tagline` | the question a chapter answers, in a handwritten line under its title |
| `[[S1 p.12]]` | source chip; required on every factual section |
| `[term]{.blue}` | highlighter (yellow, blue, green, pink, purple, orange), one meaning per colour |
| `# Title {tag="Slides 1-13"}` | a pill above a chapter showing the source range |

Plus normal Markdown: headings, lists, tables, `$inline$` and `$$display$$` math (KaTeX),
fenced code, and ` ```mermaid ` blocks for quick structural diagrams.

## Depth modes

| Mode | When | Floor per `##` section | What changes |
|---|---|---|---|
| `deep` (default for sources) | exam prep, textbooks, "teach me this" | ~280 teaching words | full derivations in deep dives, every example, 3-5 checks per section |
| `standard` | an explainer of a topic | ~160 | main path in full, fewer variations |
| `quick` | only when asked: cram sheet, one-pager | ~70 | summary layer; still never invents, still cites |

Depth floors measure teaching words (prose, callouts, answers), not code or SVG. They are a
floor, not a target: the right length is "everything the source teaches, explained".

## Reference files (read only what the current step needs)

| File | Read when |
|---|---|
| `references/content-format.md` | before writing the first content file |
| `references/pedagogy.md` | before writing explanations, examples and questions |
| `references/anti-compression.md` | planning a long source, nearing an output limit, or splitting work |
| `references/ingestion.md` | extracting PDFs, slides, scans, past papers, many files |
| `references/diagrams.md` | adding any figure, chart or diagram |
| `references/design-system.md` | the user asks about the look, or you need a custom visual |
| `references/quality.md` | step 6, and before delivering |
| `references/chat-mode.md` | no file or code tools (Track B) |
| `references/subagent-brief.md` | delegating chapters to helper agents |

## Scope

Use for learning material from any subject and language. Not for: grading a student's
work (offer feedback instead), writing an essay for submission, or a one-line factual answer.
When the user brings copyrighted textbooks, the guide is their personal study material:
explain in your own words, quote only short definitions whose exact wording matters, and do
not offer to publish it.
