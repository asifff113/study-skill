#!/usr/bin/env python3
"""Build a study guide: canonical Markdown content -> one self-contained HTML file.

The model writes teaching content in Markdown plus a small set of study
directives (:::intuition, :::formula, :::check, ...). This script owns every
byte of HTML, CSS and JS, so no output budget is spent on markup and nothing
the model wrote can be silently dropped during "presentation".

Usage:
  python build_guide.py PROJECT_DIR [-o OUT.html] [--offline]
  python build_guide.py guide.md [-o OUT.html]

PROJECT_DIR layout (see references/content-format.md):
  study.json          metadata (title, subject, level, palette, ...)
  content/*.md        one file per chapter, built in filename order
  source/manifest.json  optional, written by extract_source.py

Standard library only. Python 3.8+.
"""
import argparse
import datetime
import html
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SHELL = os.path.join(HERE, '..', 'templates', 'shell.html')

KATEX = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">\n'
         '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>\n'
         '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>')
MERMAID = '<script defer src="https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"></script>'

# type: (default title, colour class, icon, shown in Skim mode)
CALLOUTS = {
    'intuition': ('Intuition', 'intuition', 'intuition', False),
    'analogy': ('Analogy', 'intuition', 'intuition', False),
    'definition': ('Definition', 'definition', 'definition', True),
    'theorem': ('Theorem', 'definition', 'definition', True),
    'rule': ('Rule', 'definition', 'definition', True),
    'formula': ('Formula', 'formula', 'formula', True),
    'example': ('Worked example', 'example', 'example', False),
    'pitfall': ('Common mistake', 'pitfall', 'pitfall', True),
    'misconception': ('Misconception', 'pitfall', 'pitfall', True),
    'warning': ('Watch out', 'warning', 'pitfall', True),
    'exam': ('Exam angle', 'exam', 'exam', True),
    'takeaway': ('Key takeaway', 'takeaway', 'takeaway', True),
    'summary': ('Summary', 'takeaway', 'takeaway', True),
    'cheatsheet': ('Cheat sheet', 'cheatsheet', 'takeaway', True),
    'note': ('Note', 'note', 'note', False),
    'tip': ('Tip', 'tip', 'note', False),
    'extra': ('Beyond the source', 'extra', 'extra', False),
}
CONTAINERS = {'deep', 'proof', 'derivation', 'compare', 'contrast', 'steps', 'check', 'quiz',
              'cards', 'glossary', 'figure', 'tr', 'panels', 'tabs', 'chain', 'tagline'}
HL_COLORS = ('yellow', 'blue', 'green', 'pink', 'purple', 'orange')
WEB_FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
             '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Caveat:wght@500;700&family=Hind+Siliguri:wght@400;500;600;700'
             '&family=Inter:wght@400;500;600;700&display=swap">')
LANG_LABELS = {'en': 'English', 'bn': 'বাংলা', 'hi': 'हिन्दी', 'ur': 'اردو', 'ar': 'العربية', 'es': 'Español', 'fr': 'Français',
               'de': 'Deutsch', 'zh': '中文', 'zh-cn': '中文', 'ja': '日本語', 'ko': '한국어', 'pt': 'Português', 'id': 'Bahasa',
               'tr': 'Türkçe', 'ru': 'Русский', 'ta': 'தமிழ்', 'ne': 'नेपाली', 'vi': 'Tiếng Việt'}

INLINE_TAGS = re.compile(r'</?(?:sub|sup|kbd|mark|abbr|br|span|u|s|small|em|strong|b|i|code|var|wbr|q|cite|dfn|time)(?:\s[^<>]*)?/?>', re.I)
RAW_BLOCK = re.compile(r'^<(?:/?)(?:div|svg|figure|table|details|section|aside|p|img|iframe|video|audio|canvas|picture|dl|ol|ul|blockquote|form|math|style|hr|br|h[1-6]|center|nav)\b', re.I)
LIST_RE = re.compile(r'^(\s*)([-*+]|\d{1,3}[.)])\s+(.*)$')
FENCE_RE = re.compile(r'^(\s*)(`{3,}|~{3,})\s*([\w+#.-]*)\s*(.*)$')
HEAD_RE = re.compile(r'^(#{1,4})\s+(.+?)\s*$')
ATTR_RE = re.compile(r'\s*\{([^{}]*)\}\s*$')
TABLE_SEP = re.compile(r'^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$')
DIR_RE = re.compile(r'^:::\s*([A-Za-z][\w-]*)\s*(.*)$')


def esc(s):
    return html.escape(s, quote=False)


def esc_attr(s):
    return html.escape(s, quote=True)


def slugify(s):
    s = unicodedata.normalize('NFKD', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'[^\w\s-]', '', s, flags=re.U).strip().lower()
    s = re.sub(r'[\s_-]+', '-', s)
    return s[:60].strip('-') or 'section'


def strip_tags(s):
    return re.sub(r'<[^>]+>', ' ', s)


def word_count(htmltext):
    t = html.unescape(strip_tags(htmltext))
    return len(re.findall(r"[\w'’-]+", t, flags=re.U))


