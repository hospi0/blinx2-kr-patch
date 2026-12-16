# -*- coding: utf-8 -*-
"""만들기 전 검사 — python tools/check.py <폴더/>… : 폭을 넘는 줄·글꼴에 없는 글자"""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kimg as K, struct
from PIL import ImageFont
sys.stdout.reconfigure(encoding='utf-8'); F = {}; bad = []; N = 0
def size(p):
    d = open(p, 'rb').read(4096)
    if d[:4] == b'DDS ': return struct.unpack_from('<2I', d, 12)[::-1]
    x = d.find(b'XPR0'); f = struct.unpack_from('<I', d, x + 24)[0]; return 1 << (f >> 20 & 15), 1 << (f >> 24 & 15)
for n, sp in K.SPEC.items():
    if sys.argv[1:] and not n.startswith(tuple(sys.argv[1:])): continue
    N += 1; w, h = size(K.path(n)); f = F.get(sp['font']) or F.setdefault(sp['font'], ImageFont.truetype(K.FP[sp['font']], 250))
    for z, ls in [(sp['size'], sp['lines'])] + ([sp['sub']] if 'sub' in sp else []):
        for y, al, x, s in ls:
            t = K.PUNCT.sub('', re.sub(r'\{.\}', '가', s)); q = f.getlength(t) / 250 * z; lim = min({'l': w - x - 4, 'r': x - 4}.get(al, w - 6), sp.get('maxw', 9999))
            if 'name' in sp and abs(y - sp['name'][1]) < 12: lim = min(lim, sp['name'][0] - x - 4)
            if y + z * .46 > h: bad.append((8, n, s, '아래로 넘침'))
            bad += [(9, n, ch, '글꼴에 없음') for ch in t if ch not in ' ■●' and not K.has(sp['font'], ch) and not K.has('NanumGothicExtraBold', ch)]
            if q > lim: bad.append((round(q / lim, 2), n, s))
print(N, '장 검사 · 문제', len(bad)); [print(*b) for b in sorted(bad, key=lambda b: -b[0])[:40]]
