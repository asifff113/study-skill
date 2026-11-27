#!/usr/bin/env python3
"""Extract study sources into small per-page files plus a coverage manifest.

  python extract_source.py lecture1.pdf lecture2.pptx notes.docx -o PROJECT/source
  python extract_source.py path/to/folder -o PROJECT/source

Writes, per source (ids S1, S2, ... in the order given):
  source/S1/p001.md ...        one small file per page or slide, so no single read is huge
  source/S1/img/p012.png       renders of pages whose meaning lives in figures, tables or
                               scans (PDF only, needs PyMuPDF). LOOK at these: text
                               extraction misses what is drawn.
  source/manifest.json         pages, word counts, outline, emphasised terms, numbers,
                               figure pages and suggested chunks. check_guide.py uses it to
                               prove the guide covers the material.

PDF: PyMuPDF (pip install pymupdf) is best: text, bold terms, outline, page renders.
     Falls back to pypdf (pip install pypdf): text only.
PPTX / DOCX / TXT / MD: standard library only.
Scanned PDF with no text layer: pages are flagged needs_visual; read the renders, or
OCR them first (for example: ocrmypdf in.pdf out.pdf).
"""
import argparse
import json
import os
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

NUM_RE = re.compile(r'(?<![\w.])(-?\d{1,3}(?:[,\s]\d{3})+(?:\.\d+)?|-?\d+(?:\.\d+)?)\s*(%|‰|°C|°|[kMGTmµn]?(?:m|g|s|Hz|W|J|N|V|A|Pa|L|B|b|bit|bytes?)\b)?')
SUPPORTED = ('.pdf', '.pptx', '.docx', '.txt', '.md', '.markdown')


def words(t):
    return len(re.findall(r"[\w'’-]+", t, flags=re.U))


def numbers_in(text, page):
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s or re.fullmatch(r'[\d\s./-]+', s):  # bare page numbers, dates in footers
            continue
        for m in NUM_RE.finditer(s):
            tok = m.group(0).strip()
            core = m.group(1)
            if len(core.replace(',', '').replace('.', '').lstrip('-')) < 2 and not m.group(2):
                continue  # single digits are usually list numbers
            if re.fullmatch(r'(19|20)\d\d', core) and not m.group(2):
                continue  # years are rarely what an exam tests on their own
            out.append({'page': page, 'value': tok, 'context': s[:110]})
    return out