class Ctx:
    def __init__(self, sources):
        self.toc = []            # (level, id, number, title_html)
        self.ids = set()
        self.chapter = 0
        self.section = 0
        self.cur = 'top'
        self.qn = {}
        self.figs = 0
        self.math = False
        self.mermaid = False
        self.cites = []          # (section_id, raw citation text)
        self.warnings = []
        self.sources = sources   # id -> label
        self.stats = {'checks': 0, 'quizzes': 0, 'cards': 0, 'figures': 0, 'callouts': {}, 'deep': 0, 'steps': 0}
        self.sections = []       # [{id, number, title, level}]
        self.file = ''
        self.numbered = True
        self.ch_numbered = True
        self.tr_lang = ''        # second language code, e.g. "bn"
        self.tr_label = ''
        self.tr_used = False

    def uid(self, base):
        base = slugify(base)
        i, u = 1, base
        while u in self.ids:
            i += 1
            u = '%s-%d' % (base, i)
        self.ids.add(u)
        return u

    def warn(self, msg):
        self.warnings.append('%s: %s' % (self.file or 'content', msg))

    def heading(self, lvl, txt):
        """Top-level heading: # = chapter, ## = section, ### / #### = sub-headings."""
        title, attrs = split_attrs(txt)
        th = inline(title, self)
        if attrs['id']:
            sid = attrs['id']
            if sid in self.ids:
                self.warn('duplicate heading id #%s' % sid)
            self.ids.add(sid)
        else:
            sid = self.uid(title)
        num = ''
        if lvl == 1:
            self.section = 0
            self.ch_numbered = self.numbered and not attrs['unnumbered']
            if self.ch_numbered:
                self.chapter += 1
                num = str(self.chapter)
        elif lvl == 2:
            self.section += 1
            if self.ch_numbered and not attrs['unnumbered']:
                num = '%d.%d' % (max(self.chapter, 1), self.section)
        if lvl <= 2:
            self.cur = sid
            self.toc.append((lvl, sid, num, th))
            self.sections.append({'id': sid, 'number': num, 'title': html.unescape(strip_tags(th)).strip(),
                                  'level': lvl, 'file': self.file})
        tag = inline(attrs['kv']['tag'], self) if attrs['kv'].get('tag') else ''
        return {'lvl': lvl, 'id': sid, 'num': num, 'html': th, 'classes': attrs['classes'], 'tag': tag}


# ---------------------------------------------------------------- inline
def inline(text, ctx):
    store = []

    def keep(s):
        store.append(s)
        return '\x00%d\x00' % (len(store) - 1)

    # code spans first: nothing inside them is interpreted
    text = re.sub(r'(`+)(.+?)\1', lambda m: keep('<code>%s</code>' % esc(m.group(2).strip())), text)

    # math: kept verbatim (escaped) for KaTeX auto-render; readable as TeX if offline
    def mth(m):
        ctx.math = True
        return keep('<span class="math raw">%s</span>' % esc(m.group(0)))
    text = re.sub(r'\\\((.+?)\\\)', mth, text)
    text = re.sub(r'(?<![\\$\w])\$(?=[^\s$])([^$\n]+?)(?<=[^\s\\])\$(?![\w\d$])', mth, text)

    # source chips [[S1 p.12]]
    def chip(m):
        raw = m.group(1).strip()
        ctx.cites.append((ctx.cur, raw))
        title = ''
        first = raw.split()[0] if raw.split() else ''
        if first in ctx.sources:
            title = ' title="%s"' % esc_attr(ctx.sources[first])
        return keep('<span class="src"%s>%s</span>' % (title, esc(raw)))
    text = re.sub(r'\[\[(.+?)\]\]', chip, text)

    # images and links
    def img(m):
        alt, src = m.group(1), m.group(2)
        return keep('<img src="%s" alt="%s" loading="lazy">' % (esc_attr(src), esc_attr(alt)))
    text = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)', img, text)

    # coloured highlighter: [key term]{.blue}
    def hl(m):
        col = m.group(2).lower()
        if col not in HL_COLORS:
            ctx.warn('unknown highlight colour .%s (use %s)' % (col, ', '.join(HL_COLORS)))
            col = 'yellow'
        return keep('<mark class="hl hl-%s">%s</mark>' % (col, inline(m.group(1), ctx)))
    text = re.sub(r'\[([^\]\[]+)\]\{\.([a-zA-Z]+)\}', hl, text)

    def link(m):
        label, href = m.group(1), m.group(2)
        ext = re.match(r'^[a-z][a-z0-9+.-]*:', href, re.I) and not href.startswith('#')
        attrs = ' target="_blank" rel="noopener"' if ext else ''
        return keep('<a href="%s"%s>%s</a>' % (esc_attr(href), attrs, inline(label, ctx)))
    text = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, text)

    # whitelisted inline HTML passes through
    text = INLINE_TAGS.sub(lambda m: keep(m.group(0)), text)
    text = re.sub(r'&(#\d+|#x[0-9a-f]+|[a-z]+);', lambda m: keep(m.group(0)), text, flags=re.I)

    text = esc(text)
    text = re.sub(r'\*\*(?=\S)(.+?)(?<=\S)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'__(?=\S)(.+?)(?<=\S)__', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<![\w*])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![\w*])', r'<em>\1</em>', text)
    text = re.sub(r'(?<![\w_])_(?=[^\s_])(.+?)(?<=[^\s_])_(?![\w_])', r'<em>\1</em>', text)
    text = re.sub(r'==(?=\S)(.+?)(?<=\S)==', r'<mark>\1</mark>', text)
    text = re.sub(r'~~(?=\S)(.+?)(?<=\S)~~', r'<s>\1</s>', text)

    for _ in range(6):
        if '\x00' not in text:
            break
        text = re.sub(r'\x00(\d+)\x00', lambda m: store[int(m.group(1))], text)
    return text


# ---------------------------------------------------------------- blocks
def is_block_start(line):
    s = line.strip()
    return bool(FENCE_RE.match(line) or DIR_RE.match(s) or HEAD_RE.match(s) or s.startswith('$$')
                or s.startswith('\\[') or s.startswith('>') or LIST_RE.match(line)
                or re.match(r'^(-{3,}|\*{3,}|_{3,})$', s))


def find_close(lines, i):
    """lines[i] opens a directive; return index of its closing ':::' line."""
    depth = 0
    for j in range(i, len(lines)):
        s = lines[j].strip()
        if DIR_RE.match(s):
            depth += 1
        elif s == ':::' or re.match(r'^:::\s*$', s):
            depth -= 1
            if depth == 0:
                return j
    return None


