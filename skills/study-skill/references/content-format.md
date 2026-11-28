# Content format

The contract between you and `build_guide.py`. Write only this; the builder makes every byte
of HTML. Anything not listed here is treated as plain Markdown.

## Contents
- Project layout and study.json
- Headings, numbering, ids
- Inline syntax (citations, math, emphasis)
- Directives: callouts, formula, steps, contrast/compare, deep, check, quiz, cards, glossary, figure
- Diagrams in Markdown (Mermaid), code, tables
- A complete section, as a model

## Project layout

```
PROJECT/
  study.json            title, subject, level, depth, palette, language, skip, min_coverage
  plan.md               your coverage plan (not built)
  content/
    00-start-here.md    orientation + mental model (unnumbered chapter: "# Start here {-}")
    01-cells.md         one chapter per file, built in filename order
    02-membranes.md
  source/               written by extract_source.py (pages, renders, manifest.json)
  dist/                 written by build_guide.py (the .html, .report.json, .check.json)
```

`study.json` keys (all optional except title):

| Key | Meaning |
|---|---|
| `title`, `subtitle` | shown in the title block and the browser tab |
| `subject`, `level` | shown under the title; also calibrates nothing automatically, they are for you |
| `depth` | `deep` / `standard` / `quick`, sets the checker's word floor |
| `palette` | `paper` (default), `slate` (STEM), `ink` (law, humanities), `sketch` (hand-drawn notebook: every section a bordered card, pastel highlights) |
| `language` | `en`, `de`, `zh-CN`, ... sets `<html lang>`; write the guide in this language |
| `second_language` | e.g. `bn`: enables `:::tr` translation blocks and a Both / English / বাংলা switch in the top bar |
| `second_language_label`, `language_label` | override the switch labels |
| `chapter_tabs` | `true` shows one chapter at a time with a tab bar (all chapters still print) |
| `web_fonts` | `true` loads Inter, Caveat and Hind Siliguri from Google Fonts when online (default on for `sketch`; system fonts otherwise) |
| `skip` | list of `"S1 p.1-3: reason"` strings: pages deliberately not taught |
| `min_coverage` | share of content pages that must be cited (default 0.9) |
| `numbered` | `false` to drop chapter/section numbers |
| `howto`, `footer` | replace the default "how to use this guide" line and footer |

A single `guide.md` with front matter (`---\ntitle: ...\n---`) also works for small guides.

## Headings

- `# Chapter title` makes a numbered chapter (h2), `## Section` a numbered section (h3).
  `###` and `####` are sub-headings inside a section.
- One concept per `##` section. The checker measures depth per `##` section.
- `{#custom-id}` sets an anchor; `{-}` makes a chapter or section unnumbered:
  `# Start here {-}`, `## Notation {#notation -}`.
- `tag="..."` on a chapter adds a pill above its title, for the source range:
  `# Docker and Kubernetes {tag="Module 3 · Slides 19-26"}`.

## Inline syntax

| Write | Get |
|---|---|
| `[[S1 p.12]]`, `[[S1 p.12-14]]`, `[[S2 slide 7]]`, `[[S1 p.4, p.9]]` | a source chip; counted for coverage. `S1` is the id from `source/manifest.json`. With one source, `[[p.12]]` also works. |
| `$E = mc^2$`, `\(x\)` | inline math (KaTeX). Use `\$` for a literal dollar sign |
| `**bold**`, `*italic*`, `==highlight==`, `~~struck~~`, `` `code` `` | as expected. Bold at most one load-bearing phrase per paragraph |
| `[Layered]{.yellow}`, `[REST]{.green}` | highlighter in `yellow`, `blue`, `green`, `pink`, `purple`, `orange`. Give each colour one meaning per chapter (for example, one colour per architectural style) and keep it |
| `[text](https://...)`, `![alt text](figures/x.png)` | links, images (always real alt text) |
| `<sub>`, `<sup>`, `<kbd>`, `<abbr title="...">` | allowed inline HTML; other tags are escaped |

Put a chip after the claim it supports, at least once per paragraph that states source facts.

## Callouts

```
:::definition Optional title
Body in Markdown: paragraphs, lists, math, tables.
:::
```