# ------------------------------------------------------------------ PDF
def extract_pdf(path, outdir, dpi, max_images):
    try:
        import fitz  # PyMuPDF
    except ImportError:
        fitz = None
    pages, outline, emph = [], [], {}
    if fitz:
        doc = fitz.open(path)
        try:
            outline = [{'level': l, 'title': t.strip(), 'page': p} for l, t, p in doc.get_toc(simple=True)]
        except Exception:
            outline = []
        rendered = 0
        for i, page in enumerate(doc, 1):
            text = page.get_text('text') or ''
            bold = []
            try:
                d = page.get_text('dict')
                for b in d.get('blocks', []):
                    for ln in b.get('lines', []):
                        for sp in ln.get('spans', []):
                            st = sp.get('text', '').strip()
                            if (sp.get('flags', 0) & 16 or 'bold' in sp.get('font', '').lower()) and 3 <= len(st) <= 60 \
                                    and re.search(r'[A-Za-zÀ-ɏЀ-ӿ一-鿿]', st):
                                bold.append(st.strip(' :;,.'))
            except Exception:
                pass
            n_img = len(page.get_images(full=True))
            try:
                n_draw = len(page.get_drawings())
            except Exception:
                n_draw = 0
            w = words(text)
            needs_visual = n_img > 0 or n_draw > 25 or w < 25
            rec = {'n': i, 'words': w, 'images': n_img, 'drawings': n_draw, 'needs_visual': bool(needs_visual and (w > 0 or n_img or n_draw)),
                   'empty': w == 0 and n_img == 0 and n_draw == 0, 'emph': sorted(set(bold))[:40]}
            if needs_visual and dpi and rendered < max_images and not rec['empty']:
                os.makedirs(os.path.join(outdir, 'img'), exist_ok=True)
                png = os.path.join(outdir, 'img', 'p%03d.png' % i)
                page.get_pixmap(dpi=dpi).save(png)
                rec['render'] = os.path.relpath(png, os.path.dirname(outdir)).replace(os.sep, '/')
                rendered += 1
            for t in bold:
                emph.setdefault(t, i)
            pages.append((rec, text))
        engine = 'pymupdf'
    else:
        try:
            from pypdf import PdfReader
        except ImportError:
            sys.exit('PDF needs PyMuPDF (best) or pypdf:  pip install pymupdf   (or: pip install pypdf)')
        r = PdfReader(path)
        for i, page in enumerate(r.pages, 1):
            text = page.extract_text() or ''
            try:
                n_img = len(page.images)
            except Exception:
                n_img = 0
            w = words(text)
            rec = {'n': i, 'words': w, 'images': n_img, 'needs_visual': n_img > 0 or w < 25, 'empty': w == 0 and n_img == 0, 'emph': []}
            pages.append((rec, text))
        try:
            def walk(items, level=1):
                for it in items:
                    if isinstance(it, list):
                        walk(it, level + 1)
                    else:
                        try:
                            outline.append({'level': level, 'title': it.title, 'page': r.get_destination_page_number(it) + 1})
                        except Exception:
                            pass
            walk(r.outline)
        except Exception:
            pass
        engine = 'pypdf'
    return pages, outline, emph, engine


# ------------------------------------------------------------------ PPTX / DOCX
NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}


def extract_pptx(path):
    z = zipfile.ZipFile(path)
    names = z.namelist()
    slides = sorted((n for n in names if re.match(r'ppt/slides/slide\d+\.xml$', n)), key=lambda n: int(re.findall(r'\d+', n)[-1]))
    pages, emph = [], {}
    for i, sn in enumerate(slides, 1):
        root = ET.fromstring(z.read(sn))
        paras, bold = [], []
        for p in root.iter('{%s}p' % NS['a']):
            runs = []
            for r in p.iter('{%s}r' % NS['a']):
                t = ''.join(x.text or '' for x in r.iter('{%s}t' % NS['a']))
                rpr = r.find('{%s}rPr' % NS['a'])
                if rpr is not None and rpr.get('b') == '1' and 3 <= len(t.strip()) <= 60:
                    bold.append(t.strip(' :;,.'))
                runs.append(t)
            line = ''.join(runs).strip()
            if line:
                paras.append(line)
        notes = ''
        num = re.findall(r'\d+', sn)[-1]
        nn = 'ppt/notesSlides/notesSlide%s.xml' % num
        rel = 'ppt/slides/_rels/slide%s.xml.rels' % num
        n_img = 0
        if rel in names:
            n_img = len(re.findall(rb'relationships/image', z.read(rel)))
        if nn in names:
            nr = ET.fromstring(z.read(nn))
            nt = [x.text for x in nr.iter('{%s}t' % NS['a']) if x.text and not re.fullmatch(r'\d+', x.text.strip())]
            notes = ' '.join(nt).strip()
        text = '\n'.join(paras) + (('\n\n[Speaker notes] ' + notes) if notes else '')
        w = words(text)
        for t in bold:
            emph.setdefault(t, i)
        pages.append(({'n': i, 'words': w, 'images': n_img, 'needs_visual': n_img > 0 or w < 12, 'empty': w == 0 and n_img == 0,
                       'emph': sorted(set(bold))[:40]}, text))
    return pages, [], emph, 'pptx-xml'


