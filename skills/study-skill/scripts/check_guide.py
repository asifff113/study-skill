#!/usr/bin/env python3
"""Check a study guide before it is delivered. Exit code 1 means: not done.

  python check_guide.py PROJECT_DIR [--min-coverage 0.9] [--strict]

Rebuilds the guide, then checks four things. Each problem prints a "fix:" line.

  1. Completeness   banned truncation phrases, placeholders, [PAUSED] markers, emoji,
                    empty or unclosed directives.
  2. Depth          words per section against the depth floor in study.json, worked
                    examples and self-checks present, formulas explained.
  3. Coverage       every source page with content is cited somewhere ([[S1 p.12]]) or
                    listed in study.json "skip"; figure pages, bold terms and numbers
                    from the source show up in the guide. Needs source/manifest.json.
  4. Integrity      the built HTML: no leftover placeholders, unique ids, working
                    contents links, no unexpected network requests, nothing lost
                    between the Markdown and the page.

Standard library only.
"""
import argparse
import html
import json
import os
import re
import sys
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_guide  # noqa: E402

FLOORS = {'quick': 70, 'standard': 160, 'deep': 280}  # teaching words per ## section

BANNED = [
    (r'\bfor (the sake of )?brevity\b', 'says it is cutting content'),
    (r'\bthe rest (follows|is similar|works the same)', 'skips the rest'),
    (r'\bsimilarly for the (rest|remaining|others)\b', 'skips the rest'),
    (r'\b(left|leave(s)?) (this )?as an exercise\b', 'hands work back to the student'),
    (r'\blet me know if you (want|would like)\b', 'chat filler inside the guide'),
    (r"\bI can (provide|add|expand|go into) (more|further)\b", 'chat filler inside the guide'),
    (r'\b(details|content|this section|the remainder)\s+(is |are )?(omitted|skipped|truncated)\b', 'says it omitted content'),
    (r'\bbeyond the scope of this (guide|summary|page)\b', 'declines to cover material'),
    (r'\bin the interest of (space|time)\b', 'says it is cutting content'),
    (r'\b(TODO|TBD|FIXME|XXX)\b', 'unfinished placeholder'),
    (r'lorem ipsum', 'placeholder text'),
    (r'\[(insert|add|placeholder)[^\]]*\]', 'placeholder text'),
    (r'\bas an AI\b', 'production language in the guide'),
    (r'\b(this|the) (HTML|web ?page|artifact) (was|is) (generated|created|built)\b', 'production language in the guide'),
]
EMOJI = re.compile('[\U0001F300-\U0001FAFF\U00002600-\U000026FF\U00002700-\U000027BF\U0001F000-\U0001F2FF️]')
ALLOWED_HOSTS = ('cdn.jsdelivr.net', 'fonts.googleapis.com', 'fonts.gstatic.com')


class Result:
    def __init__(self):
        self.items = []

    def add(self, level, area, msg, fix=''):
        self.items.append((level, area, msg, fix))

    def count(self, level):
        return sum(1 for x in self.items if x[0] == level)


