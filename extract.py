import pdfplumber, re, json, sys

GOL = ['SERANGGA','TUNGAU','KEONG','SIPUT','NEMATODA','GULMA PARASITIK','GULMA NON PARASITIK','CENDAWAN','BAKTERI','MOLLICUTE','VIROID','VIRUS']
re_kat = re.compile(r'^([AB])\.\s+JENIS OPTK KATEGORI (A1|A2)')
re_gol = re.compile(r'^(\d{1,2})\.\s+(' + '|'.join(sorted(GOL, key=len, reverse=True)) + r')\b')
re_stop = re.compile(r'^C\.\s+JENIS MEDIA PEMBAWA')

def lines_with_y(page):
    words = page.extract_words(keep_blank_chars=False, use_text_flow=True)
    rows = {}
    for w in words:
        key = round(w['top'] / 3)
        rows.setdefault(key, []).append(w)
    out = []
    for k in sorted(rows):
        ws = sorted(rows[k], key=lambda w: w['x0'])
        out.append((ws[0]['top'], ' '.join(w['text'] for w in ws)))
    return out

def clean(s):
    if s is None:
        return ''
    s = s.replace('\n', ' ')
    s = re.sub(r'\s+', ' ', s).strip()
    return s

pdf = pdfplumber.open('kepka571.pdf')
DEFHW = {w['text']: w['x0'] for w in pdf.pages[3].extract_words() if w['text'] in ('No.', 'INANG/HOST', 'MEDIA', 'DAERAH')}
print('DEFHW', DEFHW, file=sys.stderr)
kat = None; gol = None; stop = False
entries = []; cur = None
for pi, page in enumerate(pdf.pages):
    if stop: break
    heads = []
    for y, txt in lines_with_y(page):
        t = txt.strip()
        if re_stop.match(t): heads.append((y, 'STOP', None)); continue
        m = re_kat.match(t)
        if m: heads.append((y, 'KAT', m.group(2))); continue
        m = re_gol.match(t)
        if m and not re.match(r'^\d+\.\s+\S+ \S+.*[a-z]', t[:3]):
            heads.append((y, 'GOL', m.group(2)))
    tables = page.find_tables()
    events = [(h[0], 'H', h) for h in heads] + [(t.bbox[1], 'T', t) for t in tables]
    events.sort(key=lambda e: e[0])
    for y, kind, obj in events:
        if kind == 'H':
            _, typ, val = obj
            if typ == 'STOP': stop = True; break
            if typ == 'KAT': kat = val
            if typ == 'GOL': gol = val
            continue
        if kat is None: continue
        rows = obj.extract()
        groups = None
        for row in rows:
            cc = [clean(x) for x in row]
            if cc and cc[0].startswith('No') and any('NAMA' in x for x in cc):
                idx = {}
                for i, x in enumerate(cc):
                    if x.startswith('No'): idx['no'] = i
                    elif 'NAMA' in x: idx['nama'] = i
                    elif 'INANG' in x: idx['inang'] = i
                    elif 'MEDIA' in x: idx['media'] = i
                    elif 'DAERAH' in x: idx['sebar'] = i
                if len(idx) == 5:
                    b = [idx['no'], idx['nama'], idx['inang'], idx['media'], idx['sebar'], len(cc)]
                    groups = [(b[k], b[k+1]) for k in range(5)]
                break
        if groups is None:
            if rows and len(rows[0]) == 5: groups = [(k, k+1) for k in range(5)]
            else:
                # cadangan: petakan kata ke kolom berdasarkan posisi x judul kolom di halaman
                hw = {w['text']: w['x0'] for w in page.extract_words() if w['text'] in ('No.', 'INANG/HOST', 'MEDIA', 'DAERAH')}
                if len(hw) < 4:
                    hw = DEFHW
                xs = [0, hw['No.'] + 25, hw['INANG/HOST'] - 60, hw['MEDIA'] - 30, hw['DAERAH'] - 40, 9999]
                for r in obj.rows:
                    bb = [b for b in r.cells if b]
                    if not bb: continue
                    top = min(b[1] for b in bb); bot = max(b[3] for b in bb)
                    ws = [w for w in page.within_bbox((obj.bbox[0], top, obj.bbox[2], bot)).extract_words()]
                    cols = ['', '', '', '', '']
                    for w in sorted(ws, key=lambda w: (round(w['top']), w['x0'])):
                        k = max(i for i in range(5) if w['x0'] >= xs[i])
                        cols[k] += ' ' + w['text']
                    c = [clean(x) for x in cols]
                    if c[0].startswith('No') and 'NAMA' in c[1]: continue
                    mno = re.match(r'^(\d+)(?:\.|$|\s)', c[0])
                    if mno:
                        cur = {'kat': kat, 'gol': gol, 'no': int(mno.group(1)), 'nama_raw': c[1].lstrip('. '), 'inang': c[2], 'media': c[3], 'sebar': c[4], 'hal': pi + 1, 'fb': 1}
                        entries.append(cur)
                    elif cur is not None and any(c[1:]):
                        for kk, v in zip(['nama_raw', 'inang', 'media', 'sebar'], c[1:]):
                            if v: cur[kk] = (cur[kk] + ' ' + v).strip()
                continue
        for row in rows:
            if not row or len(row) < groups[-1][0] + 1: continue
            c = [clean(' '.join((row[j] or '') for j in range(a, min(b, len(row))))) for a, b in groups]
            if c[0].startswith('No') and 'NAMA' in c[1]: continue
            mno = re.match(r'^(\d+)(?:\.|$|\s)', c[0])
            if mno:
                cur = {'kat': kat, 'gol': gol, 'no': int(mno.group(1)), 'nama_raw': c[1].lstrip('. '), 'inang': c[2], 'media': c[3], 'sebar': c[4], 'hal': pi + 1}
                entries.append(cur)
            elif cur is not None and any(c[1:]):
                for k, v in zip(['nama_raw', 'inang', 'media', 'sebar'], c[1:]):
                    if v: cur[k] = (cur[k] + ' ' + v).strip()
    if (pi + 1) % 100 == 0: print('page', pi + 1, len(entries), file=sys.stderr)

best = {}
for e in entries:
    k = (e['kat'], e['gol'], e['no'])
    sc = (0 if e.get('fb') else 1, len(e['nama_raw']) + len(e['inang']))
    if k not in best or sc > best[k][0]: best[k] = (sc, e)
entries = [v[1] for v in sorted(best.values(), key=lambda v: (v[1]['hal'], v[1]['no']))]
json.dump(entries, open('raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
from collections import Counter
print(len(entries))
print(Counter((e['kat'], e['gol']) for e in entries))