def parse_list(lines, i, ctx):
    m = LIST_RE.match(lines[i])
    base = len(m.group(1))
    ordered = m.group(2)[0].isdigit()
    start = int(re.match(r'\d+', m.group(2)).group(0)) if ordered else 1
    items = []
    cur = None
    j = i
    while j < len(lines):
        line = lines[j]
        mm = LIST_RE.match(line)
        if mm and len(mm.group(1)) == base and (mm.group(2)[0].isdigit()) == ordered:
            cur = [mm.group(3)]
            items.append(cur)
            j += 1
            continue
        if not line.strip():
            # blank: list continues only if next non-blank is indented or another item
            k = j + 1
            while k < len(lines) and not lines[k].strip():
                k += 1
            if k < len(lines):
                nm = LIST_RE.match(lines[k])
                ind = len(lines[k]) - len(lines[k].lstrip())
                if (nm and len(nm.group(1)) == base) or ind > base:
                    cur.append('')
                    j += 1
                    continue
            break
        ind = len(line) - len(line.lstrip())
        if ind > base:
            cur.append(line[min(ind, base + 4):] if ind >= base + 2 else line.lstrip())
            j += 1
            continue
        if is_block_start(line):
            break
        cur.append(line.strip())  # lazy continuation
        j += 1
    out = []
    for it in items:
        while it and not it[-1].strip():
            it.pop()
        if len(it) == 1 or (all(x.strip() for x in it) and not any(is_block_start(x) for x in it[1:])):
            out.append('<li>%s</li>' % inline(' '.join(x.strip() for x in it), ctx))
        else:
            out.append('<li>%s</li>' % ''.join(parse_blocks(it, ctx, nested=True)))
    tag = 'ol' if ordered else 'ul'
    st = ' start="%d"' % start if ordered and start != 1 else ''
    return '<%s%s>%s</%s>' % (tag, st, ''.join(out), tag), j


def parse_table(lines, i, ctx):
    def cells(row):
        row = row.strip()
        if row.startswith('|'):
            row = row[1:]
        if row.endswith('|'):
            row = row[:-1]
        parts, buf, code = [], '', False
        for ch in row:
            if ch == '`':
                code = not code
            if ch == '|' and not code and not buf.endswith('\\'):
                parts.append(buf)
                buf = ''
            else:
                buf += ch
        parts.append(buf)
        return [p.strip().replace('\\|', '|') for p in parts]
    head = cells(lines[i])
    aligns = []
    for c in cells(lines[i + 1]):
        aligns.append('num' if c.endswith(':') and not c.startswith(':') else '')
    j = i + 2
    body = []
    while j < len(lines) and lines[j].strip() and '|' in lines[j]:
        body.append(cells(lines[j]))
        j += 1

    def td(tag, c, k):
        cls = ' class="num"' if k < len(aligns) and aligns[k] else ''
        return '<%s%s>%s</%s>' % (tag, cls, inline(c, ctx), tag)
    h = '<tr>%s</tr>' % ''.join(td('th', c, k) for k, c in enumerate(head))
    b = ''.join('<tr>%s</tr>' % ''.join(td('td', c, k) for k, c in enumerate(r)) for r in body)
    return '<div class="table-wrap"><table><thead>%s</thead><tbody>%s</tbody></table></div>' % (h, b), j


def parse_blocks(lines, ctx, nested=False):
    out = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue

        m = FENCE_RE.match(line)
        if m:
            fence, lang = m.group(2), m.group(3).lower()
            body, j = [], i + 1
            while j < n and not lines[j].strip().startswith(fence[0] * len(fence)):
                body.append(lines[j])
                j += 1
            if j >= n:
                ctx.warn('unclosed code fence')
            text = '\n'.join(body)
            if lang == 'mermaid':
                ctx.mermaid = True
                out.append(('mermaid', '<div class="mermaid-wrap wide"><pre class="mermaid">%s</pre></div>' % esc(text)))
            elif lang in ('raw', 'html-raw', 'svg'):
                out.append(('raw', text))
            else:
                cls = ' class="language-%s"' % esc_attr(lang) if lang else ''
                out.append(('code', '<pre><code%s>%s</code></pre>' % (cls, esc(text))))
            i = j + 1
            continue

        m = DIR_RE.match(s)
        if m:
            j = find_close(lines, i)
            if j is None:
                ctx.warn('unclosed directive :::%s (add a line with ::: to close it)' % m.group(1))
                j = n
            name = m.group(1).lower()
            if name in ('tr', 'translation') or (ctx.tr_lang and name == ctx.tr_lang.lower()):
                # translation of the blocks just above it: tag them so "second language only" can hide them
                for k in range(len(out) - 1, -1, -1):
                    kind = out[k][0]
                    if kind not in ('p', 'list', 'quote'):
                        break
                    out[k] = (kind, re.sub(r'^<(\w+)', r'<\1 data-tr', out[k][1], count=1))
                out.append(('tr', render_translation(m.group(2).strip(), lines[i + 1:j], ctx)))
            else:
                out.append(('dir', render_directive(name, m.group(2).strip(), lines[i + 1:j], ctx)))
            i = j + 1
            continue

        if s.startswith('$$') or s.startswith('\\['):
            close = '$$' if s.startswith('$$') else '\\]'
            body = [s]
            j = i
            if not (len(s) > 2 and s.endswith(close) and s != close):
                j = i + 1
                while j < n and close not in lines[j]:
                    body.append(lines[j])
                    j += 1
                if j < n:
                    body.append(lines[j])
            ctx.math = True
            out.append(('math', '<div class="math-display raw">%s</div>' % esc('\n'.join(x.strip() for x in body))))
            i = j + 1
            continue

        m = HEAD_RE.match(s)
        if m:
            lvl, txt = len(m.group(1)), m.group(2)
            if nested:
                title, _ = split_attrs(txt)
                out.append(('h', '<h4>%s</h4>' % inline(title, ctx)))
            else:
                out.append(('head', ctx.heading(lvl, txt)))
            i += 1
            continue

        if re.match(r'^(-{3,}|\*{3,}|_{3,})$', s):
            out.append(('hr', '<hr>'))
            i += 1
            continue

        if '|' in s and i + 1 < n and TABLE_SEP.match(lines[i + 1]):
            h, i = parse_table(lines, i, ctx)
            out.append(('table', h))
            continue

        if s.startswith('>'):
            body = []
            while i < n and lines[i].strip().startswith('>'):
                body.append(re.sub(r'^\s*>\s?', '', lines[i]))
                i += 1
            out.append(('quote', '<blockquote>%s</blockquote>' % ''.join(parse_blocks(body, ctx, nested=True))))
            continue

        if LIST_RE.match(line):
            h, i = parse_list(lines, i, ctx)
            out.append(('list', h))
            continue

        if RAW_BLOCK.match(s):
            body = []
            while i < n and lines[i].strip():
                body.append(lines[i])
                i += 1
            out.append(('raw', '\n'.join(body)))
            continue

        para = []
        while i < n and lines[i].strip() and not (para and is_block_start(lines[i])) and not DIR_RE.match(lines[i].strip()):
            ln = lines[i]
            para.append(ln.strip() + ('<br>' if ln.endswith('  ') else ''))
            i += 1
        out.append(('p', '<p>%s</p>' % inline(' '.join(para), ctx)))
    if nested:
        return [val for _, val in out]
    return out