class Scan(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr',
            'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'use', 'stop', 'image'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.dupes, self.hrefs, self.ext = set(), [], [], []
        self.stack, self.mismatch = [], 0
        self.text, self.skip = [], 0
        self.in_toc = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            if a['id'] in self.ids:
                self.dupes.append(a['id'])
            self.ids.add(a['id'])
        if tag == 'a' and a.get('href', '').startswith('#'):
            self.hrefs.append(a['href'][1:])
        for k in ('src', 'href'):
            v = a.get(k, '')
            if tag in ('script', 'link', 'img', 'iframe', 'source', 'video', 'audio') and re.match(r'^(https?:)?//', v):
                self.ext.append(v)
        if tag in ('script', 'style'):
            self.skip += 1
        if tag not in self.VOID and not tag.startswith('svg:'):
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            self.ids.add(a['id'])

    def handle_endtag(self, tag):
        if tag in ('script', 'style') and self.skip:
            self.skip -= 1
        if tag in self.VOID:
            return
        if tag in self.stack:
            while self.stack:
                t = self.stack.pop()
                if t == tag:
                    break
                if t not in ('p', 'li', 'td', 'th', 'tr', 'option'):
                    self.mismatch += 1
        else:
            self.mismatch += 1

    def handle_data(self, data):
        if not self.skip:
            self.text.append(data)


def parse_citation(text, default_doc):
    """'S1 p.12-14, p.20' -> [('S1', 12..14), ('S1', 20)]"""
    out = []
    docs = re.findall(r'\b(S\d+)\b', text)
    doc = docs[0] if docs else default_doc
    for part in re.split(r'[;,]\s*(?=S\d+\b)', text):
        d = re.findall(r'\b(S\d+)\b', part)
        cur = d[0] if d else doc
        for m in re.finditer(r'(?:pp?\.?|pages?|slides?|parts?|§)\s*(\d+)(?:\s*[-–]\s*(\d+))?((?:\s*,\s*\d+(?:\s*[-–]\s*\d+)?)*)', part, re.I):
            a = int(m.group(1))
            b = int(m.group(2)) if m.group(2) else a
            for n in range(a, min(b, a + 400) + 1):
                out.append((cur, n))
            for extra in re.finditer(r'(\d+)(?:\s*[-–]\s*(\d+))?', m.group(3) or ''):
                x = int(extra.group(1))
                y = int(extra.group(2)) if extra.group(2) else x
                for n in range(x, min(y, x + 400) + 1):
                    out.append((cur, n))
    return out


def ranges(nums):
    nums = sorted(set(nums))
    out, start, prev = [], None, None
    for n in nums:
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            out.append('%d' % start if start == prev else '%d-%d' % (start, prev))
            start = prev = n
    if start is not None:
        out.append('%d' % start if start == prev else '%d-%d' % (start, prev))
    return ', '.join(out)


def norm(s):
    return re.sub(r'\s+', ' ', html.unescape(s)).strip().lower()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('path', help='project folder or a single .md guide')
    ap.add_argument('--min-coverage', type=float, default=None, help='share of content pages that must be cited (default 0.9, or study.json "min_coverage")')
    ap.add_argument('--strict', action='store_true', help='treat warnings as failures')
    ap.add_argument('--offline', action='store_true', help='build without CDN references')
    a = ap.parse_args()

    R = Result()
    out, rep = build_guide.build(a.path, None, a.offline, quiet=True)
    meta, texts, root = build_guide.load_project(a.path)
    depth = str(meta.get('depth', rep.get('depth', 'standard'))).lower()
    floor = FLOORS.get(depth, FLOORS['standard'])

    # ---------------- 1. completeness (scan the Markdown, report file:line)
    for fp, t in texts:
        name = os.path.basename(fp)
        in_code = False
        for ln, line in enumerate(t.splitlines(), 1):
            if line.strip().startswith(('```', '~~~')):
                in_code = not in_code
                continue
            if in_code:
                continue
            for pat, why in BANNED:
                if re.search(pat, line, re.I):
                    R.add('FAIL', 'completeness', '%s:%d %s: "%s"' % (name, ln, why, line.strip()[:90]),
                          'write the missing content in full; if the limit is near, stop at a section boundary and continue in the next turn')
            if '[PAUSED' in line:
                R.add('FAIL', 'completeness', '%s:%d still contains a [PAUSED] marker' % (name, ln), 'finish the remaining sections, then remove the marker')
            if EMOJI.search(line):
                R.add('FAIL', 'design', '%s:%d emoji in content: "%s"' % (name, ln, line.strip()[:60]), 'remove it; the shell has SVG icons for every callout type')
            if re.search(r'(?<!\.)\.\.\.(?!\.)|…', line) and not re.search(r'\$[^$]*\.\.\.[^$]*\$|\\(c|l)?dots', line):
                R.add('WARN', 'completeness', '%s:%d ellipsis "...": make sure nothing was cut' % (name, ln), 'if it stands for omitted content, write the content')
    for w in rep['warnings']:
        lvl = 'FAIL' if ('unclosed' in w or 'PAUSED' in w) else 'WARN'
        R.add(lvl, 'build', w, 'fix the Markdown and rebuild')

    # ---------------- 2. depth
    secs = rep['sections']
    level2 = [s for s in secs if s['level'] == 2]
    sw = rep['section_words']
    thin = []
    for s in level2:
        wds = sw.get(s['id'], 0)
        if wds < floor * 0.5:
            thin.append(s)
            R.add('FAIL', 'depth', 'section %s "%s" has %d words; the %s floor is %d' % (s['number'] or s['id'], s['title'][:50], wds, depth, floor),
                  'teach it fully: intuition, mechanism, worked example, pitfall. Or merge it into a neighbour if it is truly tiny')
        elif wds < floor:
            R.add('WARN', 'depth', 'section %s "%s" is thin: %d words (floor %d)' % (s['number'] or s['id'], s['title'][:50], wds, floor),
                  'check nothing was compressed away; add the worked example or the why')
    stats = rep['stats']
    callouts = stats.get('callouts', {})
    if level2 and not callouts.get('example') and depth != 'quick':
        R.add('WARN', 'depth', 'no :::example anywhere', 'every procedure or formula needs a worked example with intermediate steps')
    nchecks = stats.get('checks', 0) + stats.get('quizzes', 0)
    chapters = [s for s in secs if s['level'] == 1]
    if chapters and nchecks < len(chapters):
        R.add('WARN', 'depth', '%d self-checks for %d chapters' % (nchecks, len(chapters)), 'end every chapter (ideally every section) with :::check or :::quiz')
    for fp, t in texts:
        name = os.path.basename(fp)
        stripped = re.sub(r':::formula.*?\n:::', '', t, flags=re.S)
        stripped = re.sub(r'```.*?```', '', stripped, flags=re.S)
        n_disp = len(re.findall(r'^\s*\$\$', stripped, re.M)) // 2 + len(re.findall(r'^\s*\$\$.+\$\$\s*$', stripped, re.M))
        if n_disp >= 2:
            R.add('WARN', 'depth', '%s: %d display equations outside :::formula' % (name, n_disp),
                  'give key equations a :::formula block that names every symbol and says it in words')

    # ---------------- 3. coverage against the source manifest
    labels, docs = build_guide.load_sources(root, meta)
    guide_text = ''
    with open(out, encoding='utf-8') as f:
        page_html = f.read()
    sc = Scan()
    sc.feed(page_html)
    guide_text = norm(' '.join(sc.text))
    coverage_line = 'no source manifest (run extract_source.py to enable coverage checks)'
    if docs:
        default_doc = docs[0]['id'] if len(docs) == 1 else None
        cited = set()
        for c in rep['citations']:
            for d, n in parse_citation(c['text'], default_doc):
                if d:
                    cited.add((d, n))
        skip = set()
        skip_spec = meta.get('skip', [])
        if isinstance(skip_spec, str):
            skip_spec = [skip_spec]
        for item in skip_spec:
            spec = item.split(':', 1)[0]
            for d, n in parse_citation(spec, default_doc):
                if d:
                    skip.add((d, n))
        min_cov = a.min_coverage if a.min_coverage is not None else float(meta.get('min_coverage', 0.9))
        total_need = total_got = 0
        for d in docs:
            need = [p['n'] for p in d['pages'] if not p.get('empty') and (p.get('words', 0) >= 15 or p.get('needs_visual')) and (d['id'], p['n']) not in skip]
            got = [n for n in need if (d['id'], n) in cited]
            missing = [n for n in need if (d['id'], n) not in cited]
            total_need += len(need)
            total_got += len(got)
            if missing:
                R.add('WARN', 'coverage', '%s (%s): pages never cited: %s' % (d['id'], d['file'], ranges(missing)),
                      'teach what is on those pages and cite them, or list them in study.json "skip" with a reason')
            vis = [n for n in d.get('visual_pages', []) if n in missing]
            if vis:
                R.add('WARN', 'coverage', '%s: figure or scanned pages not cited: %s' % (d['id'], ranges(vis)),
                      'open the page renders in source/%s/img/ and teach what the figure shows' % d['id'])
            terms = [x['term'] for x in d.get('emph_terms', []) if len(x['term']) >= 4 and (d['id'], x['page']) not in skip]
            lost = [t for t in terms if norm(t) not in guide_text]
            if terms and lost:
                share = 1 - len(lost) / float(len(terms))
                lvl = 'WARN'
                R.add(lvl, 'coverage', '%s: %d of %d emphasised source terms appear in the guide (%.0f%%). Missing: %s' % (
                    d['id'], len(terms) - len(lost), len(terms), share * 100, '; '.join(lost[:25]) + (' ...' if len(lost) > 25 else '')),
                    'the source bolded these for a reason: define each one where it belongs')
            nums = [x for x in d.get('numbers', []) if (d['id'], x['page']) not in skip]
            nlost = [x for x in nums if norm(x['value'].split()[0].replace(',', '')) not in guide_text.replace(',', '')]
            if nums and len(nlost) > max(3, 0.25 * len(nums)):
                R.add('WARN', 'coverage', '%s: %d of %d numbers from the source do not appear, e.g. %s' % (
                    d['id'], len(nlost), len(nums), '; '.join('p.%d "%s"' % (x['page'], x['context'][:50]) for x in nlost[:6])),
                    'exams test numbers: keep every number that matters, with its unit and meaning')
        cov = total_got / float(total_need) if total_need else 1.0
        coverage_line = 'page coverage %.0f%% (%d of %d content pages cited; floor %.0f%%)' % (cov * 100, total_got, total_need, min_cov * 100)
        if cov < min_cov:
            R.add('FAIL', 'coverage', coverage_line, 'cover the uncited pages listed above; this is the anti-compression gate')
        bad = [c['text'] for c in rep['citations'] if not parse_citation(c['text'], default_doc)]
        if bad:
            R.add('WARN', 'coverage', 'citations without a page number: %s' % '; '.join(sorted(set(bad))[:10]), 'write chips as [[S1 p.12]]')
        no_cite = []
        cited_secs = set(c['section'] for c in rep['citations'])
        for s in level2:
            if s['id'] not in cited_secs:
                no_cite.append(s['number'] or s['title'][:30])
        if no_cite:
            R.add('WARN', 'coverage', 'sections without any source chip: %s' % ', '.join(no_cite[:20]),
                  'cite the pages each section teaches; mark added material with :::extra')

    # ---------------- 4. integrity of the built page
    if re.search(r'\{\{[A-Z_]+\}\}', page_html):
        R.add('FAIL', 'integrity', 'built page still contains {{PLACEHOLDER}} text', 'report this as a build_guide.py bug')
    if sc.dupes:
        R.add('FAIL', 'integrity', 'duplicate ids: %s' % ', '.join(sorted(set(sc.dupes))[:10]), 'give headings unique {#ids}')
    dead = [h for h in sc.hrefs if h and h not in sc.ids]
    if dead:
        R.add('FAIL', 'integrity', 'links to missing anchors: %s' % ', '.join(sorted(set(dead))[:10]), 'fix the #anchor or the heading id')
    if sc.mismatch > 3:
        R.add('WARN', 'integrity', '%d mismatched HTML tags (usually raw HTML or SVG in the content)' % sc.mismatch, 'check raw <svg>/<div> blocks are closed')
    odd = [u for u in sc.ext if not any(h in u for h in ALLOWED_HOSTS)]
    if odd:
        R.add('FAIL', 'integrity', 'unexpected external resources: %s' % ', '.join(odd[:5]), 'inline the asset or remove it; the guide must work offline')
    if rep['bytes'] > 1_500_000:
        R.add('WARN', 'integrity', 'page is %.1f MB' % (rep['bytes'] / 1e6), 'split into one guide per part (one project per part), never by shortening')
    md_words = 0
    for fp, t in texts:
        body = re.sub(r'```.*?```', ' ', t, flags=re.S)
        body = re.sub(r'<svg.*?</svg>', ' ', body, flags=re.S | re.I)
        body = re.sub(r'^:::.*$|^\+\+\+$|^---$', ' ', body, flags=re.M)
        body = re.sub(r'\$\$.*?\$\$|\$[^$\n]+\$', ' ', body, flags=re.S)
        body = re.sub(r'\[\[.*?\]\]|[#*_`>|=\-]+', ' ', body)
        md_words += len(re.findall(r"[\w'’]+", body, flags=re.U))
    html_main = page_html.split('<article class="page">', 1)[-1]
    html_main = re.sub(r'<(script|style|svg)\b.*?</\1>', ' ', html_main, flags=re.S | re.I)
    html_main = re.sub(r'<span class="(math raw|src)"[^>]*>.*?</span>', ' ', html_main, flags=re.S)
    html_main = re.sub(r'<div class="math-display raw">.*?</div>', ' ', html_main, flags=re.S)
    html_words = len(re.findall(r"[\w'’]+", html.unescape(re.sub(r'<[^>]+>', ' ', html_main)), flags=re.U))
    if md_words and html_words < 0.95 * md_words:
        R.add('FAIL', 'integrity', 'the page shows %d words but the Markdown has about %d: content was lost in the build' % (html_words, md_words),
              'look for an unclosed ::: directive or code fence')

    # ---------------- report
    print('Study guide check: %s' % rep['output'])
    print('  %d words, ~%d min, %d chapters, %d sections, %d self-checks, %d figures, depth=%s (floor %d words/section)' % (
        rep['words'], rep['minutes'], len(chapters), len(level2), nchecks, stats.get('figures', 0), depth, floor))
    print('  %s' % coverage_line)
    order = {'FAIL': 0, 'WARN': 1}
    for lvl, area, msg, fix in sorted(R.items, key=lambda x: order[x[0]]):
        print('%s [%s] %s' % (lvl, area, msg))
        if fix:
            print('     fix: %s' % fix)
    fails, warns = R.count('FAIL'), R.count('WARN')
    with open(os.path.splitext(out)[0] + '.check.json', 'w', encoding='utf-8') as f:
        json.dump({'fails': fails, 'warnings': warns, 'coverage': coverage_line,
                   'items': [dict(zip(('level', 'area', 'message', 'fix'), x)) for x in R.items]}, f, indent=2, ensure_ascii=False)
    if fails or (a.strict and warns):
        print('RESULT: NOT DONE (%d fail, %d warn). Fix, rebuild, re-check.' % (fails, warns))
        sys.exit(1)
    print('RESULT: PASS (%d warnings to review)' % warns)


if __name__ == '__main__':
    main()
