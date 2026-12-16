# -*- coding: utf-8 -*-
r"""블링스 2 한글 글 그림 — 원본(us) 파일과 같은 크기·형식·머리로 DDS·mix 제작 (1편 tools/kimg.py 를 옮김, 2026-12-16)
  python tools/kimg.py [이름…] → work/kr/<폴더>/<파일>   · python tools/kimg.py preview <출력.png> 이름… → 영어|일본어|한글
  글 = data/kr_text.py T: 이름(폴더/파일에서 _us·확장자 뺀 것) → dict(fx, font, size, lines=[(y 가운데, c/l/r/g, x, 글)…])"""
import glob, io, os, re, struct, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'data')]; import mix, kr_text
X = os.path.join(R, 'work', 'x', 'lng_us'); O = os.path.join(R, 'work', 'kr'); SPEC = kr_text.T; SQ = {}; S = 8
FP = {os.path.basename(p)[:-4]: p for p in glob.glob('C:/claude/utils/font/**/*.ttf', recursive=True)}
from fontTools.ttLib import TTFont
CM = {}
def has(font, c): CM.setdefault(font, set(TTFont(FP[font]).getBestCmap())); return ord(c) in CM[font]
PUNCT = re.compile(r'(?<=[!?.,…~:])[ ](?=[^■])')                     # 전프로젝트 규칙: 문장부호 뒤 공백 없음
def mask(w, h, sp):
    """글자 덮임(0~1) — 8배로 그려 줄임. 세로 기준 = «가» 잉크 가운데. 폭이 넘치면 가로만 좁힘(0.82 까지)"""
    im = Image.new('L', (w * S, h * S), 0)
    icons = sp.setdefault('_icons', []); icons.clear()
    def put(size, lines):
        ic = []
        f = ImageFont.truetype(FP[sp['font']], int(size * S)); g = ImageFont.truetype(FP['NanumGothicExtraBold'], int(size * S)); t, b = f.getbbox('가')[1], f.getbbox('가')[3]
        gl = [x for x in lines if x[1] == 'g']; gw = 0; items = []
        for y, al, x, s in lines:
            s = PUNCT.sub('', s); t0 = Image.new('L', (int(w * S * 1.6), (b - t) * 2), 0); d = ImageDraw.Draw(t0); cx = 8 * S
            for part in re.findall(r'\{[ABXY]\}|[■●]|[^■●{]+', s):
                if part[0] == '{': ic.append((len(items), cx, part[1])); cx += size * S * 1.0; continue
                if part in '■●':
                    q = (b - t) * .86; m = (b - t) * .5 + (b - t) / 2; (d.rectangle if part == '■' else d.ellipse)([cx, m - q / 2, cx + q, m + q / 2], fill=255); cx += q + size * S * .12
                else:
                    for run in re.findall(r'[《》「」…]|[^《》「」…]+', part):
                        ff = f if all(has(sp['font'], c) for c in run) else g; assert all(has(sp['font'] if ff is f else 'NanumGothicExtraBold', c) for c in run), ('글꼴에 없는 글자', run)
                        if ff is g: gt, gb = g.getbbox('가')[1], g.getbbox('가')[3]; oy = (b - t) - (gt + gb) / 2
                        else: oy = (b - t) - (t + b) / 2
                        d.text((cx, oy), run, font=ff, fill=255); cx += ff.getlength(run)
            bb = t0.getbbox(); assert bb, s; bb = (min([bb[0]] + [c for k, c, _ in ic if k == len(items)]), 0, max([bb[2]] + [c + size * S for k, c, _ in ic if k == len(items)])); x00 = bb[0]; t0 = t0.crop((int(bb[0]), 0, int(bb[2]), t0.height)); w00 = t0.width; lim = sp.get('maxw', w - 6) * S; lim = min(lim, {'l': (w - x) * S - 2 * S, 'r': x * S - 2 * S}.get(al, lim))
            if t0.width > lim:
                r = lim / t0.width; assert r > .82, ('너무 긺', s, round(r, 2)); SQ[s] = round(r, 2); t0 = t0.resize((int(lim), t0.height), Image.LANCZOS)
            for j, (k, c, ch) in enumerate(ic):
                if k == len(items): ic[j] = (k, (c - x00) * t0.width / w00, ch)
            items.append((y, al, x, t0))
        if gl: gw = max(i[3].width for i in items)
        for k, (y, al, x, t0) in enumerate(items):
            bb = t0.getbbox(); mg = 2 if sp.get('fx') in ('menu', 'sub', 'gray2') else sp.get('edge', 1); tp, bt = y * S - t0.height / 2 + bb[1], y * S - t0.height / 2 + bb[3]      # 그림 위·아래 끝에서 잘리지 않게 안으로 밀어 넣음
            if bt - tp <= (h - 2 * mg) * S: y += max(0, mg - tp / S) - max(0, bt / S - (h - mg))
            px = {'c': x * S - t0.width / 2, 'l': x * S, 'r': x * S - t0.width, 'g': x * S - gw / 2}[al]; im.paste(255, (int(px), int(y * S - t0.height / 2)), t0); icons.extend([((px + c) / S, y, size, ch) for kk, c, ch in ic if kk == k])
            if 'name' in sp and abs(y - sp['name'][1]) < 12: assert (px + t0.width) / S <= sp['name'][0] - 2, ('이름 자리를 침범', s, (px + t0.width) / S, sp['name'])
    ls = list(sp['lines'])
    for y0, y1, s in sp['rects']:
        q = s.split('/'); pt = min(sp['pitch'], (y1 - y0) / len(q)); ls += [((y0 + y1) / 2 - .5 + pt * (i - (len(q) - 1) / 2), 'c', w / 2, x) for i, x in enumerate(q)]
    put(sp['size'], ls)
    if 'sub' in sp: put(*sp['sub'])
    return np.asarray(im.resize((w, h), Image.BOX)).astype(np.float32) / 255