def split_attrs(txt):
    m = ATTR_RE.search(txt)
    attrs = {'id': None, 'classes': [], 'unnumbered': False, 'kv': {}}
    if m:
        inner = m.group(1)
        for k, v in re.findall(r'([\w-]+)="([^"]*)"', inner):
            attrs['kv'][k] = v
        inner = re.sub(r'[\w-]+="[^"]*"', ' ', inner)
        for tok in inner.split():
            if tok.startswith('#'):
                attrs['id'] = tok[1:]
            elif tok.startswith('.'):
                attrs['classes'].append(tok[1:])
            elif tok in ('-', '.unnumbered'):
                attrs['unnumbered'] = True
        txt = txt[:m.start()].rstrip()
    return txt, attrs


# ---------------------------------------------------------------- directives
def icon(name):
    return '<svg class="ico" aria-hidden="true"><use href="#i-%s"/></svg>' % name


def blocks_html(lines, ctx):
    return ''.join(parse_blocks(lines, ctx, nested=True))


def render_directive(name, args, body, ctx):
    if name in CALLOUTS:
        default, cls, ico, keep = CALLOUTS[name]
        ctx.stats['callouts'][name] = ctx.stats['callouts'].get(name, 0) + 1
        if not any(x.strip() for x in body):
            ctx.warn(':::%s is empty' % name)
        inner = render_formula_body(body, ctx) if name == 'formula' else blocks_html(body, ctx)
        tt = '<span class="tt">%s</span>' % inline(args, ctx) if args else ''
        return ('<aside class="callout c-%s%s" data-kind="%s"><div class="callout-h">%s<span>%s</span>%s</div>'
                '<div class="callout-b">%s</div></aside>') % (cls, ' keep' if keep else '', name, icon(ico), default, tt, inner)

    if name in ('deep', 'proof', 'derivation'):
        ctx.stats['deep'] += 1
        is_open = bool(re.search(r'(^|\s)open$', args))
        args = re.sub(r'(^|\s)open$', '', args).strip()
        label = {'deep': 'Deep dive', 'proof': 'Proof', 'derivation': 'Derivation'}[name]
        title = '%s: %s' % (label, inline(args, ctx)) if args else label
        return '<details class="deep"%s><summary>%s<span>%s</span></summary><div class="deep-b">%s</div></details>' % (
            ' open' if is_open else '', icon('deep'), title, blocks_html(body, ctx))

    if name in ('compare', 'contrast'):
        cols, cur = [[]], 0
        for line in body:
            if line.strip() == '+++':
                cols.append([])
                cur += 1
            else:
                cols[cur].append(line)
        if len(cols) != 2:
            ctx.warn(':::%s needs exactly two columns separated by a line with +++' % name)
        heads = [h.strip() for h in args.split('|')] if args else []
        if name == 'contrast':
            heads = (heads + ['Common mistake', 'Correct reasoning'])[:2] if len(heads) < 2 else heads[:2]
            klass = ['bad', 'good']
            icons = [icon('bad'), icon('good')]
        else:
            heads = (heads + ['', ''])[:2]
            klass = ['a', 'b']
            icons = ['', '']
        parts = []
        for k, col in enumerate(cols[:2]):
            h = '<div class="cmp-h">%s%s</div>' % (icons[k], inline(heads[k], ctx)) if heads[k] else ''
            parts.append('<div class="%s">%s%s</div>' % (klass[k], h, blocks_html(col, ctx)))
        return '<div class="compare wide">%s</div>' % ''.join(parts)

    if name == 'steps':
        ctx.stats['steps'] += 1
        items, cur = [], None
        for line in body:
            m = re.match(r'^\s*\d{1,3}[.)]\s+(.*)$', line)
            if m and (len(line) - len(line.lstrip())) < 2:
                cur = [m.group(1)]
                items.append(cur)
            elif cur is not None:
                cur.append(line.strip() if line.strip() else '')
            elif line.strip():
                ctx.warn(':::steps body must be a numbered list (1. 2. 3.)')
        lis = []
        for it in items:
            why = [x for x in it if re.match(r'^(Why|Because)\s*:', x, re.I)]
            main = [x for x in it if x not in why]
            w = ''.join('<span class="why">%s</span>' % inline(re.sub(r'^(Why|Because)\s*:\s*', 'Why: ', x, flags=re.I), ctx) for x in why)
            text = ''.join(parse_blocks(main, ctx, nested=True)) if any(is_block_start(x) for x in main[1:]) or '' in main \
                else inline(' '.join(x for x in main if x), ctx)
            lis.append('<li>%s%s</li>' % (text, w))
        title = inline(args, ctx) if args else 'Step by step'
        return ('<div class="stepper wide"><div class="stepper-h">%s<span>%s</span><span class="count"></span></div>'
                '<ol class="steps">%s</ol><div class="stepper-ctl"><button type="button" class="btn-s" data-act="prev">Back</button>'
                '<button type="button" class="btn-s primary" data-act="next">Next step</button>'
                '<button type="button" class="btn-s" data-act="all">Show all steps</button></div></div>') % (icon('steps'), title, ''.join(lis))

    if name in ('check', 'quiz'):
        return render_checks(name, args, body, ctx)

    if name in ('cards', 'glossary'):
        pairs = []
        for line in body:
            if '::' in line:
                a, b = line.split('::', 1)
                pairs.append((re.sub(r'^\s*[-*]\s+', '', a).strip(), b.strip()))
            elif line.strip() and pairs:
                pairs[-1] = (pairs[-1][0], pairs[-1][1] + ' ' + line.strip())
        if not pairs:
            ctx.warn(':::%s needs lines like "term :: meaning"' % name)
        if name == 'glossary':
            return '<dl class="gloss">%s</dl>' % ''.join('<dt>%s</dt><dd>%s</dd>' % (inline(a, ctx), inline(b, ctx)) for a, b in pairs)
        ctx.stats['cards'] += len(pairs)
        head = '<div class="checks-h">%s<span>%s</span></div>' % (icon('cards'), inline(args, ctx) if args else 'Flashcards: tap to flip')
        cards = ''.join('<button type="button" class="card" aria-expanded="false"><span class="front">%s</span>'
                        '<span class="back">%s</span><span class="hint">Tap to reveal</span></button>' % (inline(a, ctx), inline(b, ctx))
                        for a, b in pairs)
        return '<div class="wide">%s<div class="cards">%s</div></div>' % (head, cards)

    if name == 'panels':
        parts = split_parts(body, r'^\+\+\+\s*$')
        if not 2 <= len(parts) <= 5:
            ctx.warn(':::panels is for 2-5 parallel peers separated by +++ lines (got %d)' % len(parts))
        head = '<p class="chain-h">%s</p>' % inline(args, ctx) if args else ''
        return '%s<div class="panels wide">%s</div>' % (head, ''.join('<div class="panel">%s</div>' % blocks_html(c, ctx) for _, c in parts))

    if name == 'tabs':
        parts = split_parts(body, r'^\+\+\+\s*(.*)$')
        if len(parts) < 2:
            ctx.warn(':::tabs needs at least two views, each starting with "+++ Label"')
        panes = []
        for k, (label, c) in enumerate(parts):
            label = label or 'View %d' % (k + 1)
            panes.append('<section class="vtab" data-label="%s"><h5 class="vtab-l">%s</h5>%s</section>' % (
                esc_attr(html.unescape(strip_tags(inline(label, ctx)))), inline(label, ctx), blocks_html(c, ctx)))
        title = inline(args, ctx) if args else 'Views'
        return '<div class="vtabs wide"><div class="vtabs-h"><span>%s</span><div class="vtabs-btns" role="tablist"></div></div>%s</div>' % (title, ''.join(panes))

    if name == 'chain':
        items = []
        for line in body:
            s = re.sub(r'^\s*(?:[-*]|\d+[.)])\s+', '', line).strip()
            if not s:
                continue
            a, b = (s.split('::', 1) + [''])[:2]
            items.append('<li><b>%s</b>%s</li>' % (inline(a.strip(), ctx), inline(b.strip(), ctx)))
        head = '<p class="chain-h">%s</p>' % inline(args, ctx) if args else ''
        return '%s<ol class="chain wide keep">%s</ol>' % (head, ''.join(items))

    if name == 'tagline':
        text = args or ' '.join(x.strip() for x in body if x.strip())
        return '<p class="tagline">%s</p>' % inline(text, ctx)

    if name == 'figure':
        ctx.figs += 1
        ctx.stats['figures'] += 1
        text = '\n'.join(body).strip()
        if text.startswith('<'):
            inner = text
        else:
            inner = blocks_html(body, ctx)
        if not args:
            ctx.warn('figure %d has no caption: state the one claim the figure proves' % ctx.figs)
        fid = ctx.uid('fig-%d' % ctx.figs)
        cap = '<figcaption><span class="fl">Figure %d.</span>%s</figcaption>' % (ctx.figs, inline(args, ctx)) if args else ''
        return '<figure class="fig wide keep" id="%s"><div class="fig-body">%s</div>%s</figure>' % (fid, inner, cap)

    ctx.warn('unknown directive :::%s (rendered as a note)' % name)
    return '<aside class="callout c-note"><div class="callout-h">%s<span>%s</span></div><div class="callout-b">%s</div></aside>' % (
        icon('note'), esc(name.title()), blocks_html(body, ctx))


