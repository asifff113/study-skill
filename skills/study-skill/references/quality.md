# Quality: check, look, deliver

## Contents
- The checker
- Looking at the page (visual QA)
- Content QA you do yourself
- Bounded repair
- Delivery note

## The checker

```bash
python SKILL_DIR/scripts/check_guide.py PROJECT            # rebuilds, then checks
python SKILL_DIR/scripts/check_guide.py PROJECT --strict   # warnings fail too
```

| Area | Fails on | Warns on |
|---|---|---|
| completeness | truncation phrases, TODO/placeholders, `[PAUSED`, emoji, unclosed directives | `...` that may hide omitted content |
| depth | `##` sections under half the depth floor | sections under the floor; no worked example; fewer checks than chapters; display equations outside `:::formula` |
| coverage | cited share of content pages below `min_coverage` (default 90%) | uncited pages, uncited figure pages, missing bold terms, missing numbers, sections without chips |
| integrity | leftover placeholders, duplicate ids, dead anchors, unexpected external resources, words lost between Markdown and page | mismatched raw HTML tags, page over 1.5 MB |

Read the warnings, not just the result. A PASS with "34 of 60 bold terms appear" means 26
terms the course emphasised are missing: go and teach them.

Never make the checker pass by gaming it: no citing pages you did not teach, no filler to
reach a word floor, no moving real content into `skip`. `skip` is for title pages, admin,
references, and material the user said to leave out.

## Looking at the page

A page can pass every script and still be broken to the eye. If you have any browser
(a built-in browser tool, Playwright, Chrome automation), open `dist/<title>.html` and check,
in one batch:

1. Desktop width (~1366 px) and phone width (~390 px): no horizontal scrolling of the page,
   sidebar collapses to the menu button, tables scroll inside their frames.
2. Light and dark: every figure readable, no dark boxes on a light page, labels visible.
3. One figure at full size: nothing clipped or overlapping, arrows behind boxes.
4. One stepper (Next/Back/Show all), one quiz (pick a wrong answer: verdict and why show),
   one self-check (reveal, rate Shaky: the Review badge counts it).
5. Skim and Full modes; print preview if available (everything expanded).
6. Math rendered (needs network the first time for KaTeX; offline shows TeX source).
7. The browser console has no errors.

With Playwright in Python, a minimal pass:

```python
from playwright.sync_api import sync_playwright
import pathlib
url = pathlib.Path("PROJECT/dist/guide.html").resolve().as_uri()
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, name in [(1366, 900, "desktop"), (390, 844, "mobile")]:
        pg = b.new_page(viewport={"width": w, "height": h})
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto(url); pg.wait_for_timeout(1500)
        over = pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1")
        pg.screenshot(path=f"PROJECT/dist/{name}.png", full_page=False)
        print(name, "overflow" if over else "ok", errs)
    b.close()
```

Then look at the screenshots yourself. If no browser is available, say so in the delivery
note: "visual check not performed".

## Content QA you do yourself

The scripts cannot judge truth or teaching. Before delivering, re-read and check:

- **Facts**: pick the 10-15 hardest claims (numbers, formulas, definitions, rules, causal
  statements) and verify each against its cited page. Recompute every worked example.
- **Fidelity**: no meaning changed in paraphrase (units, signs, direction of effect,
  exceptions, who did what). Most errors happen when a precise sentence is simplified.
- **Coverage by meaning**: every row of `plan.md` taught; every figure the source relies on
  redrawn or embedded and explained.
- **Teaching**: each section answers "why does this matter", has an example, names a real
  misconception, and ends with a question that makes the reader produce the idea.
- **Closure**: every symbol and term defined before or where it is used; notation consistent
  across chapters.
- **Honesty**: added material marked; uncertain or unreadable source passages flagged.

For long guides, a second reviewer helps: give a subagent one chapter file plus its source
pages and ask for "errors and omissions only, with page numbers; do not rewrite".

## Bounded repair

Batch fixes: collect everything from the checker, the visual pass and your read-through,
fix it all, rebuild, re-check once. If something still fails, fix that and stop. Do not loop
on cosmetics. Repairs edit the specific content file; never regenerate the whole guide.

## Delivery note

Tell the user, briefly:
- the file path, and that it works offline (math needs one online open for KaTeX, or shows TeX);
- what it covers, chapter by chapter, and the checker's coverage line;
- what was skipped and why; where the source was unclear or wrong;
- how to use it: answer self-checks before revealing, rate yourself, use the Review list,
  Skim for revision, print to PDF;
- what you could not verify (for example: no browser available, figures in scanned pages);
- the obvious next step (next unit, more practice, a cheat sheet from this guide).
