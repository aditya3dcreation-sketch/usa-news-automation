"""AUTO PHOTOS: finds, checks and downloads every real photo an episode needs, with credit lines, from free sources.

  python3 tools/autophotos.py photos.json media/            fetch every photo in the shot list that is missing
  python3 tools/autophotos.py photos.json media/ --next smoke.jpg   that pick was wrong: swap in the next candidate
  python3 tools/autophotos.py photos.json media/ --redo     fetch everything again

photos.json (the shot list, written by Claude from the script; the edit places each photo on its cue automatically):
  [ {"file": "smoke.jpg", "query": "Centralia Pennsylvania smoke", "also": ["Centralia mine fire"],
     "cue": "it has never", "caption": "Centralia today", "circle": [0.5, 0.6, 0.15, 0.12], "focus": [0.5, 0.5]} ]

Sources, tried in order, free licences only (public domain, CC0, CC BY, CC BY-SA; never NC or ND, never 'all rights reserved'):
  1. Wikimedia Commons     2. Openverse (Flickr and other CC collections)     3. Library of Congress (free-to-use items)
For each photo it writes media/<file> (max 1920 px), media/<file>.credit.txt (credit line + source page) and keeps
the other candidates in media/photos.lock.json for --next. At the end it writes media/_contact.jpg, a sheet of every
pick with its caption: Claude LOOKS at that sheet and swaps any photo that does not show what the caption says."""
import sys, os, json, re, time, ssl, io, urllib.request, urllib.parse, urllib.error

UA = 'TownsDarkSecretStudio/1.0 (free documentary video skill; photo research)'
OK = re.compile(r'(public domain|^pd|cc0|cc[- ]?by(?![- ]?nc)(?![- ]?nd)|attribution|no known restrictions|no known copyright)', re.I)
BAD = re.compile(r'(non-?free|fair use|all rights reserved|-nc|-nd|noncommercial|no ?deriv)', re.I)
MINW = 700


def _ctx():
    try:
        import certifi; return ssl.create_default_context(cafile=certifi.where())
    except Exception: return ssl.create_default_context()


def fetch(url, tries=2, binary=True):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=40, context=_ctx()) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and k < tries - 1: print('    source busy, waiting...', flush=True); time.sleep(5 + 10 * k); continue
            raise


def clean(s): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s or '')).strip()
def licence_ok(lic): return bool(lic) and bool(OK.search(lic)) and not BAD.search(lic)


# ------------------------------------------------------------------ sources: each returns candidates [dict(url, page, licence, author, title, w, h, source)]
def commons(q, n=15):
    api = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(
        action='query', format='json', generator='search', gsrsearch=f'filetype:bitmap {q}', gsrnamespace=6, gsrlimit=n,
        prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=1920))
    d = json.loads(fetch(api)); out = []
    pages = sorted((d.get('query', {}).get('pages', {}) or {}).values(), key=lambda p: p.get('index', 99))
    for p in pages:
        ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata', {})
        out.append(dict(url=ii.get('thumburl') or ii.get('url'), page=ii.get('descriptionurl'), title=p['title'].split(':', 1)[-1],
                        licence=clean(md.get('LicenseShortName', {}).get('value')), author=clean(md.get('Artist', {}).get('value'))[:80],
                        w=ii.get('width', 0), h=ii.get('height', 0), source='Wikimedia Commons'))
    return out


def openverse(q, n=15):
    api = 'https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(dict(q=q, license_type='commercial,modification', page_size=n))
    d = json.loads(fetch(api)); out = []
    for r in d.get('results', []):
        lic = ('CC0' if r.get('license') == 'cc0' else 'Public domain' if r.get('license') == 'pdm' else 'CC ' + r.get('license', '').upper() + ' ' + (r.get('license_version') or ''))
        out.append(dict(url=r.get('url'), page=r.get('foreign_landing_url'), title=r.get('title') or '', licence=lic.strip(),
                        author=(r.get('creator') or '')[:80], w=r.get('width') or 0, h=r.get('height') or 0, source=r.get('provider', 'Openverse').title()))
    return out


def loc(q, n=12, check=5):
    """Library of Congress Prints & Photographs. Only items whose own record says 'No known restrictions' or public domain."""
    api = 'https://www.loc.gov/photos/?' + urllib.parse.urlencode({'q': q, 'fo': 'json', 'c': n})
    d = json.loads(fetch(api)); out = []
    for r in d.get('results', []):
        imgs = [u for u in (r.get('image_url') or []) if not u.split('#')[0].endswith('.svg')]
        if not imgs or len(out) >= check: continue
        page = r.get('url') or r.get('id') or ''
        try:
            it = json.loads(fetch(page.rstrip('/') + '/?fo=json')).get('item', {})
            rights = ' '.join(clean(str(v)) for k in ('rights_advisory', 'rights_information', 'rights') for v in (it.get(k) if isinstance(it.get(k), list) else [it.get(k)]) if v)
        except Exception: continue
        if not re.search(r'no known restrictions|public domain|no known copyright', rights, re.I): continue
        u = imgs[-1]; m = re.search(r'#h=(\d+)&w=(\d+)', u)
        out.append(dict(url=u.split('#')[0], page=page, title=r.get('title', ''), licence='No known restrictions (Library of Congress)',
                        author=', '.join(it.get('contributor_names', [])[:1]) or 'Library of Congress', w=int(m.group(2)) if m else 0, h=int(m.group(1)) if m else 0,
                        source='Library of Congress, Prints & Photographs Division'))
    return out