def render_translation(args, body, ctx):
    ctx.tr_used = True
    if not any(x.strip() for x in body):
        ctx.warn(':::tr is empty')
    lang = ctx.tr_lang or 'und'
    label = inline(args, ctx) if args else esc(ctx.tr_label or lang)
    return '<div class="tr-block" lang="%s"><p class="tr-l">%s</p>%s</div>' % (esc_attr(lang), label, blocks_html(body, ctx))


def split_parts(body, sep_re):
    """Split directive body on separator lines; returns [(label, lines)]."""
    parts, label, cur = [], None, []
    for line in body:
        m = re.match(sep_re, line.strip())
        if m:
            if cur or label is not None:
                parts.append((label, cur))
            label, cur = (m.group(1).strip() if m.groups() else ''), []
        else:
            cur.append(line)
    if cur or label is not None:
        parts.append((label, cur))
    return [(l, c) for l, c in parts if l or any(x.strip() for x in c)]


def render_formula_body(body, ctx):
    out, parts, rest = [], [], []
    part_re = re.compile(r'^\s*[-*]\s+(\$[^$]+\$|\\\(.+?\\\)|`[^`]+`|[^\s:]{1,24})\s*(?::|—|–|=>|->)\s+(.+)$')

    def flush_rest():
        if rest:
            out.append(blocks_html(rest[:], ctx))
            del rest[:]

    def flush_parts():
        if parts:
            out.append('<ul class="formula-parts">%s</ul>' % ''.join(
                '<li><span class="sym">%s</span><span>%s</span></li>' % (inline(a, ctx), inline(b, ctx)) for a, b in parts))
            del parts[:]
    for line in body:
        m = part_re.match(line)
        r = re.match(r'^\s*(Read aloud|In words|Say it)\s*:\s*(.+)$', line, re.I)
        if m:
            flush_rest()
            parts.append((m.group(1), m.group(2)))
        elif r:
            flush_rest()
            flush_parts()
            out.append('<p class="readaloud">In words: %s</p>' % inline(r.group(2), ctx))
        else:
            flush_parts()
            rest.append(line)
    flush_rest()
    flush_parts()
    return ''.join(out)