| Type | Label | Skim | Use |
|---|---|---|---|
| `intuition`, `analogy` | Intuition / Analogy | no | the hook, the mental model; for an analogy, say where it breaks |
| `definition`, `theorem`, `rule` | Definition / Theorem / Rule | yes | the precise statement |
| `example` | Worked example | no | input → every intermediate state → result, with the why |
| `pitfall`, `misconception`, `warning` | Common mistake / Misconception / Watch out | yes | the error and how to avoid it |
| `exam` | Exam angle | yes | how it is examined and what a full-credit answer contains |
| `takeaway`, `summary`, `cheatsheet` | Key takeaway / Summary / Cheat sheet | yes | the line to remember; dense revision |
| `note`, `tip` | Note / Tip | no | asides that are not the main path |
| `extra` | Beyond the source | no | anything not in the material: background, outside examples |

"Skim: yes" means the block stays visible in Skim mode, the reader's skeleton view. Do not
nest callouts inside callouts; one primary component per idea.

## Formula

```
:::formula Ideal gas law
$$ pV = nRT $$
- $p$: pressure (Pa)
- $V$: volume (m³)
- $n$: amount of gas (mol)
- $R$: gas constant, 8.314 J/(mol·K)
- $T$: absolute temperature (K)
Read aloud: pressure times volume equals the amount of gas times R times temperature.
:::
```

Lines `- symbol: meaning` become an aligned symbol table; `Read aloud:` (or `In words:`)
becomes the plain-language reading. Any other lines are normal Markdown (when it applies,
what it assumes, where it comes from). Every equation a student must use gets one.

## Steps (derivations and procedures)

```
:::steps Solving for the acceleration
1. Write Newton's second law for the block: $\sum F = ma$ [[S1 p.8]].
   Why: it links the forces we know to the acceleration we want.
2. Resolve the forces along the incline: $mg\sin\theta - \mu mg\cos\theta = ma$.
   Why: only components along the motion change the speed.
3. Divide by $m$: $a = g(\sin\theta - \mu\cos\theta)$.
:::
```

Rendered as a stepper (one step at a time, or all); all steps show in print and without JS.
Every step that is not obvious gets a `Why:` line. Never skip algebra a student would need.

## Contrast and compare

```
:::contrast
"A bigger sample removes bias."
+++
A bigger sample shrinks random error; bias from how you sampled stays.
:::

:::compare Mitosis | Meiosis
Two identical diploid cells ...
+++
Four genetically different haploid cells ...
:::
```

`+++` on its own line splits the two columns. `contrast` defaults to the headers "Common
mistake | Correct reasoning" and colours them; `compare` is neutral.

## Deep dives

```
:::deep Where the formula comes from
Full derivation, edge cases, the proof, extra examples.
:::
```

Also `:::proof` and `:::derivation`. Add ` open` at the end of the title line to start
open. Deep dives fold the page, not the content: the full text is always in the file, opens
in Full mode, and prints expanded. Use them for length that would break the main line of
argument, never as a place to put less.

## Self-checks and quizzes

```
:::check
Q: Why does doubling the sample size not halve the standard error?
A: The standard error scales with $1/\sqrt{n}$, so doubling $n$ divides it by $\sqrt2 \approx 1.41$ [[S1 p.22]].
Q: Name the two conditions for ...
A: ...
:::

:::quiz
Q: A 2 kg block feels a net force of 10 N. Its acceleration is
- [ ] 20 m/s²
- [x] 5 m/s²
- [ ] 0.2 m/s²
Why: $a = F/m = 10/2$. 20 comes from multiplying instead of dividing; 0.2 from inverting the ratio.
:::
```