def extract_docx(path):
    z = zipfile.ZipFile(path)
    root = ET.fromstring(z.read('word/document.xml'))
    body = root.find('{%s}body' % NS['w'])
    parts, cur, outline, emph = [], {'title': 'Start', 'lines': [], 'bold': []}, [], {}
    for p in body.iter('{%s}p' % NS['w']):
        style = p.find('.//{%s}pStyle' % NS['w'])
        sval = style.get('{%s}val' % NS['w']) if style is not None else ''
        texts, bold = [], []
        for r in p.iter('{%s}r' % NS['w']):
            t = ''.join(x.text or '' for x in r.iter('{%s}t' % NS['w']))
            if r.find('.//{%s}b' % NS['w']) is not None and 3 <= len(t.strip()) <= 60:
                bold.append(t.strip(' :;,.'))
            texts.append(t)
        line = ''.join(texts).strip()
        m = re.match(r'(?i)heading\s*([12])$', sval) or re.match(r'(?i)^(?:titre|überschrift)?\s*([12])$', sval)
        if m and line:
            if cur['lines']:
                parts.append(cur)
            cur = {'title': line, 'lines': ['# ' + line], 'bold': []}
            outline.append({'level': int(m.group(1)), 'title': line, 'page': len(parts) + 1})
            continue
        if line:
            cur['lines'].append(line)
            cur['bold'].extend(bold)
    if cur['lines']:
        parts.append(cur)
    pages = []
    for i, pt in enumerate(parts, 1):
        text = '\n'.join(pt['lines'])
        for t in pt['bold']:
            emph.setdefault(t, i)
        pages.append(({'n': i, 'words': words(text), 'images': 0, 'needs_visual': False, 'empty': not text.strip(),
                       'emph': sorted(set(pt['bold']))[:40], 'part': pt['title']}, text))
    n_img = len([n for n in z.namelist() if n.startswith('word/media/')])
    return pages, outline, emph, 'docx-xml (%d embedded images: open the file to see them)' % n_img


