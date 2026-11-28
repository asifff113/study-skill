# Diagrams, charts and figures

## Contents
- Should this be a figure at all?
- Choose the form by the reader's question
- Claim first: the method
- Choosing the medium
- SVG grammar (layout, connectors, type, colour)
- Theme-safe SVG: the template
- Charts of numbers
- Hand-drawn style
- Interactive figures
- Accessibility
- Pre-flight checklist

## Should this be a figure at all?

Ask: would the reader learn more from this than from a well-written paragraph or a table?
If not, do not draw. A list of things is a list; attributes side by side are a table; one
box is a sentence. Draw when there is a **relationship, process, structure, change,
comparison or quantity** that is easier to see than to read. A figure always sits next to
the prose that explains the same thing; it never carries a fact alone.

Redraw important figures from the source as clean SVG (cite the page), rather than only
describing them. If a source figure is a photo, micrograph or complex plot you cannot
redraw faithfully, embed the page render or crop as an image with a full caption instead.

## Choose the form by the reader's question

| The reader asks... | Draw |
|---|---|
| how does it work? | the mechanism as a spatial picture (parts, flow, what moves where), not generic boxes |
| what happens, in what order? | a sequence or flow; a stepper if each step needs explaining |
| what are the parts / what contains what? | a structure or containment diagram |
| what are the possible states? | a state diagram plus a transition table |
| how do these compare? | aligned side-by-side panels or a table; small multiples for many cases |
| how big, how many, what trend? | a chart (below), with direct labels |
| when did it happen? | a timeline on a true time scale (spacing proportional to time) |
| what depends on what? | a dependency graph or concept map, prerequisites on top |
| where is the boundary? | a framed region with the crossing marked |
| what changes when I change X? | an interactive figure with one control (below) |

The shape should mirror the meaning: one-to-many fans out, many-to-one converges, cycles
loop back, a transformation reads before → process → after, a hierarchy is a tree.
Different concepts in one guide get different shapes; avoid a uniform grid of identical
boxes.

## Claim first: the method

1. **Write the claim**: one declarative sentence the figure must prove. It becomes the
   caption (`:::figure The claim.`). If you cannot write it, you have decoration, not a figure.
2. **Name its structure** (sequence, comparison, cycle, hierarchy, flow, magnitude...) and
   pick the form from the table above.
3. **Find the point**: the one or two elements that prove the claim get the accent colour.
   Everything else stays ink and muted greys.
4. **Show real content**: real labels, real numbers, real equations or code fragments from
   the source, not "Input" and "Process". A good figure teaches; a weak one labels boxes.
5. **Delete**: remove any node, arrow or label the reader would not miss. Two nodes that
   always travel together are one node. Above about 9 nodes or 12 connections, make two
   figures (an overview and a detail) instead of one crowded one.

## Choosing the medium