def render_checks(name, args, body, ctx):
    qs, cur, field = [], None, None
    for line in body:
        mq = re.match(r'^\s*Q\s*[:.]\s*(.*)$', line)
        ma = re.match(r'^\s*A\s*[:.]\s*(.*)$', line)
        mw = re.match(r'^\s*(Why|Explanation)\s*:\s*(.*)$', line, re.I)
        mo = re.match(r'^\s*[-*]\s+\[( |x|X)\]\s+(.*)$', line)
        if mq:
            cur = {'q': [mq.group(1)], 'a': [], 'opts': [], 'why': []}
            qs.append(cur)
            field = 'q'
        elif cur is None:
            if line.strip():
                ctx.warn(':::%s: start each question with "Q:"' % name)
        elif ma:
            cur['a'].append(ma.group(1))
            field = 'a'
        elif mw:
            cur['why'].append(mw.group(2))
            field = 'why'
        elif mo and name == 'quiz':
            cur['opts'].append((mo.group(1).lower() == 'x', mo.group(2)))
            field = 'opts'
        else:
            if field == 'opts':
                field = 'why'
            cur[field if field in ('q', 'a', 'why') else 'q'].append(line)
    blocks = []
    for k, q in enumerate(qs):
        ctx.qn[ctx.cur] = ctx.qn.get(ctx.cur, 0) + 1
        qid = '%s-q%d' % (ctx.cur, ctx.qn[ctx.cur])
        ctx.ids.add(qid)
        qtext = inline(' '.join(x.strip() for x in q['q'] if x.strip()), ctx)
        rate = ('<div class="rate" role="group" aria-label="How did you do?"><span class="lbl">How did it go?</span>'
                '<button type="button" data-r="got" aria-pressed="false">Got it</button>'
                '<button type="button" data-r="shaky" aria-pressed="false">Shaky</button>'
                '<button type="button" data-r="missed" aria-pressed="false">Missed</button></div>')
        if name == 'quiz':
            ctx.stats['quizzes'] += 1
            if not q['opts']:
                ctx.warn('quiz question %s has no options ("- [ ] wrong", "- [x] right")' % qid)
            if sum(1 for r, _ in q['opts'] if r) != 1:
                ctx.warn('quiz question %s must have exactly one [x] correct option' % qid)
            letters = 'ABCDEFGH'
            opts = ''.join('<li><button type="button"%s><span class="k">%s</span><span>%s</span></button></li>' % (
                ' data-right' if r else '', letters[i % 8], inline(t, ctx)) for i, (r, t) in enumerate(q['opts']))
            right = [letters[i % 8] for i, (r, _) in enumerate(q['opts']) if r]
            why = blocks_html(q['why'], ctx) if q['why'] else ''
            if not q['why']:
                ctx.warn('quiz question %s has no "Why:" explanation' % qid)
            blocks.append(('<div class="check quiz" id="%s" data-qid="%s"><p class="q">%s</p><ul class="opts">%s</ul>'
                           '<p class="verdict" aria-live="polite"></p><details><summary>Answer and why</summary><div>'
                           '<p><strong>Answer: %s.</strong></p>%s</div></details></div>') % (qid, qid, qtext, opts, ', '.join(right), why))
        else:
            ctx.stats['checks'] += 1
            if not any(x.strip() for x in q['a']):
                ctx.warn('self-check %s has no answer ("A:")' % qid)
            ans = blocks_html(q['a'] + ([''] + q['why'] if q['why'] else []), ctx)
            blocks.append('<div class="check" id="%s" data-qid="%s"><p class="q">%s</p><details><summary>Show answer</summary><div>%s</div></details>%s</div>' % (
                qid, qid, qtext, ans, rate))
    title = inline(args, ctx) if args else ('Quick quiz' if name == 'quiz' else 'Check yourself')
    score = '<span class="score" aria-live="polite">Score: 0 / %d</span>' % len(qs) if name == 'quiz' and qs else ''
    return '<div class="checks"><div class="checks-h">%s<span>%s</span>%s</div>%s</div>' % (icon('check'), title, score, ''.join(blocks))