def extract_text(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        raw = f.read()
    chunks, outline = [], []
    if path.lower().endswith(('.md', '.markdown')) and re.search(r'^#{1,2} ', raw, re.M):
        cur = []
        for line in raw.splitlines():
            if re.match(r'^#{1,2} ', line) and cur:
                chunks.append('\n'.join(cur))
                cur = []
            if re.match(r'^#{1,2} ', line):
                outline.append({'level': len(line) - len(line.lstrip('#')), 'title': line.lstrip('# ').strip(), 'page': len(chunks) + 1})
            cur.append(line)
        if cur:
            chunks.append('\n'.join(cur))
    else:
        paras = re.split(r'\n\s*\n|\f', raw)
        cur = ''
        for p in paras:
            if len(cur) + len(p) > 3500 and cur:
                chunks.append(cur)
                cur = ''
            cur += p + '\n\n'
        if cur.strip():
            chunks.append(cur)
    emph = {}
    pages = []
    for i, c in enumerate(chunks, 1):
        bold = [b.strip(' :;,.') for b in re.findall(r'\*\*([^*\n]{3,60})\*\*', c)]
        for t in bold:
            emph.setdefault(t, i)
        pages.append(({'n': i, 'words': words(c), 'images': 0, 'needs_visual': False, 'empty': not c.strip(), 'emph': sorted(set(bold))[:40]}, c))
    return pages, outline, emph, 'text'


# ------------------------------------------------------------------ main
def chunks_from(outline, total):
    tops = [o for o in outline if o['level'] == 1 and o.get('page', 0) >= 1]
    if len(tops) < 2:
        tops = [o for o in outline if o['level'] <= 2 and o.get('page', 0) >= 1]
    out = []
    for k, o in enumerate(tops):
        end = (tops[k + 1]['page'] - 1) if k + 1 < len(tops) else total
        if end >= o['page']:
            out.append({'title': o['title'], 'start': o['page'], 'end': end})
    return out


def relpath(path, start):
    try:
        return os.path.relpath(path, start).replace(os.sep, '/')
    except ValueError:  # different drive on Windows
        return os.path.basename(path)


def collect(inputs):
    files = []
    for p in inputs:
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                if name.lower().endswith(SUPPORTED) and not name.startswith('~$'):
                    files.append(os.path.join(p, name))
        elif os.path.exists(p):
            files.append(p)
        else:
            print('skip (not found): %s' % p)
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('inputs', nargs='+', help='files or folders (pdf, pptx, docx, txt, md)')
    ap.add_argument('-o', '--out', required=True, help='output folder, usually PROJECT/source')
    ap.add_argument('--dpi', type=int, default=110, help='render DPI for figure pages (0 = no renders)')
    ap.add_argument('--max-images', type=int, default=400, help='cap on page renders per file')
    a = ap.parse_args()

    files = collect(a.inputs)
    if not files:
        sys.exit('No supported files found (%s).' % ', '.join(SUPPORTED))
    os.makedirs(a.out, exist_ok=True)
    manifest = {'version': 1, 'docs': []}
    for k, path in enumerate(files, 1):
        sid = 'S%d' % k
        ddir = os.path.join(a.out, sid)
        os.makedirs(ddir, exist_ok=True)
        ext = os.path.splitext(path)[1].lower()
        if ext == '.pdf':
            pages, outline, emph, engine = extract_pdf(path, ddir, a.dpi, a.max_images)
        elif ext == '.pptx':
            pages, outline, emph, engine = extract_pptx(path)
        elif ext == '.docx':
            pages, outline, emph, engine = extract_docx(path)
        else:
            pages, outline, emph, engine = extract_text(path)
        unit = 'slide' if ext == '.pptx' else ('part' if ext in ('.docx', '.txt', '.md', '.markdown') else 'p')
        nums = []
        for rec, text in pages:
            fn = os.path.join(ddir, 'p%03d.md' % rec['n'])
            with open(fn, 'w', encoding='utf-8') as f:
                f.write('<!-- %s %s.%d of %s -->\n%s\n' % (sid, 'p', rec['n'], os.path.basename(path), text.strip()))
            rec['file'] = os.path.relpath(fn, a.out).replace(os.sep, '/')
            nums.extend(numbers_in(text, rec['n']))
        recs = [r for r, _ in pages]
        doc = {
            'id': sid, 'file': os.path.basename(path), 'path': relpath(path, a.out), 'type': ext.lstrip('.'), 'engine': engine,
            'unit': unit, 'pages_total': len(recs), 'words_total': sum(r['words'] for r in recs),
            'pages': recs, 'outline': outline, 'chunks': chunks_from(outline, len(recs)),
            'emph_terms': [{'term': t, 'page': p} for t, p in sorted(emph.items(), key=lambda x: x[1])][:600],
            'numbers': nums[:1500],
            'visual_pages': [r['n'] for r in recs if r.get('needs_visual') and not r.get('empty')],
            'empty_pages': [r['n'] for r in recs if r.get('empty')],
        }
        manifest['docs'].append(doc)
        print('%s  %-40s %4d %s(s)  %7d words  %3d figure/scan pages  %3d bold terms  [%s]' % (
            sid, doc['file'][:40], doc['pages_total'], unit, doc['words_total'], len(doc['visual_pages']), len(doc['emph_terms']), engine))
        if doc['pages_total'] and doc['words_total'] / max(1, doc['pages_total']) < 15:
            print('    almost no text layer: this looks scanned. Read the page renders, or OCR first (ocrmypdf).')
        if doc['chunks']:
            print('    suggested chapters from the outline: %d (see manifest chunks)' % len(doc['chunks']))
    with open(os.path.join(a.out, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
    print('Wrote %s' % os.path.join(a.out, 'manifest.json'))
    print('Cite pages in the guide as [[S1 p.12]] (or [[S1 p.12-14]]). Pages you deliberately leave out go in study.json "skip".')


if __name__ == '__main__':
    main()