| Medium | Use when |
|---|---|
| hand-written inline SVG in `:::figure` (default for key figures) | concept pictures, mechanisms, comparisons, anything where position carries meaning |
| Mermaid (` ```mermaid `) | quick structural graphs (flows, sequences, class/state/ER diagrams) where automatic layout is acceptable |
| image (`![alt](...)`) | photos, micrographs, scanned figures you cannot redraw honestly |
| table | attribute comparisons, lookups, anything with rows and columns |
| `:::steps` | a process where each stage needs a paragraph |

Keep figures as SVG text inside the content files; do not reference remote images.

## SVG grammar

**Canvas.** `viewBox="0 0 680 H"` (640 to 720 wide); no fixed `width`/`height` attributes;
pad the viewBox 24-32 px beyond the outermost element so nothing clips. Text at least 12 px
in viewBox units; labels 13-14 px; captions live in the figcaption, not inside the SVG.

**Grid.** Put coordinates, sizes and gaps on a 4 px grid. Leave at least 40 px between
stacked boxes and 30 px between boxes side by side; 20 px padding inside regions.

**Paint order.** SVG draws in document order: connectors first, then boxes, then labels.
Give boxes an opaque fill (`class="fill-bg"` or `fill-surface`) so lines never show through.
Put an opaque background rectangle under any label that sits on a line.

**Connectors.** Orthogonal elbows or straight lines; avoid diagonals unless the meaning is
spatial. Every arrow has a direction that means something and, where it is not obvious, a
short verb label ("binds", "inhibits", "sends ACK"). Do not overlap strokes; separate
parallel routes by at least 12 px; give each connector on one box edge its own attach point.
Solid = actual flow; dashed = optional, indirect or "returns".

**Type.** Labels in the UI font (inherited), sentence case, at most about 5 words per box
label; mono only for code, units, identifiers. No vertical text.

**Colour.** One accent for the 1-2 focal elements; ink and muted for everything else;
semantic colours only when they carry the same meaning everywhere in the guide (for example
correct = green, error = red, and say so in text too). Never colour alone: pair with labels,
line style or position. No gradients, glows, shadows or neon on dark.

**Legend.** Only if needed, as a strip below the drawing, outside the diagram area.

## Theme-safe SVG: the template

The shell defines CSS classes and variables that switch with light/dark. Use them; never
hard-code hex colours or a dark background.

```html
<svg viewBox="0 0 680 220" role="img" aria-labelledby="g1t g1d">
  <title id="g1t">Glycolysis in two phases</title>
  <desc id="g1d">Glucose is split in an investment phase that uses 2 ATP, then a payoff phase that makes 4 ATP and 2 NADH, leaving a net gain of 2 ATP.</desc>
  <defs>
    <marker id="g1a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0L10 5L0 10z" fill="var(--muted)"/>
    </marker>
  </defs>
  <!-- 1. connectors first -->
  <path d="M176 100H252" class="stroke-muted" stroke-width="1.5" fill="none" marker-end="url(#g1a)"/>
  <path d="M428 100H504" class="stroke-accent" stroke-width="2" fill="none" marker-end="url(#g1a)"/>
  <!-- 2. boxes with opaque fills -->
  <rect x="32" y="72" width="144" height="56" rx="6" class="fill-surface stroke" stroke-width="1"/>
  <rect x="256" y="72" width="172" height="56" rx="6" class="fill-bg stroke" stroke-width="1"/>
  <rect x="508" y="72" width="140" height="56" rx="6" class="fill-bg stroke-accent" stroke-width="1.5"/>
  <!-- 3. labels last -->
  <text x="104" y="105" text-anchor="middle" class="t">Glucose (6C)</text>
  <text x="342" y="98" text-anchor="middle" class="t">Investment phase</text>
  <text x="342" y="116" text-anchor="middle" class="t-muted">uses 2 ATP</text>
  <text x="578" y="98" text-anchor="middle" class="t-accent">Payoff phase</text>
  <text x="578" y="116" text-anchor="middle" class="t-muted">+4 ATP, +2 NADH</text>
  <text x="340" y="176" text-anchor="middle" class="t-muted">net: 2 ATP per glucose</text>
</svg>
```

More classes for the highlighter look (they follow dark mode too): `fill-hl-yellow`,
`fill-hl-blue`, `fill-hl-green`, `fill-hl-pink`, `fill-hl-purple`, `fill-hl-orange` for node
fills; `t-hand` for one handwritten annotation ("Skips N-2!", "Method call"); `flow` on a
connector path to make its dashes move in the direction of the message (stops under reduced
motion); `pulse` on the one element a step is about. Colour-code by meaning and keep the same
colour for the same thing across text highlights, figures and tables in a chapter: if
`[Event-based]{.green}` in the prose, the event-bus node is `fill-hl-green` too.

Ids inside an SVG must be unique in the whole page: prefix them per figure (`g1t`, `g1a`).
Escape `<`, `>` and `&` in labels (`&lt;`, `&gt;`, `&amp;`).

## Charts of numbers

- Title or caption states the takeaway ("Error falls as 1/√n"), not the topic ("Error vs n").
- Direct labels on lines and bars instead of a legend where possible; real axis labels with
  units; bars start at zero; honest scales (no truncated axes that exaggerate).
- No pie charts for more than 3 parts, no 3D, no dual axes, no rainbow scales.
- Small multiples for comparing many cases; a sparkline inside a table for trends.
- Cite where the numbers come from; never plot invented data. If you compute values, say so.
- Always give the key numbers in the text or a table too.

## Hand-drawn style

Use a sketchy look only for informal intuition pictures, never for formal diagrams. Apply
the filter to shapes, never to text (displaced text becomes illegible):

```html
<defs><filter id="sk1"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="3"/>
<feDisplacementMap in="SourceGraphic" scale="1.5"/></filter></defs>
<g filter="url(#sk1)"> ...shapes... </g>
<!-- text outside the filtered group -->
```

## Interactive figures

Students learn a lot from three kinds of interaction, in this order of preference:

1. **View switcher** (`:::tabs`): the same diagram in 2-4 variants (pure vs mixed layering,
   remote access vs upload/download, event bus vs shared data space), each with its own
   explanation. No custom code needed.
2. **Step-through** (`:::steps`): a request travelling through the layers, an algorithm
   trace, a protocol exchange, one step per click.
3. **Scenario buttons** (custom, in a `:::figure`): "Simulate a pod crash", "Traffic spike",
   "Send GET / PUT / DELETE": a button changes the picture and a status line says what the
   system did and why. Worth it for the one or two mechanisms the chapter is about.

The page must teach completely with no interaction (print, PDF, no-JS). Add interaction
only when acting answers a question the reader has: "what if the rate doubles?" →
one slider and an immediately updated picture and value. Rules:

- One control per idea; a live, immediate response; a sensible default state that already
  shows the main point; a short sentence saying what to try.
- Compute real values from the formula, never fake animations; test the numbers.
- Prefer `:::steps` for sequences and `:::quiz` for prediction; both are built in.
- Custom widgets go inside `:::figure` as self-contained HTML + a small inline `<script>`
  that only touches elements inside that figure, with unique ids. Keep the static SVG
  meaningful before the script runs. Respect `prefers-reduced-motion`.

## Accessibility

- `role="img"` plus `<title>` (short name) and `<desc>` (one sentence on the content, not
  the geometry) on every meaningful SVG; `aria-hidden="true"` on decorative ones.
- Real `alt` text on images, describing what the image shows that matters.
- Contrast: label text uses `t`/`fill-ink`; never light grey on white.
- Nothing only on hover.

## Pre-flight checklist (per figure)

- [ ] The caption is one sentence stating the claim; the figure proves it at a glance.
- [ ] Would a paragraph or table do as well? If yes, removed.
- [ ] Real labels and values from the source, cited in the caption or text.
- [ ] Every fact in the figure is also in the prose.
- [ ] Accent on 1-2 focal elements only; no hard-coded colours; works in dark mode.
- [ ] Connectors behind boxes, opaque fills, no overlaps, no clipped text, padded viewBox.
- [ ] At most ~9 nodes and ~12 connections; otherwise split.
- [ ] `<title>` and `<desc>` present; ids prefixed and unique.
- [ ] Looked at it rendered, in both themes and at phone width.
