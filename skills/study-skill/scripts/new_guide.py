#!/usr/bin/env python3
"""Start a study-guide project.

  python new_guide.py PROJECT_DIR --title "Cell Biology, Unit 3" [--subject Biology]
         [--level undergraduate] [--depth deep] [--palette paper|slate|ink]
         [--sources lecture1.pdf lecture2.pdf ...]

Creates:
  PROJECT_DIR/study.json        metadata the builder reads
  PROJECT_DIR/content/          one Markdown file per chapter goes here
  PROJECT_DIR/plan.md           the coverage plan you fill in before writing
  PROJECT_DIR/source/           (with --sources) per-page text, renders, manifest.json
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

PLAN = """# Plan: {title}

Fill this in BEFORE writing content. It is the contract the guide is checked against.

## Reader
- Level: {level}
- Goal (what they must be able to do afterwards):
- Exam format, if any:
- Already knows:

## Source map
One row per chapter file. Every content page of every source appears in exactly one row,
or in study.json "skip" with a reason.

| File | Chapter title | Source pages | Key ideas (must all be taught) | Figures to redraw | Formulas |
|---|---|---|---|---|---|
| content/01-....md | | S1 p.1-12 | | | |

## Dependencies
Which ideas must come before which (order chapters and sections by this):

## Course conventions and notation
Symbols, units and definitions that differ from textbooks, with their page:
"""

OVERVIEW = """# Start here {{-}}

<!-- One short orientation section: what this guide covers, the single mental model that
     ties it together, and how the chapters build on each other. Replace this comment. -->

:::takeaway The whole course in one picture
State the one idea a reader should hold before chapter 1.
:::
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('path')
    ap.add_argument('--title', required=True)
    ap.add_argument('--subtitle', default='')
    ap.add_argument('--subject', default='')
    ap.add_argument('--level', default='undergraduate')
    ap.add_argument('--depth', default='deep', choices=['quick', 'standard', 'deep'])
    ap.add_argument('--palette', default='paper', choices=['paper', 'slate', 'ink', 'sketch'])
    ap.add_argument('--language', default='en')
    ap.add_argument('--second-language', default='', help='e.g. bn: write :::tr blocks; readers get a Both / English / বাংলা switch')
    ap.add_argument('--tabs', action='store_true', help='show one chapter at a time with a tab bar')
    ap.add_argument('--sources', nargs='*', default=[])
    a = ap.parse_args()

    os.makedirs(os.path.join(a.path, 'content'), exist_ok=True)
    mf = os.path.join(a.path, 'study.json')
    if os.path.exists(mf):
        sys.exit('%s already exists; edit it instead.' % mf)
    meta = {
        'title': a.title, 'subtitle': a.subtitle, 'subject': a.subject, 'level': a.level,
        'depth': a.depth, 'palette': a.palette, 'language': a.language,
        'sources': 'source/manifest.json', 'min_coverage': 0.9,
        'skip': [],
    }
    if a.second_language:
        meta['second_language'] = a.second_language
    if a.tabs:
        meta['chapter_tabs'] = True
    with open(mf, 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    with open(os.path.join(a.path, 'plan.md'), 'w', encoding='utf-8') as f:
        f.write(PLAN.format(title=a.title, level=a.level))
    ov = os.path.join(a.path, 'content', '00-start-here.md')
    if not os.path.exists(ov):
        with open(ov, 'w', encoding='utf-8') as f:
            f.write(OVERVIEW.replace('{{-}}', '{-}'))
    print('Created %s (study.json, plan.md, content/00-start-here.md)' % a.path)
    if a.sources:
        cmd = [sys.executable, os.path.join(HERE, 'extract_source.py')] + a.sources + ['-o', os.path.join(a.path, 'source')]
        print('Extracting sources ...')
        subprocess.call(cmd)
    print('Next: read the source pages, fill plan.md, then write content/01-*.md one chapter at a time.')


if __name__ == '__main__':
    main()