G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
def shift(a, dx, dy): return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), a.shape[::-1])
def over(ca, aa, cb, ab):
    o = aa + ab * (1 - aa); return np.where(o[..., None] > 1e-4, (ca * aa[..., None] + cb * (ab * (1 - aa))[..., None]) / np.maximum(o, 1e-4)[..., None], ca), o
def path(n, l='us'):
    if '_us_c' in n: return os.path.join(X.replace('lng_us', 'lng_' + l), n + '.mix')
    if n.startswith('bbsex/'): return os.path.join(X, n + '.dds')
    for e in ('.dds', '.mix'):
        p = os.path.join(X.replace('lng_us', 'lng_' + l), n + '_' + l + e)
        if os.path.exists(p): return p
    raise FileNotFoundError(n)
ICO = {}
def icon(ch, size):
    if not ICO:
        a = mix.load(glob.glob(os.path.join(X, 'mis_mix', '*.mix'))[0].rsplit(os.sep, 1)[0] + os.sep + BTN); [ICO.__setitem__(c, a.crop((1 + 32 * i, 1, 31 + 32 * i, 31))) for i, c in enumerate('ABXY')]
    return ICO[ch].resize((int(size), int(size)), Image.LANCZOS)
BTN = 'mis_sub_abxy_us.mix'
def draw(n):
    sp = dict(rects=[], pitch=0); sp.update(SPEC[n]); org = np.asarray(mix.load(path(n))).astype(np.float32); h, w = org.shape[:2]; m = mask(w, h, sp); fx = sp['fx']; K = np.zeros((h, w, 3), np.float32); W = np.full((h, w, 3), 255, np.float32)
    E5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    if fx == 'sub': e = np.maximum(np.clip(G(cv2.dilate(m, np.ones((3, 3))), .7) * .85, 0, 1), np.clip(G(shift(m, .5, 2), 1) * .8, 0, 1)); c, a = over(W, m, K, e)
    elif fx == 'gray2': c, a = over(W * (206 / 255), m, K, np.clip(G(cv2.dilate(m, E5), .5) * 1.05, 0, 1))
    elif fx == 'box': c, a = np.repeat(m[..., None] * 206, 3, 2), np.full((h, w), org[..., 3].max() / 255, np.float32)      # 바탕까지 불투명한 검정
    elif fx == 'menu':                                              # 검은 막대(줄마다 왼끝~오른끝 채움) + 회색 글자 + 검은 테두리
        bar = np.zeros((h, w), np.float32); al = np.minimum.reduce([np.asarray(mix.load(path(n, l)))[..., 3].astype(np.float32) for l in ('us', 'jp', 'fr', 'ge', 'it', 'sp')])      # 여섯 판 모두 불투명한 곳 = 막대(글자 삐침 빠짐)
        for y in range(h):
            r = np.nonzero(al[y] > 200)[0]
            if len(r) > w * .3: bar[y, r[0]:r[-1] + 1] = 1; bar[y] = np.maximum(bar[y], np.where(np.arange(w) >= r[-1], al[y] / 255, 0))
        c, a = over(W * (206 / 255), m, K, np.maximum(bar, np.clip(G(cv2.dilate(m, E5), .5) * 1.05, 0, 1)))
    elif fx == 'press': c, a = over(W * (206 / 255), m, K, np.clip(G(shift(m, 2.5, 3), 1.6) * 1.2, 0, .85))
    elif fx == 'ink': c, a = K, m * (org[..., 3].max() / 255)
    elif fx == 'flat': c, a = np.full((h, w, 3), sp['color'], np.float32), m
    if 'green' in sp: g0 = int(sp['green']); c = c.copy(); c[g0 - 11:g0 + 12] = (8, 178, 8)
    if '/res_shougou' in n: a = np.round(np.clip((a - .08) / .84, 0, 1) * 4) / 4        # 칭호 24장이 미션 묶음에 다 들어가 한도가 빠듯함 → 농도 5단계
    out = np.dstack([np.clip(c, 0, 255), np.clip(a, 0, 1) * 255]).round().astype(np.uint8)
    SPEC[n]['_icons'] = sp.get('_icons')                            # encode 가 버튼 칸을 알 수 있게
    if sp.get('_icons'):
        o = Image.fromarray(out)
        for x, y, z, ch in sp['_icons']: i = icon(ch, z - 2); o.alpha_composite(i, (int(round(x)), int(round(y - i.height / 2))))
        out = np.asarray(o).copy()
    return out
