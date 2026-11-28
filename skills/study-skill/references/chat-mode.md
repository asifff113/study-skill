# Chat mode (Track B: no file or code tools)

Use when you cannot write files or run Python (plain web chat). The rules of SKILL.md still
apply; only the mechanics change. The idea stays the same: write the teaching first, in
Markdown, at full depth; turn it into a page last, without rewriting the teaching.

## Contents
- Pass 1: the canonical guide in Markdown
- Pass 2: the HTML page (three routes)
- The lite shell
- Chat-mode checklist

## Pass 1: the canonical guide in Markdown

1. **Intake** as in SKILL.md (one round of questions at most).
2. **Read the whole source** the user attached. Note pages. If the chat cannot see images in
   the PDF, say that figures may be missing and ask for screenshots of key figure pages.
3. **Post the plan first**: chapters, the pages each covers, the key ideas per chapter, and
   anything you will skip with the reason. Lock the number of sections: `Plan: N sections`.
4. **Write chapter by chapter in the format of `content-format.md`**: `#` chapters, `##`
   concept sections, `:::` directives, `[[S1 p.12]]` chips. It reads fine as Markdown in chat,
   and it can be built into the full page later with no rewriting.
5. **Long-output protocol.** Write at full depth until a clean section boundary, then end
   the message with `[PAUSED — X of N sections complete. Send "continue" to resume from: <next section>]`.
   On "continue", resume exactly there, same depth, no recap. Never shorten later sections to
   fit; never write "the rest is similar".
6. **Close the plan**: when all N sections are written, say "All N sections complete" and
   list any skipped pages.

## Pass 2: the HTML page

Offer these in order; the user picks.

**Route 1: build it locally (best).** If the user can run Python on any computer:
save the Markdown as `guide.md`, get this skill's `scripts/` and `templates/` folders, and run
`python scripts/build_guide.py guide.md`. One command, no installs, full interactive page.

**Route 2: a canvas or artifact.** If the chat has an artifact, canvas or document editor:
create the page from the lite shell below once, then add one chapter at a time as HTML inside
`<main>`, each by an edit that appends, never by regenerating the whole page. Convert each
directive to its class: `:::definition` → `<aside class="callout c-definition">`, `:::deep` →
`<details class="deep">`, `:::check` → `<details>` answers, `[[S1 p.12]]` → `<span class="src">`.
Keep every sentence of the Markdown; this pass changes markup, never wording.

**Route 3: Markdown only.** If neither works, the Markdown guide is the deliverable. Suggest
pasting it into any Markdown viewer, or printing it.

## The lite shell

Small on purpose, so it costs few tokens. Same rules as the full shell: semantic colours,
system fonts, light/dark, print expands everything.

```html
<!doctype html><html lang="en" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>TITLE</title>
<style>
:root{--bg:#fcfcfa;--sf:#f3f2ee;--ink:#1c1d20;--mu:#5d6168;--ru:#dcdad3;--ac:#2a5aa8;--int:#a16207;--for:#5a4fa3;--ex:#2f7a4b;--pit:#b23b2a;--exm:#b0541a}
[data-theme=dark]{--bg:#121417;--sf:#1a1d21;--ink:#e8eaed;--mu:#a2a9b2;--ru:#2e3339;--ac:#8cb4f5;--int:#e3b341;--for:#b6a8f0;--ex:#7fc79a;--pit:#f08a78;--exm:#f0a46a}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.68 "Iowan Old Style","Palatino Linotype",Georgia,serif}
main{max-width:70ch;margin:0 auto;padding:32px 18px 80px}nav{font:14px/1.5 system-ui,sans-serif;border-bottom:1px solid var(--ru);padding:10px 18px;position:sticky;top:0;background:var(--bg)}
h1,h2,h3{line-height:1.2}h2{margin-top:2.4em}a{color:var(--ac)}code,pre{font-family:ui-monospace,Consolas,monospace;background:var(--sf);border-radius:4px}pre{padding:12px;overflow:auto}
.callout{--c:var(--mu);border:1px solid color-mix(in srgb,var(--c) 35%,var(--ru));background:color-mix(in srgb,var(--c) 6%,var(--bg));border-radius:6px;padding:10px 16px;margin:20px 0}
.callout>b:first-child{display:block;font:600 13px system-ui,sans-serif;color:var(--c)}.c-intuition{--c:var(--int)}.c-definition{--c:var(--ac)}.c-formula{--c:var(--for)}.c-example{--c:var(--ex)}.c-pitfall{--c:var(--pit)}.c-exam{--c:var(--exm)}
details{border:1px solid var(--ru);border-radius:6px;padding:8px 14px;margin:16px 0}summary{cursor:pointer;font:600 14px system-ui,sans-serif}
table{border-collapse:collapse;width:100%}th,td{border-bottom:1px solid var(--ru);padding:6px 10px;text-align:left}.src{font:600 11px system-ui,sans-serif;color:var(--mu);border:1px solid var(--ru);border-radius:4px;padding:0 5px}
svg{max-width:100%;height:auto}@media print{nav{display:none}details>*{display:block!important}}
</style></head><body>
<nav><b>TITLE</b> · <a href="#toc">Contents</a> · <button onclick="var r=document.documentElement;r.dataset.theme=r.dataset.theme=='dark'?'light':'dark'">Light/dark</button> · <button onclick="print()">Print</button></nav>
<main><h1>TITLE</h1><ol id="toc"><!-- one <li><a href="#id">Chapter</a></li> per chapter --></ol>
<!-- CHAPTERS GO HERE, appended one at a time -->
</main><script>addEventListener('beforeprint',function(){document.querySelectorAll('details').forEach(function(d){d.open=true})})</script></body></html>
```

Callout markup: `<aside class="callout c-definition"><b>Definition</b><p>...</p></aside>`.
Bilingual guides: add `.tr{background:#fffbeb;border-left:4px solid #f59e0b;border-radius:0 8px 8px 0;padding:8px 14px;margin:-6px 0 16px}`
to the style and put each translation in `<div class="tr" lang="bn">...</div>` under the
paragraph it translates. For the sketch look, give sections `border:2px solid var(--ink);
border-radius:14px;box-shadow:4px 4px 0 var(--ink);padding:20px` and the body a dotted
background (`background-image:radial-gradient(#cbd5e1 1px,transparent 1px);background-size:22px 22px`).
Self-check: `<p><b>Q.</b> ...</p><details><summary>Show answer</summary><p>...</p></details>`.

## Chat-mode checklist (instead of check_guide.py)

Before saying the guide is done, confirm each line explicitly in your final message:

- [ ] All N planned sections written; no `[PAUSED` left; no "for brevity", "and so on", "TODO".
- [ ] Every content page of the source is cited at least once, or listed as skipped with a reason.
- [ ] Every section has: why it matters, the definition read aloud, mechanism, a worked
      example with steps, a common mistake, and at least one self-check.
- [ ] Every equation has its symbols explained and is read aloud in words.
- [ ] Every number, bold term and figure the source relies on appears in the guide.
- [ ] Added material marked as beyond the source; unreadable passages flagged.
- [ ] HTML (Route 2) matches the Markdown word for word.
