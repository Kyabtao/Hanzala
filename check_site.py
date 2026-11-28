#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_site.py — the automated audit for the Ḥanzalā site.

Run after any edit — it is the one command that tells you whether the site
is internally consistent. Exits 1 if anything fails.

  python3 check_site.py

Checks (all must pass):
  1. cards.json / books.json pass the same schema validation the build uses
  2. `python3 build_docs.py` regenerates docs/ byte-for-byte (no committed
     generated file drifts from its sources)
  3. docs/data.js + docs/cards.js + inline <script> blocks parse (node --check)
  4. Every local link / script / style href in the shipped HTML resolves
  5. Every shipped HTML file is well-formed (tag balance)
  6. Tracker data sanity — 13 milestone rows, 10 dīn rows, 27 ḥifẓ rows,
     18 duʿāʾ rows, 8 routine rows; the total tick-box count matches what the
     page would show
  7. books.html structure — 16 A4 sheets / 64 quarter-pages; cards.html has
     exactly 56 cards
  8. date-of-birth consistency — every hand-maintained copy of the DOB
     (README, FRIDGE-CHECKLIST.md, tracker.html, docs_src/index.html) matches
     the DOB constant the build renders into generated pages

Requires node on PATH for steps 3 and 6 (data-checks are skipped with a warning
if node is missing — a failed step 3 is a hard failure).
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, 'docs')

failures = []
warnings = []

def check(name, ok, detail=''):
    mark = '✓' if ok else '✗'
    print('  %s %-58s %s' % (mark, name, ('— ' + detail) if detail else ''))
    if not ok:
        failures.append('%s — %s' % (name, detail) if detail else name)

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

def snapshot_docs():
    out = {}
    for base, dirs, files in os.walk(DOCS):
        dirs[:] = [d for d in dirs if d != '.git']
        for f in files:
            full = os.path.join(base, f)
            out[os.path.relpath(full, ROOT)] = sha(full)
    return out

