#!/usr/bin/env python3
"""Turn a full internal data.json (artifact) into the public data file the website uses.
Usage: python3 strip.py <full data.json> <state: swk|sbh> [img dir of the full data]
Keeps public fields only: no scores, evidence sources, internal notes, flags or competitor links.
Copies any photo not yet in builder/img/<state>/ (skips photos with another agency's phone watermark)."""
import json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Photos KS supplied himself, kept across daily updates: address substring -> file in builder/img/<state>/
KS_PHOTOS = {'swk': {'Vista Ilmu Apartment': 'ks-vista-ilmu.jpg'}, 'sbh': {}}
SKIP_IMG = {'swk': {146, 159, 160, 173, 174, 175, 176, 177}, 'sbh': set()}

def main():
    src, state = sys.argv[1], sys.argv[2]
    imgdir = sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(os.path.abspath(src))
    d = json.load(open(src))
    out_img = os.path.join(HERE, 'img', state)
    os.makedirs(out_img, exist_ok=True)
    rows, new_imgs = [], 0
    for r in d['rows']:
        ev = r.get('ev') or {}
        img = None
        if r.get('img'):
            num = int(re.sub(r'\D', '', r['img']) or 0)
            base = os.path.basename(r['img'])
            dst = os.path.join(out_img, base)
            srcf = os.path.join(imgdir, r['img']) if not os.path.isabs(r['img']) else r['img']
            if num not in SKIP_IMG.get(state, set()):
                if not os.path.exists(dst) and os.path.exists(srcf):
                    shutil.copy(srcf, dst); new_imgs += 1
                if os.path.exists(dst):
                    img = base
        for key, f in KS_PHOTOS.get(state, {}).items():
            if key in (r.get('a') or '') and os.path.exists(os.path.join(out_img, f)):
                img = f
        rows.append({k: v for k, v in {
            'd': r.get('d'), 't': r.get('t'), 'ty': r.get('ty'), 'p': r.get('p'), 'bu': r.get('bu'),
            'au': r.get('au'), 'a': r.get('a'), 'c': r.get('c'), 'gl': r.get('gl'), 'img': img,
            'ame': ev.get('ame'), 'amz': ev.get('amz'), 'rte': ev.get('rte'), 'rtz': ev.get('rtz'),
        }.items() if v not in (None, '', [])})
    ex = [{k: x.get(k) for k in ('d', 't', 'ty', 'p', 'r', 're', 'rc', 'sp')} for x in d.get('ex', [])]
    os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
    json.dump({'rows': rows, 'ex': ex}, open(os.path.join(HERE, 'data', f'{state}.json'), 'w'), ensure_ascii=False)
    print(f'{state}: {len(rows)} rows, {len(ex)} results, {new_imgs} new photos')

if __name__ == '__main__':
    main()
