# -*- coding: utf-8 -*-
"""일본어 글 판독판 — python tools/readsheet.py <폴더> [열 4] [배율 .75] [한 장 최대 높이 1500] → work/read/<폴더>_NN.png + work/read/<폴더>.tsv(번호·이름·같은 그림)
  글 있는 부분만 잘라 번호를 붙여 모음. 바이트가 같은 그림은 첫 것만."""
import glob, hashlib, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import mix
d = sys.argv[1]; C = int(sys.argv[2]) if len(sys.argv) > 2 else 4; Z = float(sys.argv[3]) if len(sys.argv) > 3 else .75; MH = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
PAT = sys.argv[5] if len(sys.argv) > 5 else ''; OUTN = sys.argv[6] if len(sys.argv) > 6 else d      # 이름 정규식·출력 이름(큰 폴더를 나눌 때)
import re
seen = {}; items = []; out = []
for p in sorted(glob.glob(os.path.join(R, 'work', 'x', 'lng_jp', d, '*.*'))):
    if PAT and not re.match(PAT, os.path.basename(p)): continue
    im = mix.load(p); a = np.asarray(im); n = os.path.basename(p).rsplit('.', 1)[0]; h = hashlib.md5(a.tobytes()).digest()
    if h in seen: out.append((seen[h], n, '=')); continue
    u = p.replace('lng_jp', 'lng_us').replace('_jp', '_us'); same = os.path.exists(u) and open(u, 'rb').read()[0x800 if u.endswith('.mix') else 0:] == open(p, 'rb').read()[0x800 if u.endswith('.mix') else 0:]
    v = (a[..., 3] > 100) & ((a[..., :3].max(2) > 120) if (a[a[..., 3] > 100][:, :3].max(1) > 120).mean() > .02 else True); ys, xs = np.nonzero(v); k = len(items); seen[h] = k; out.append((k, n, 'US=JP' if same else ''))
    if not len(ys): items.append((k, None)); continue
    c = im.crop((max(0, xs.min() - 3), max(0, ys.min() - 3), xs.max() + 4, ys.max() + 4)); g = Image.new('RGBA', c.size, ((50, 60, 85, 255) if (a[a[..., 3] > 100][:, :3].max(1) > 120).mean() > .02 else (235, 235, 225, 255))); g.alpha_composite(c); items.append((k, g.convert('RGB').resize((max(1, int(c.width * Z)), max(1, int(c.height * Z))), Image.LANCZOS)))
o = os.path.join(R, 'work', 'read'); os.makedirs(o, exist_ok=True); open(os.path.join(o, OUTN + '.tsv'), 'w', encoding='utf-8').write(''.join('%d\t%s\t%s\n' % t for t in out))
W = 1520 // C; f = ImageFont.truetype('arial.ttf', 12); pg = 0; sh = None
def new(): return Image.new('RGB', (1520, MH), (20, 20, 20))
col = y = 0; sh = new(); dr = ImageDraw.Draw(sh)
for k, t in items:
    if t is None: continue
    if t.width > W - 34: t = t.resize((W - 34, t.height * (W - 34) // t.width), Image.LANCZOS)
    if y + t.height + 4 > MH:
        col += 1; y = 0
        if col == C: sh.save(os.path.join(o, '%s_%02d.png' % (OUTN, pg))); pg += 1; sh = new(); dr = ImageDraw.Draw(sh); col = 0
    dr.text((col * W + 2, y + 2), str(k), font=f, fill=(255, 255, 0)); sh.paste(t, (col * W + 30, y)); y += t.height + 4
sh.save(os.path.join(o, '%s_%02d.png' % (OUTN, pg))); print(d, '그림', len(out), '서로 다른', len(items), '판', pg + 1)