SOURCES = [('Wikimedia Commons', commons), ('Openverse', openverse), ('Library of Congress', loc)]


def score(c, words):
    """prefer: free licence, big enough, landscape, words of the query in the title"""
    if not licence_ok(c['licence']) or not c.get('url'): return -1
    s = 1.0
    if c['w'] and c['w'] < MINW: return -1
    if c['w'] and c['h']: s += .6 if c['w'] >= c['h'] else -.4
    t = c['title'].lower(); s += .5 * sum(1 for w in words if len(w) > 3 and w in t)
    if re.search(r'(logo|map|flag|coat of arms|icon|svg|diagram|signature)', t): s -= 1.5
    return s


def candidates(item):
    qs = [item['query']] + item.get('also', []); found = []; seen = set()
    for q in qs:
        words = [w.lower() for w in re.findall(r'\w+', q)]
        for name, fn in SOURCES:
            try: res = fn(q)
            except Exception as e: print(f'    {name}: not reachable ({str(e)[:60]})'); continue
            for c in res:
                if c['url'] in seen: continue
                seen.add(c['url']); c['score'] = score(c, words)
                if c['score'] > 0: found.append(c)
        if len(found) >= 3: break
    return sorted(found, key=lambda c: -c['score'])


def save(c, path):
    from PIL import Image
    im = Image.open(io.BytesIO(fetch(c['url']))).convert('RGB')
    if im.width > 1920: im = im.resize((1920, int(im.height * 1920 / im.width)), Image.LANCZOS)
    if im.width < MINW: raise ValueError('too small')
    im.save(path, quality=90)
    who = c['author'] if c['author'] and c['author'] not in c['source'] else ''
    credit = ' / '.join(x for x in (who or ('' if 'Library of Congress' in c['source'] else 'Unknown author'), c['source'], c['licence'].replace(' (Library of Congress)', '')) if x)
    open(path + '.credit.txt', 'w').write(credit + '\n' + (c['page'] or '') + '\n')
    return credit


def contact(shots, dest):
    from PIL import Image, ImageDraw
    tiles = []
    for it in shots:
        p = os.path.join(dest, it['file'])
        if not os.path.exists(p): continue
        im = Image.open(p).convert('RGB'); im.thumbnail((480, 300)); t = Image.new('RGB', (480, 340), 'white'); t.paste(im, (0, 0))
        ImageDraw.Draw(t).text((6, 306), f"{it['file']}  |  {it.get('caption', '')}"[:70], fill='black'); tiles.append(t)
    if not tiles: return
    cols = 3; S = Image.new('RGB', (cols * 480, ((len(tiles) + cols - 1) // cols) * 340), 'white')
    for i, t in enumerate(tiles): S.paste(t, ((i % cols) * 480, (i // cols) * 340))
    S.save(os.path.join(dest, '_contact.jpg'), quality=85); print('contact sheet:', os.path.join(dest, '_contact.jpg'))


def main():
    if len(sys.argv) < 3: print(__doc__); sys.exit()
    shots = json.load(open(sys.argv[1])); dest = sys.argv[2]; os.makedirs(dest, exist_ok=True)
    lockp = os.path.join(dest, 'photos.lock.json'); lock = json.load(open(lockp)) if os.path.exists(lockp) else {}
    nxt = sys.argv[sys.argv.index('--next') + 1] if '--next' in sys.argv else None; redo = '--redo' in sys.argv
    missing = []
    for it in shots:
        path = os.path.join(dest, it['file'])
        if os.path.exists(path) and not redo and it['file'] != nxt: continue
        print(f"{it['file']}: {it['query']}")
        L = lock.get(it['file'])
        if it['file'] == nxt and L: L['i'] += 1
        else: L = lock[it['file']] = dict(i=0, cands=candidates(it))
        ok = False
        while L['i'] < len(L['cands']):
            c = L['cands'][L['i']]
            try: print('    picked:', c['title'][:70], '|', save(c, path)); ok = True; break
            except Exception as e: print('    skip:', str(e)[:60]); L['i'] += 1
        if not ok: missing.append(it); print('    no free photo found')
        json.dump(lock, open(lockp, 'w'), indent=1)
    contact(shots, dest)
    if missing:
        print('\nStill missing (search these by hand, or give the shot a different query):')
        for it in missing: print('  ', it['file'], '->', 'https://commons.wikimedia.org/w/index.php?search=' + urllib.parse.quote(it['query']) + '&title=Special:MediaSearch&type=image')


if __name__ == '__main__': main()