# ---------------------------------------------------------------- document
def assemble(blocks):
    """Wrap chapters and sections; count teaching words per section (prose, callouts, checks; not code/SVG)."""
    html_out, open_sec, open_ch = [], False, False
    sec_words, current = {}, None
    for kind, val in blocks:
        if kind == 'head':
            h = val
            cls = (' ' + ' '.join(h['classes'])) if h['classes'] else ''
            nh = '<span class="num">%s</span>' % h['num'] if h['num'] else ''
            if h['lvl'] <= 2 and open_sec:
                html_out.append('</section>')
                open_sec = False
            if h['lvl'] == 1:
                if open_ch:
                    html_out.append('</section>')
                tag = '<p class="chapter-tag keep"><span>%s</span></p>' % h['tag'] if h.get('tag') else ''
                html_out.append('<section class="chapter%s" id="%s">%s<h2>%s%s</h2>' % (cls, h['id'], tag, nh, h['html']))
                open_ch = True
            elif h['lvl'] == 2:
                html_out.append('<section class="sec%s" id="%s" data-sec="%s"><h3>%s%s</h3>' % (cls, h['id'], h['num'], nh, h['html']))
                open_sec = True
            else:
                tag = 'h4' if h['lvl'] == 3 else 'h5'
                html_out.append('<%s id="%s">%s</%s>' % (tag, h['id'], h['html'], tag))
                continue
            current = h['id']
            sec_words.setdefault(current, 0)
            continue
        html_out.append(val)
        if current is not None and kind not in ('raw', 'code', 'mermaid', 'math', 'tr'):
            sec_words[current] = sec_words.get(current, 0) + word_count(val)
    if open_sec:
        html_out.append('</section>')
    if open_ch:
        html_out.append('</section>')
    return '\n'.join(html_out), sec_words


def render_toc(ctx, has_sources):
    chapters = []
    for lvl, sid, num, th in ctx.toc:
        if lvl == 1 or not chapters:
            chapters.append([(lvl, sid, num, th), []])
            if lvl == 2:
                chapters[-1][0] = None
                chapters[-1][1].append((sid, num, th))
        else:
            chapters[-1][1].append((sid, num, th))

    def a(sid, num, th):
        n = '<span class="num">%s</span>' % num if num else ''
        return '<a href="#%s">%s%s</a>' % (sid, n, strip_tags(th).strip())
    out = ['<ol>']
    for head, kids in chapters:
        sub = ''
        if kids:
            sub = '<ol>%s</ol>' % ''.join('<li class="lvl2">%s</li>' % a(*k) for k in kids)
        if head:
            out.append('<li>%s%s</li>' % (a(head[1], head[2], head[3]), sub))
        else:
            out.append('<li>%s</li>' % sub)
    if has_sources:
        out.append('<li><a href="#sources">Sources</a></li>')
    out.append('</ol>')
    return ''.join(out)


def read_front_matter(text):
    meta = {}
    if text.startswith('---'):
        end = text.find('\n---', 3)
        if end != -1:
            for line in text[3:end].splitlines():
                if ':' in line:
                    k, v = line.split(':', 1)
                    meta[k.strip()] = v.strip().strip('"\'')
            text = text[end + 4:]
    return meta, text


def load_project(path):
    meta, files = {}, []
    if os.path.isdir(path):
        mf = os.path.join(path, 'study.json')
        if os.path.exists(mf):
            with open(mf, encoding='utf-8') as f:
                meta = json.load(f)
        cdir = os.path.join(path, 'content')
        if os.path.isdir(cdir):
            files = sorted(os.path.join(cdir, x) for x in os.listdir(cdir) if x.lower().endswith('.md'))
        elif os.path.exists(os.path.join(path, 'guide.md')):
            files = [os.path.join(path, 'guide.md')]
        root = path
    else:
        files = [path]
        root = os.path.dirname(os.path.abspath(path))
    texts = []
    for fp in files:
        with open(fp, encoding='utf-8') as f:
            t = f.read()
        fm, t = read_front_matter(t)
        for k, v in fm.items():
            meta.setdefault(k, v)
        texts.append((fp, t))
    return meta, texts, root


def load_sources(root, meta):
    p = meta.get('sources') or os.path.join('source', 'manifest.json')
    p = p if os.path.isabs(p) else os.path.join(root, p)
    if not os.path.exists(p):
        return {}, []
    with open(p, encoding='utf-8') as f:
        man = json.load(f)
    labels, docs = {}, []
    for d in man.get('docs', []):
        labels[d['id']] = d.get('file', d['id'])
        docs.append(d)
    return labels, docs


