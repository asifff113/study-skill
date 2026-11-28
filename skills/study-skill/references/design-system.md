# Design system

The shell (`templates/shell.html`) already implements this. Read this file to understand why
it looks the way it does, to choose a palette, or when you must design something the shell
does not provide (a custom figure or widget). Do not restyle the shell per guide: one calm,
consistent design means the student learns the interface once and every token you would have
spent on CSS goes to teaching.

## Contents
- The register: a book you read, not a landing page
- Palettes
- Typography and layout
- Components: use each only for what it is
- Reading modes, print, and state
- What the shell refuses to do (and why)
- If you must build something custom

## The register

Study guides are *read* surfaces: the reader comes to understand something and stays for an
hour. Ambition shows as precision and restraint, like a well-edited textbook or a serious
magazine, not as a marketing page. That rules out hero sections, scroll-jacking, entrance
choreography, card grids as page structure and decorative effects. Boldness, if any, goes in
one place: a figure that makes an idea click.

## Palettes

Choose by subject; every palette has a light and a dark set that the reader toggles.

| Palette | For | Body type | Accent |
|---|---|---|---|
| `paper` (default) | general, biology, economics, mixed courses | book serif | ink blue |
| `slate` | math, physics, engineering, CS, statistics | clean sans | petrol teal |
| `ink` | law, history, literature, philosophy | book serif | burgundy |
| `sketch` | exam prep, visual learners, slide-based courses, "make it beautiful" | clean sans + one handwritten tagline per chapter | highlighter pastels |

**`sketch`, the notebook register.** Dotted paper, every `##` section a white card with a
2 px ink border, slightly irregular corners and a hard offset shadow; numbered circle badges
in rotating pastels; callouts as soft tinted cards; highlighter spans; chips and tabs with
ink borders. Dark mode becomes a chalkboard. It is the look students most often describe as
"beautiful, with boxes", and it keeps the rules that matter: plain prose inside the cards, one
meaning per colour, no emoji, every fact in the static page. Choose it when the user asks for
something visual or beautiful, for exam prep from slides, or when unsure what a student
wants. Combine it with `chapter_tabs` for slide-module courses.

Colour is semantic: each callout type has one colour everywhere (intuition amber, definition
accent, formula violet, example green, mistake red, exam orange). Status colours carry status
only. No gradients, no glow, no colour without a label.

## Typography and layout

- Body 16-17 px, line height about 1.6-1.7, measure about 65-70 characters; tables and
  figures may run wider (up to ~980 px), prose never does.
- System font stacks only: no network fonts, so the file works offline and looks the same
  in a year. Serif body for long reading in `paper` and `ink`, sans for `slate`.
- A real hierarchy by size and weight, not by colour: chapter (h2), section (h3), sub-heading
  (h4). One heading layer before the text; no eyebrow + heading + restating subtitle stacks.
- Numbers in tables right-aligned with tabular figures.
- Left-aligned text, generous but not empty spacing on a 4/8 px scale.
- Sticky contents sidebar with the current section highlighted; collapses to a drawer on
  phones. Reading-progress hairline at the top.

## Components: use each only for what it is

Structure must tell the truth about the content.

- **Plain prose is the default.** Not every paragraph needs a box. A section that is mostly
  well-written paragraphs with one or two callouts is the norm.
- **Callouts** mark a role (definition, example, mistake), at most a few per section, never
  nested.
- **Numbered steps** only for real sequences. **Side-by-side** only for real pairs.
  **Cards** only for flashcards.
- **Tables** for anything with rows and columns of attributes; not prose chopped into cells.
- **Deep dives** for long derivations and extras that would break the main line.

## Reading modes, print, and state

- **Skim / Read / Full** in the top bar. Skim shows the skeleton (headings, definitions,
  formulas, takeaways, mistakes, exam notes, figures) for revision; Full opens every deep
  dive. The text in Read and Full is identical; Skim only hides.
- **Print / Save as PDF** expands every deep dive, answer and step and hides the controls.
- **State** (theme, mode, self-check ratings) lives in the reader's browser via
  `localStorage`, wrapped so the page works without it. Nothing leaves the device.
- **Review list** gathers self-checks marked Shaky or Missed; **Anki export** downloads
  every flashcard and self-check as a `.tsv`.
- **Language switch** (only in bilingual guides): Both / first language / second language.
- **Chapter tabs** (`chapter_tabs`): one chapter on screen; contents links and deep links
  open the right tab; print shows every chapter.
- **Quiz score** per `:::quiz` block, counted on the first answer to each question.

## What the shell refuses to do

These are the tells of generated pages, and each one also hurts learning:

- emoji as icons (the shell has one consistent SVG icon set);
- purple-blue gradients, gradient text, glassmorphism, neon on near-black, glowing cards;
- the default "bento" grid of identical soft-shadow cards as the answer to every section;
- one border radius and one drop shadow on everything; thick coloured side-stripes on boxes;
- cream background + serif + terracotta accent as a reflex; Inter-on-white as a reflex;
- giant hero with a big number, small label and gradient accent;
- tracked-out ALL-CAPS eyebrow labels over every heading; "→" on every link;
- content hidden until scroll animations fire (pages can render blank);
- anything only on hover; anything that needs a click to see the main conclusion;
- network requests at runtime other than the optional math and Mermaid renderers.

## If you must build something custom

Inside a `:::figure`: use the shell's variables (`var(--ink)`, `--muted`, `--rule`,
`--surface`, `--accent`, `--bg`) and classes, so it follows the theme; keep text at least
12 px; use native `<button>`s with visible focus; test at 390 px width and in dark mode;
no external libraries.