def alpha5(v):
    best = None; hi, lo = int(v.max()), int(v.min()); inner = v[(v > 0) & (v < 255)]; cand = [(hi, lo)] if hi > lo else [(hi, hi)]
    if len(inner): cand.append((int(inner.min()), int(inner.max())))
    for a0, a1 in cand:
        pal = [a0, a1] + ([((7 - i) * a0 + i * a1) / 7 for i in range(1, 7)] if a0 > a1 else [((5 - i) * a0 + i * a1) / 5 for i in range(1, 5)] + [0, 255])
        q = np.abs(v[:, None] - np.array(pal)[None]); ix = q.argmin(1); e = (q.min(1) ** 2).sum()
        if best is None or e < best[0]: best = (e, a0, a1, ix)
    _, a0, a1, ix = best; return bytes([a0, a1]) + sum(int(j) << (3 * n) for n, j in enumerate(ix)).to_bytes(6, 'little')

def encode(n, img):
    d = open(path(n), 'rb').read(); h, w = img.shape[:2]
    if d[:4] == b'DDS ': fc, o = d[84:88].decode(), 128
    else: _, fc, o = mix.tex(d)
    # ★글자 그림은 한 색 + 검정뿐 → 칸마다 같은 두 색(글자색, 검정)과 2비트 농도만 써서 LZSS 가 잘 눌리게(Pillow 는 칸마다 색이 달라 커짐)
    col = {'flat': SPEC[n].get('color'), 'menu': (206,) * 3, 'press': (206,) * 3, 'gray2': (206,) * 3, 'box': (206,) * 3}.get(SPEC[n]['fx']) or (255, 255, 255); c565 = (round(col[0] * 31 / 255) << 11) | (round(col[1] * 63 / 255) << 5) | round(col[2] * 31 / 255); assert fc in ('DXT1', 'DXT3', 'DXT5')
    L = img[..., :3].astype(float).max(2) / max(col); ix = np.select([L > 5 / 6, L > .5, L > 1 / 6], [0, 2, 3], 1); al = img[..., 3].astype(int); ix[al < 8] = 0 if SPEC[n]['fx'] == 'flat' else 1
    if SPEC[n]['fx'] == 'ink': ix[:] = 1
    B = lambda v: v.reshape(h // 4, 4, w // 4, 4).transpose(0, 2, 1, 3).reshape(-1, 16); I, A = B(ix).astype(np.uint64), B(al); z = ~A.any(1); out = np.zeros((len(A), 2), '<u8')      # 칸(4×4)마다 투명도 8B + 색 8B
    out[:, 1] = c565 | ((I << (2 * np.arange(16, dtype=np.uint64))).sum(1) << np.uint64(32))
    if fc == 'DXT1':                                                # 불투명 검은 안내판: 색 칸 8B 만
        u = out[:, 1].copy()
        if SPEC[n].get('_icons'): b = io.BytesIO(); Image.fromarray(img[..., :3]).save(b, 'DDS', pixel_format=fc); zz = b.getvalue(); sat = B(img[..., :3].max(2).astype(int) - img[..., :3].min(2)).max(1) > 24; u[sat] = np.frombuffer(zz[148 if zz[84:88] == b'DX10' else 128:], '<u8')[sat]
        body = u.tobytes(); return d[:o] + body + d[o + len(body):]
    if fc == 'DXT3': out[:, 0] = (np.round(A / 17).astype(np.uint64) << (4 * np.arange(16, dtype=np.uint64))).sum(1)
    else: out[:, 0] = [int.from_bytes(alpha5(v), 'little') for v in A]
    if SPEC[n].get('_icons') or 'green' in SPEC[n]:                                       # 버튼 그림이 걸친 칸만 일반 압축 색을 씀
        sat = B(img[..., :3].max(2).astype(int) - img[..., :3].min(2)).max(1) > 24; b = io.BytesIO(); Image.fromarray(img).save(b, 'DDS', pixel_format=fc); zz = b.getvalue(); pb = np.frombuffer(zz[148 if zz[84:88] == b'DX10' else 128:], '<u8').reshape(-1, 2); out[sat, 1] = pb[sat, 1]
    out[z] = 0
    if SPEC[n].get('strip'): keep = np.tile(np.arange(w // 4) < SPEC[n]['strip'] // 4, h // 4); out[keep] = np.frombuffer(d[o:o + w * h], '<u8').reshape(-1, 2)[keep]      # 왼쪽 그림은 원본 칸 그대로
    body = out.tobytes(); return d[:o] + body + d[o + len(body):]
def build(n):
    img = draw(n); p = os.path.join(O, os.path.relpath(path(n), X)); os.makedirs(os.path.dirname(p), exist_ok=True); b = encode(n, img); assert len(b) == os.path.getsize(path(n)); open(p, 'wb').write(b)
    if SPEC[n].get('strip'): return p
    e = np.abs(np.asarray(mix.load(p)).astype(int)[..., 3] - img[..., 3]).max(); assert e <= 60, (n, '투명도 압축 오차', e); return p
def job(n): SQ.clear(); build(n); return dict(SQ)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a and a[0] == 'preview':
        f = ImageFont.truetype(FP['NanumGothicBold'], 16); T = []; W = 600
        for n in a[2:] or SPEC:
            row = []
            for p in (path(n), path(n, 'jp'), build(n)): im = mix.load(p); g = Image.new('RGBA', im.size, (70, 85, 120, 255)); g.alpha_composite(im); row.append(g.convert('RGB').resize((W, im.height * W // im.width), Image.LANCZOS))
            T.append((n, row))
        sh = Image.new('RGB', (W * 3 + 20, 26 + sum(r[0].height + 22 for _, r in T)), (25, 25, 25)); d = ImageDraw.Draw(sh); y = 26; [d.text((i * (W + 10) + 6, 3), s, font=f, fill=(255, 255, 0)) for i, s in enumerate(('원본 영어', '원본 일본어', '한글'))]
        for n, r in T: d.text((6, y), n, font=f, fill=(160, 220, 255)); [sh.paste(t, (i * (W + 10), y + 20)) for i, t in enumerate(r)]; y += r[0].height + 22
        sh.save(a[1]); print('→', a[1], sh.size)
    else:
        a = [n for n in SPEC if any(n == x or (x.endswith('/') and n.startswith(x)) for x in a)] if a else list(SPEC); 
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(16) as ex: [SQ.update(r) for r in ex.map(job, a, chunksize=8)]
        print(len(a), '장 · 가로로 좁힌 줄', SQ)