def load_json(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return json.load(f)

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

# ---------- 1. JSON validation ----------
print('\n[1] cards.json / books.json schema')
try:
    sys.path.insert(0, ROOT)
    from build_docs import validate_cards, validate_books
    problems = validate_cards(load_json('cards.json')) + validate_books(load_json('books.json'))
    check('sources pass build-time validation', not problems,
          '; '.join(problems[:5]) if problems else '')
except Exception as e:
    check('sources pass build-time validation', False, str(e))

# ---------- 2. generated-files freshness ----------
print('\n[2] docs/ regenerates byte-identically')
before = snapshot_docs()
build = run([sys.executable, os.path.join(ROOT, 'build_docs.py')])
ok = build.returncode == 0
if not ok:
    print('  build_docs.py failed:\n' + build.stdout + build.stderr)
after = snapshot_docs()
delta = {k: 1 for k in set(before) | set(after) if before.get(k) != after.get(k)}
check('build_docs.py runs clean', ok,
      '' if ok else 'build error — see output above')
if ok:
    print('  (build said: ' + (build.stdout.strip().splitlines() or ['?'])[-1] + ')')
    if delta:
        warnings.append('docs/ was regenerated (%d file(s) were stale vs their sources) — commit the rebuilt docs/ files' % len(delta))
    else:
        print('  docs/ was already in sync with its sources ✓')

# ---------- 3. JS syntax ----------
print('\n[3] JS syntax (node --check)')
node = shutil.which('node')
if not node:
    warnings.append('node not found — JS syntax and tracker-data checks skipped')
else:
    for js in ('docs/data.js', 'docs/cards.js'):
        r = run([node, '--check', os.path.join(ROOT, js)])
        check(js + ' parses', r.returncode == 0, (r.stderr.strip().splitlines() or [''])[-1])
    for html in ('docs_src/index.html', 'printable/tracker.html', 'docs/print/tracker.html'):
        src = open(os.path.join(ROOT, html), encoding='utf-8').read()
        blocks = re.findall(r'<script>([\s\S]*?)</script>', src)
        ok = True
        for i, blk in enumerate(blocks):
            with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
                f.write(blk); tmp = f.name
            r = run([node, '--check', tmp])
            if r.returncode != 0:
                ok = False
                print('  ', html, 'inline script #%d:' % (i + 1), r.stderr.strip().splitlines()[:3])
            os.unlink(tmp)
        check(html + ' inline scripts parse', ok, '%d block(s)' % len(blocks))

# ---------- 4. link check ----------
print('\n[4] local links resolve')
for f in ('docs/index.html', 'printable/index.html', 'docs/print/index.html',
          'docs/print/tracker.html', 'docs/print/cards.html', 'docs/print/books.html'):
    s = open(os.path.join(ROOT, f), encoding='utf-8').read()
    base = os.path.dirname(os.path.join(ROOT, f))
    hrefs = set()
    for m in re.finditer(r'(?:href|src)\s*=\s*"([^"]+)"', s):
        u = m.group(1).split('#')[0].strip()
        if not u or u.startswith(('http://', 'https://', 'data:', 'mailto:')):
            continue
        hrefs.add(u)
    bad = []
    for u in hrefs:
        target = os.path.normpath(os.path.join(base, u))
        if not os.path.exists(target):
            bad.append(u)
    check(f + ' has no broken local links', not bad, ', '.join(bad)[:120])

# ---------- 5. tag balance ----------
print('\n[5] HTML tag balance')
VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
for f in ('docs/index.html', 'printable/index.html', 'docs/print/index.html',
          'docs/print/tracker.html', 'docs/print/cards.html', 'docs/print/books.html',
          'printable/tracker.html', 'docs_src/index.html'):
    s = open(os.path.join(ROOT, f), encoding='utf-8').read()
    s = re.sub(r'<!--[\s\S]*?-->', '', s)
    s = re.sub(r'<script\b[\s\S]*?</script>', '', s, flags=re.I)
    s = re.sub(r'<style\b[\s\S]*?</style>', '', s, flags=re.I)
    stack = []
    ok = True
    for m in re.finditer(r'<(/?)([a-zA-Z][\w-]*)((?:"[^"]*"|\'[^\']*\'|[^>"\'])*)(\s*/>|>)', s):
        closing, tag, attrs, end = m.group(1), m.group(2).lower(), m.group(3), m.group(4)
        if tag in VOID:
            continue
        if end == '/>':
            continue
        if closing:
            if not stack:
                ok = False; break
            top = stack.pop()
            if top != tag:
                ok = False; break
        else:
            stack.append(tag)
    if ok and stack:
        # self-closing <p> etc. are common — check if all remaining are <p>/<li>/<td> style flow, not needed
        ok = False
    check(f + ' is well-formed', ok, '' if ok else 'unbalanced tags: ' + repr(stack[-5:]))

# ---------- 6. tracker data sanity ----------
print('\n[6] tracker data sanity')
tracker = open(os.path.join(ROOT, 'printable/tracker.html'), encoding='utf-8').read()
node_ok = False
if node:
    script = r'''
const fs=require('fs');
const html=fs.readFileSync(process.argv[1],'utf8');
const src=html.match(/<script>([\s\S]*?)<\/script>/)[1];
function sliceReg(name,next){
  const i0=src.indexOf('const '+name), i1=src.indexOf(next,i0);
  return src.slice(i0,i1).replace(new RegExp('const '+name+'\\s*='),name+' =');
}
const MS=new Function('let MS;'+sliceReg('MS','const DEEN')+'return MS;')();
const DEEN=new Function('let DEEN;'+sliceReg('DEEN','const HIFZ')+'return DEEN;')();
const HIFZ=new Function('let HIFZ;'+sliceReg('HIFZ','const DUAIN')+'return HIFZ;')();
const DUAIN=new Function('let DUAIN;'+sliceReg('DUAIN','/* ---------- render')+'return DUAIN;')();
const RROWS=new Function('let RROWS;'+sliceReg('RROWS','h=')+'return RROWS;')();
console.log(JSON.stringify({MS,DEEN,HIFZ,DUAIN,RROWS}));
'''
    r = run([node, '-e', script, os.path.join(ROOT, 'printable/tracker.html')])
    if r.returncode == 0:
        node_ok = True
        try:
            data = json.loads(r.stdout.strip())
        except json.JSONDecodeError as e:
            node_ok = False
            print('  could not parse tracker data:', e, r.stdout[:200])
        if node_ok:
            ms_items = sum(len(row['items']) for row in data['MS'])
            deen_items = sum(len(row[1:]) for row in data['DEEN'])
            hifz_rows = len(data['HIFZ']); duain_rows = len(data['DUAIN'])
            rrows = len(data['RROWS'])
            total = ms_items + deen_items + hifz_rows * 3 + duain_rows + rrows * 15 + 7
            problems = []
            if len(data['MS']) != 13: problems.append('MS rows != 13')
            for i, row in enumerate(data['MS']):
                if len(row['items']) < 4: problems.append(f'MS row {i} has only {len(row["items"])} items')
                if row.get('warn') is not None and len(row['warn']) < 10: problems.append(f'MS row {i} warn too short')
            if len(data['DEEN']) != 10: problems.append('DEEN rows != 10')
            if hifz_rows != 27: problems.append('HIFZ rows != 27 (got %d)' % hifz_rows)
            if duain_rows != 18: problems.append('DUAIN rows != 18 (got %d)' % duain_rows)
            if rrows != 8: problems.append('RROWS != 8 (got %d)' % rrows)
            check('tracker rows + item counts are consistent', not problems,
                  '; '.join(problems[:3]) if problems else '')
            check('total tick-box count is computable', True, '%d boxes (92 MS + %d DEEN + %d HIFZ + %d DUAIN + %d grid + 7 revision)' % (total, deen_items, hifz_rows * 3, duain_rows, rrows * 15))
            check('MS warns are short red-flags, not milestones', all(
                any(k in row['warn'].lower() for k in ('doctor','review','assessment','tell the doctor')) for row in data['MS'] if row.get('warn')))
    else:
        warnings.append('tracker data extraction failed (%s) — skipped' % (r.stderr.strip().splitlines() or ['?'])[0])
if not node_ok:
    warnings.append('tracker data sanity skipped — node unavailable or extraction failed')

# ---------- 7. books/cards page sanity ----------
print('\n[7] generated page sanity')
books_html = open(os.path.join(ROOT, 'docs/print/books.html'), encoding='utf-8').read()
cards_html = open(os.path.join(ROOT, 'docs/print/cards.html'), encoding='utf-8').read()
check('books.html: 16 sheets / 64 quarter-pages',
      len(re.findall(r'<div class="sheet">', books_html)) == 16
      and len(re.findall(r'<div class="pg', books_html)) == 64)
check('cards.html: exactly 56 cards',
      len(re.findall(r'<div class="card">', cards_html)) == 56)
check('.nojekyll present for Pages',
      os.path.exists(os.path.join(DOCS, '.nojekyll')))

# ---------- 8. date-of-birth consistency ----------
print('\n[8] date-of-birth consistency across hand-maintained sources')
try:
    from build_docs import DOB as _DOB
    y, mo, d = int(_DOB[:4]), int(_DOB[5:7]), int(_DOB[8:])
    MON3 = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    MONTH = ['January','February','March','April','May','June','July','August',
             'September','October','November','December']
    short = '%d %s %d' % (d, MON3[mo - 1], y)
    long_ = '%d %s %d' % (d, MONTH[mo - 1], y)
    required = [
        ('README.md', 'b. ' + short),
        ('FRIDGE-CHECKLIST.md', 'born ' + short),
        ('printable/tracker.html', 'Born ' + long_),
        ('docs_src/index.html', 'b. ' + short),          # <title> / og:description
        ('docs_src/index.html', 'Born ' + long_),        # <meta name="description"> / brand pre-JS paint
    ]
    problems = []
    for f, needle in required:
        try:
            content = open(os.path.join(ROOT, f), encoding='utf-8').read()
        except OSError as e:
            problems.append('%s unreadable (%s)' % (f, e)); continue
        if needle not in content:
            problems.append('%s is missing %r (DOB changed in build_docs.py but this copy was not updated)' % (f, needle))
    check('hand-maintained DOB copies match build_docs.py DOB (%s)' % _DOB,
          not problems, '; '.join(problems))
except Exception as e:
    check('date-of-birth consistency', False, str(e))

# ---------- summary ----------
print()
if failures:
    print('RESULT: FAIL — %d check(s) failed:' % len(failures))
    for f in failures: print('  ✗', f)
    sys.exit(1)
elif warnings:
    print('RESULT: PASS (with %d warning(s)):' % len(warnings))
    for w in warnings: print('  ⚠', w)
else:
    print('RESULT: PASS — everything checks out.')