def build(path, out=None, offline=False, quiet=False):
    meta, texts, root = load_project(path)
    if not texts:
        sys.exit('No content found. Put chapter files in %s/content/*.md (or pass a .md file).' % path)
    labels, docs = load_sources(root, meta)
    ctx = Ctx(labels)
    ctx.numbered = str(meta.get('numbered', 'true')).lower() not in ('false', 'no', '0')
    ctx.ids.update({'content', 'toc', 'drawer', 'sources', 'progress', 'reviewlist', 'chtabs', 'langseg'})
    lang1 = str(meta.get('language', 'en'))
    ctx.tr_lang = str(meta.get('second_language', '') or '')
    ctx.tr_label = meta.get('second_language_label') or LANG_LABELS.get(ctx.tr_lang.lower(), ctx.tr_lang)
    blocks = []
    for fp, t in texts:
        ctx.file = os.path.basename(fp)
        if re.search(r'\[PAUSED', t):
            ctx.warn('contains a [PAUSED ...] marker: finish the remaining sections before building the final guide')
        blocks.extend(parse_blocks(t.replace('\r\n', '\n').split('\n'), ctx))
    ctx.file = ''
    body, sec_words = assemble(blocks)

    title = meta.get('title') or (ctx.sections[0]['title'] if ctx.sections else 'Study guide')
    with open(SHELL, encoding='utf-8') as f:
        shell = f.read()
    toc = render_toc(ctx, bool(docs))

    words = word_count(body)
    minutes = max(1, round(words / 220.0))
    meta_items = []
    for k in ('subject', 'level'):
        if meta.get(k):
            meta_items.append('<li>%s</li>' % esc(str(meta[k])))
    meta_items.append('<li>%d chapters, %d sections</li>' % (sum(1 for s in ctx.sections if s['level'] == 1),
                                                             sum(1 for s in ctx.sections if s['level'] == 2)))
    meta_items.append('<li>about %d min of reading</li>' % minutes)
    if ctx.stats['checks'] + ctx.stats['quizzes']:
        meta_items.append('<li>%d self-checks</li>' % (ctx.stats['checks'] + ctx.stats['quizzes']))
    if docs:
        meta_items.append('<li>%d source file%s</li>' % (len(docs), '' if len(docs) == 1 else 's'))

    src_html = ''
    if docs:
        rows = ''.join('<li><span class="src">%s</span> %s%s</li>' % (
            esc(d['id']), esc(d.get('file', '')), (' (%s pages)' % d['pages_total']) if d.get('pages_total') else '') for d in docs)
        src_html = '<section class="chapter" id="sources"><h2>Sources</h2><p>Every chip like <span class="src">S1 p.4</span> points to a page of these files. Text marked <em>Beyond the source</em> was added to explain, and is not in the original material.</p><ul class="sources">%s</ul></section>' % rows

    head_extra = []
    if ctx.math and not offline:
        head_extra.append(KATEX)
    if ctx.mermaid and not offline:
        head_extra.append(MERMAID)
    palette = meta.get('palette', 'paper')
    web_fonts = meta.get('web_fonts', palette == 'sketch')
    if str(web_fonts).lower() in ('true', '1', 'yes') and not offline:
        head_extra.insert(0, WEB_FONTS)
    lang_seg = ''
    if ctx.tr_used:
        if not ctx.tr_lang:
            ctx.warn('the guide uses :::tr but study.json has no "second_language" (e.g. "bn")')
        l1 = meta.get('language_label') or LANG_LABELS.get(lang1.lower(), lang1)
        lang_seg = ('<div class="seg" id="langSeg" role="group" aria-label="Language">'
                    '<button type="button" data-lang="both" aria-pressed="true">Both</button>'
                    '<button type="button" data-lang="primary" aria-pressed="false">%s</button>'
                    '<button type="button" data-lang="second" aria-pressed="false" lang="%s">%s</button></div>') % (
            esc(l1), esc_attr(ctx.tr_lang), esc(ctx.tr_label))
    tabs_on = str(meta.get('chapter_tabs', 'false')).lower() in ('true', '1', 'yes')
    howto = meta.get('howto') or ('Read straight through, or switch to Skim for the skeleton and Full to open every deep dive. '
                                  'Answer each self-check before you reveal it, then rate yourself; anything you mark Shaky or Missed '
                                  'collects in the Review list. Print keeps everything expanded.')
    key = 'sg-' + slugify(title)[:40]
    sub = '<p class="sub">%s</p>' % inline(meta['subtitle'], ctx) if meta.get('subtitle') else ''
    footer = meta.get('footer') or ('Built %s.' % datetime.date.today().isoformat())
    if palette not in ('paper', 'slate', 'ink', 'sketch'):
        ctx.warn('unknown palette "%s"; use paper, slate, ink or sketch' % palette)
        palette = 'paper'
    fill = {
        '{{LANG}}': esc_attr(str(meta.get('language', 'en'))),
        '{{PALETTE}}': palette,
        '{{TITLE}}': esc(title),
        '{{STORAGE_KEY}}': key,
        '{{HEAD_EXTRA}}': '\n'.join(head_extra),
        '{{TOC}}': toc,
        '{{LANG_SEG}}': lang_seg,
        '{{PAGE_ATTRS}}': ' data-chtabs' if tabs_on else '',
        '{{SUBTITLE}}': sub,
        '{{META}}': ''.join(meta_items),
        '{{HOWTO}}': esc(howto),
        '{{CONTENT}}': body,
        '{{SOURCES}}': src_html,
        '{{FOOTER}}': inline(footer, ctx),
    }
    # single pass over the shell only, so text inside the content is never re-scanned for placeholders
    page = re.sub(r'\{\{[A-Z_]+\}\}', lambda m: fill.get(m.group(0), m.group(0)), shell)

    if not out:
        dist = os.path.join(root, 'dist')
        os.makedirs(dist, exist_ok=True)
        out = os.path.join(dist, slugify(title) + '.html')
    else:
        d = os.path.dirname(os.path.abspath(out))
        os.makedirs(d, exist_ok=True)
    tmp = out + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)
    os.replace(tmp, out)

    report = {
        'output': os.path.abspath(out), 'title': title, 'bytes': len(page.encode('utf-8')), 'words': words,
        'minutes': minutes, 'depth': meta.get('depth', 'standard'), 'sections': ctx.sections, 'section_words': sec_words,
        'citations': [{'section': s, 'text': t} for s, t in ctx.cites], 'stats': ctx.stats,
        'uses_math': ctx.math, 'uses_mermaid': ctx.mermaid, 'offline': offline, 'warnings': ctx.warnings,
        'content_files': [os.path.basename(fp) for fp, _ in texts],
    }
    with open(os.path.splitext(out)[0] + '.report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    if not quiet:
        print('Built %s' % out)
        print('  %d words (~%d min), %d chapters, %d sections, %d self-checks, %d quiz items, %d figures, %d source citations, %.0f KB' % (
            words, minutes, sum(1 for s in ctx.sections if s['level'] == 1), sum(1 for s in ctx.sections if s['level'] == 2),
            ctx.stats['checks'], ctx.stats['quizzes'], ctx.stats['figures'], len(ctx.cites), len(page.encode('utf-8')) / 1024.0))
        if ctx.math and offline:
            print('  note: --offline: math shows as TeX source (no KaTeX)')
        for w in ctx.warnings:
            print('  WARN %s' % w)
        print('Next: python %s %s' % (os.path.join(os.path.dirname(sys.argv[0]) or '.', 'check_guide.py'), path))
    return out, report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('path', help='project folder (study.json + content/*.md) or a single .md file')
    ap.add_argument('-o', '--out', help='output .html path (default: PROJECT/dist/<title>.html)')
    ap.add_argument('--offline', action='store_true', help='never reference a CDN (math stays as TeX, Mermaid as source)')
    a = ap.parse_args()
    build(a.path, a.out, a.offline)


if __name__ == '__main__':
    main()