`:::check` gives an open question with a hidden answer and Got it / Shaky / Missed buttons
(saved in the reader's browser; Shaky and Missed collect in the Review list). `:::quiz` gives
a multiple-choice item: exactly one `[x]`, and a `Why:` that says why the right answer is
right and why the most tempting wrong one is wrong. Answers can span several lines.

## Flashcards and glossary

```
:::cards Chapter 3 flashcards
Osmosis :: net movement of water across a semi-permeable membrane toward higher solute concentration
Tonicity :: the effect a solution has on cell volume, set by impermeable solutes
:::

:::glossary
Allele :: a version of a gene
:::
```

Cards flip on click and export, with every `:::check`, to an Anki `.tsv` from the Review
drawer. One idea per card; recall-style fronts.

## Second language (bilingual guides)

Set `"second_language": "bn"` in study.json. Then put a `:::tr` block directly after the
paragraph(s) it translates (or `:::bn`, the language code works as the directive name):

```
The standard deviation of the sampling distribution is called the standard error [[S1 p.4]].

:::tr
**Standard error:** sampling distribution-এর standard deviation-কেই standard error বলে।
:::
```

The reader gets a Both / English / বাংলা switch. "Both" shows the translation under the
English; the second-language mode hides the paragraphs and lists directly above each `:::tr`
and shows the translation in their place. So translate everything between the previous
heading or `:::tr` and this one, not just a part of it. Inside a callout, put the `:::tr` as
its last block. Translations explain the same content, not a shorter version; keep technical
terms in the original language where students will meet them in exams (code-mixed is fine:
"sample mean-গুলোর distribution"). Translations do not count toward the depth floor.

## Panels, chains and view tabs

```
:::panels Three ways to coordinate
#### Direct
Both parties online and named (a phone call, RPC).
+++
#### Mailbox
Named, but not online at the same time (email).
+++
#### Event bus
Anonymous and live (publish-subscribe).
:::
```

`:::panels` lays 2-5 *parallel peers* side by side as tinted cards (`+++` separates them).
Use it only when the items really are peers of the same kind.

```
:::chain The Kubernetes lifecycle
Declare :: YAML spec
Schedule :: pick the best node
Run :: kubelet starts pods
Heal :: restart crashed pods
Scale :: add replicas
:::
```

`:::chain` is a row of numbered-looking chips for a short sequence you want remembered at a
glance (a lifecycle, a pipeline). It summarises; the steps still get explained in prose.

```
:::tabs Layered style: four variants
+++ Pure layered
:::figure Each layer calls only the layer directly below.
<svg>...</svg>
:::
A component at layer $L_j$ may only make a downcall to $L_{j-1}$ [[S1 p.4]].
+++ With upcalls
:::figure ...
:::
Upcalls to a higher layer happen only in exceptional cases [[S1 p.4]].
:::
```

`:::tabs` is a view switcher: several versions of one picture or case, one on screen at a
time, every view printed. Each view starts with `+++ Label`. Use it to compare variants of
one idea (pure vs mixed layering, before vs after, n = 4 vs n = 36), each with its own
explanation.

`:::tagline` puts one handwritten-style line under a chapter title: the question the
chapter answers, in a sentence ("How do we organise complex distributed software?").

## Figures

```
:::figure Raising the temperature moves the peak right and lowers it.
<svg viewBox="0 0 640 280" role="img" aria-labelledby="f3t">
  <title id="f3t">Maxwell–Boltzmann curves at two temperatures</title>
  ...
</svg>
:::
```

The caption (the title line) is one sentence stating the claim the figure proves; it gets
"Figure N." automatically. The body is raw SVG or HTML, or Markdown such as an image line
`![alt](figures/cell.png)`. Use the shell's CSS classes and variables so figures follow
light/dark: `class="stroke"`, `stroke-muted`, `stroke-accent`, `fill-bg`, `fill-surface`,
`fill-accent`, `fill-ink`, `t` (label text), `t-muted`, `t-accent`, or `currentColor` and
`var(--accent)`, `var(--ink)`, `var(--muted)`, `var(--rule)`, `var(--surface)`. Never
hard-code colours or a dark background. Rules: `references/diagrams.md`.

## Mermaid, code, tables

````
```mermaid
flowchart LR
  A[Glucose] -->|glycolysis| B[Pyruvate]
  B -->|link reaction| C[Acetyl-CoA]
```
````

Mermaid is loaded only if used, themed for light/dark. Use it for quick structural graphs
where automatic layout is fine; use a hand-drawn `:::figure` when position carries meaning.
Do not put `<` or `>` inside Mermaid labels.

Fenced code gets a Copy button. Tables are GitHub pipe tables; `---:` right-aligns a numeric
column. Wide tables scroll inside their frame on phones.

## A complete section, as a model

````
## Osmosis {#osmosis}

:::intuition Why a salad wilts
Salt a cucumber and it goes limp within minutes. Nothing was squeezed out by force: water
left the cells on its own. Osmosis is the rule that decides which way water moves [[S1 p.14]].
:::

Water crosses a membrane that lets water through but blocks the dissolved particles. It
moves toward the side where those particles are more concentrated, because there it is
relatively less concentrated itself [[S1 p.14]].

:::definition Osmosis
The net diffusion of water across a selectively permeable membrane from the side of lower
solute concentration to the side of higher solute concentration [[S1 p.14]].
:::

In words: water follows the solute. ...

:::example A red blood cell in three solutions
...every case worked through, with the numbers from [[S1 p.15]]...
:::

:::contrast
"Water moves toward the side with *more water*."
+++
Water moves toward the side with *more solute*, which is the side with relatively *less* water.
:::

:::check
Q: A cell sits in a solution whose solute concentration is higher than its own. What happens and why?
A: Water leaves the cell (net), so it shrinks: water moves toward the higher solute concentration [[S1 p.15]].
:::
````
