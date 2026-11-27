# study-skill

An agent skill that turns PDFs, lecture slides, notes, textbook chapters or a topic into a
**full-depth, visual, interactive HTML study guide**: page-cited explanations, worked
examples, formula breakdowns, diagrams, steppers, self-checks with a review list,
flashcards with Anki export, Skim/Read/Full reading modes, light/dark themes and print.

**The idea:** when an AI hand-writes an HTML page, most of its output goes to markup and the
explanation gets squeezed. Here the AI writes only the teaching (Markdown + a few study
directives); a bundled script builds the page from a fixed design system, and a checker
refuses to call it done until every source page is covered and no section is compressed.

## Install

- **Claude Code:** copy `skills/study-skill` to `~/.claude/skills/study-skill` (or `.claude/skills/` in a project).
- **Other agents (Codex, Cursor, Gemini CLI, Copilot):** `npx skills add asifff113/study-skill`, or copy the folder into the agent's skills directory. `AGENTS.md` points agents at the skill.
- **claude.ai:** zip `skills/study-skill` and upload it under Settings → Capabilities → Skills.
- **Plain chat (no tools):** paste `skills/study-skill/references/chat-mode.md` together with `SKILL.md`.

Requires Python 3.8+ (standard library). `pip install pymupdf` improves PDF reading.

## Use

Ask: *"Make me a study guide from these lecture PDFs"*. Or run the pipeline yourself:

```bash
python skills/study-skill/scripts/new_guide.py my-guide --title "Unit 3" --sources lecture*.pdf
# write my-guide/content/01-*.md (the agent does this)
python skills/study-skill/scripts/build_guide.py my-guide
python skills/study-skill/scripts/check_guide.py my-guide
```

See `examples/standard-error/` for a complete project (source PDF → extracted pages →
content → built guide in `dist/`).

## Layout

```
skills/study-skill/
  SKILL.md              lean orchestrator: contract, precedence, workflow
  references/           content format, pedagogy, anti-compression, ingestion,
                        diagrams, design system, quality, chat mode, subagent brief
  templates/shell.html  the fixed design system (CSS + JS), never rewritten per guide
  scripts/              new_guide, extract_source, build_guide, check_guide (stdlib)
examples/standard-error/
```

## Credits

Built by merging ideas from a survey of ~230 open-source skills; see `CREDITS.md`. No text
was copied from them. License: MIT.
