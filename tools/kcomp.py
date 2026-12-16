# -*- coding: utf-8 -*-
r"""상품 그림(shp_i_*)의 이름 바꾸기 — 여섯 언어판에서 «글자가 안 닿은 판»의 화소로 바탕 복원 → 한글 이름(검은 몸통 + 반투명 회색 테두리)
  python tools/kcomp.py [이름…]  → work/kr/dds/  · 확인판 work/bg/items.png"""
import io, os, re, struct, sys
import cv2, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kimg as K, mix, kr_menu
LG = ('us', 'jp', 'fr', 'ge', 'it', 'sp'); X = os.path.join(K.R, 'work', 'x')
def load(n):
    L = [np.asarray(mix.load(os.path.join(X, 'lng_' + l, 'dds', '%s_%s.dds' % (n, l)))).astype(np.float32) for l in LG]; L = [x for x in L if x.shape == L[0].shape]
    while len(L) < 6: L.append(L[len(L) % 2])
    return np.stack(L)
FAM = [['goggle1_' + c for c in ('blue', 'red', 'yellow')], ['goggle2_' + c for c in ('blue', 'red', 'yellow')], ['pierce_square%d' % i for i in range(1, 6)], ['pierce_tuno%d' % i for i in range(1, 6)], ['hyou_black_set', 'hyou_brown_set', 'tiger_white_set', 'tiger_yellow_set'], ['glass_bikuri', 'glass_eye', 'glass_hart', 'glass_spiral']]
HOLE = {}
DARK = ('goggle2', 'hyou_black', 'leatherset', 'racooncap', 'piratehat', 'mask', 'silencer', 'lasersight', 'shotgun')
def masks(A, y1=72, dark=False):
    """글자가 닿은 화소. 씨앗 = 검고 불투명한데 다른 판과 크게 다른 화소 → 테두리(3px)까지 넓힘. 어두운 상품 위 회색 테두리는 혼자 밝은 회색으로 잡음"""
    pm = A.copy(); pm[..., :3] *= A[..., 3:] / 255; D = np.abs(pm[:, None] - pm[None]).max(-1).max(1); E = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)); blk = (A[..., :3].max(-1) < 60) & (A[..., 3] > 225); T = np.stack([cv2.dilate((b & (d > 45)).astype(np.uint8), E) > 0 for b, d in zip(blk, D)])
    if not dark: T[:, y1:] = False; return pm, T
    rgb = A[..., :3]; gray = (rgb.max(-1) - rgb.min(-1) < 26) & (rgb.max(-1) > 80) & (A[..., 3] > 60); sp = np.sort(pm[..., :3].max(-1), 0)[1]; T |= np.stack([cv2.dilate((g & (pm[i, ..., :3].max(-1) > sp + 40)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0 for i, g in enumerate(gray)]); T[:, y1:] = False; return pm, T
def med(pm, T):
    import warnings
    with warnings.catch_warnings(): warnings.simplefilter('ignore'); return np.nan_to_num(np.nanmedian(np.where(T[..., None], np.nan, pm), 0)), (~T).sum(0)
BASE = {}
def base(n):
    if n not in BASE: A = load('shp_i_' + n); pm, T = masks(A, dark=n.startswith(DARK)); m, c = med(pm, T); BASE[n] = (A, m, c)
    return BASE[n]
def clean(n):
    """깨끗한 판: ① 제 여섯 판 ② 모양이 같은 색 변형에서 색만 맞춰 빌림 ③ 그래도 없으면 둘레로 메움"""
    A, m, c = base(n); p = m.copy(); ok = c > 0; L = lambda a: np.concatenate([a, a[..., :3] ** 2 / 255, np.ones(a.shape[:2] + (1,))], -1); F = next((f for f in FAM if n in f), [n])
    for o in F:
        if o == n or ok.all(): continue
        _, q, d = base(o); both = (c > 2) & (d > 2) & (m[..., 3] > 30) & (q[..., 3] > 30); w = both.copy(); near = cv2.dilate((~ok).astype(np.uint8), np.ones((31, 31), np.uint8)) > 0; w &= near
        if w.sum() < 60: w = both
        M = np.linalg.lstsq(L(q)[w], m[w], rcond=None)[0]; z = (L(q) @ M); z[..., 3] = q[..., 3]; take = ~ok & (d > 0); p[take] = z.clip(0, 255)[take]; ok |= take
    bad = ~ok; HOLE[n] = int(bad.sum())
    if bad.any(): u = bad.astype(np.uint8); p[bad] = 0; f = np.dstack([cv2.inpaint(p[..., i].clip(0, 255).astype(np.uint8), u, 3, cv2.INPAINT_NS) for i in range(4)]).astype(np.float32); p[bad] = f[bad]
    _, lb = cv2.connectedComponents((p[..., 3] > 60).astype(np.uint8)); real = np.unique(lb[46:]); keep = cv2.dilate((np.isin(lb, real[real > 0])).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; p[~keep & (np.arange(128)[:, None] < 46)] = 0        # 상품과 떨어진 점 = 글자 찌꺼기
    a = p[..., 3:]; return np.concatenate([np.where(a > 1, p[..., :3] * 255 / np.maximum(a, 1), 0), a], -1).clip(0, 255), bad
def encode(path, img, org, flat=None):
    d = open(path, 'rb').read(); fc, at = (d[84:88].decode(), 128) if d[:4] == b'DDS ' else mix.tex(d)[1:]; h, w = img.shape[:2]; q = img.copy(); lo = q[..., 3] < 8
    if lo.any(): q[lo, :3] = cv2.inpaint(q[..., :3].copy(), lo.astype(np.uint8), 2, cv2.INPAINT_TELEA)[lo]       # 투명한 곳 색을 이웃 색으로(얼룩 방지)
    b = io.BytesIO(); Image.fromarray(q if fc != 'DXT1' else q[..., :3]).save(b, 'DDS', pixel_format=fc); z = b.getvalue(); bs = 1 if fc == 'DXT1' else 2; out = np.frombuffer(z[148 if z[84:88] == b'DX10' else 128:], '<u8').reshape(-1, bs).copy(); B = lambda v: v.reshape(h // 4, 4, w // 4, 4, -1).transpose(0, 2, 1, 3, 4).reshape(-1, 16, v.shape[2] if v.ndim == 3 else 1)
    al = B(img[..., 3])[..., 0].astype(int)
    if fc == 'DXT3': out[:, 0] = (np.round(al / 17).astype(np.uint64) << (4 * np.arange(16, dtype=np.uint64))).sum(1)
    elif fc == 'DXT5': out[:, 0] = [int.from_bytes(K.alpha5(v), 'little') for v in al]
    if flat is not None and bs == 2:                               # 투명 바탕 위 한 색 글자: 칸마다 색을 똑같이 둬 LZSS 가 잘 눌리게
        c5 = (round(flat[0] * 31 / 255) << 11) | (round(flat[1] * 63 / 255) << 5) | round(flat[2] * 31 / 255); one = ((np.abs(B(img[..., :3]).astype(int) - np.array(flat)).max(-1) < 14) | (al < 8)).all(1); out[one, 1] = c5
    if bs == 2: out[~al.any(1)] = 0
    o = np.frombuffer(d[at:at + out.nbytes], '<u8').reshape(-1, bs); same = (B(img) == B(org)).all((1, 2)); out[same] = o[same]; return d[:at] + out.tobytes() + d[at + out.nbytes:]
N = {k: v for k, v in kr_menu.I.items()}
N.update({'glass_' + k: v for k, v in dict(bikuri='깜짝 안경', eye='검은 눈 안경', hart='하트 안경', spiral='소용돌이/안경').items()})
for t in (1, 2):
    for c, s in dict(blue='파랑', red='빨강', yellow='노랑').items(): N['goggle%d_%s' % (t, c)] = '고글 타입%d/%s' % (t, s)
for i, s in enumerate(('빨강', '파랑', '초록', '노랑', '주황'), 1): N['pierce_square%d' % i] = '상자 피어스/' + s; N['pierce_tuno%d' % i] = '뿔 피어스/' + s
N.update(dict(grenadelauncher='그레네이드 런처', tiger_white_set='화이트 타이거/세트', combocartridge='콤보 카트리지', sniper='스나이퍼 라이플', banana='바나나', barrell='하이퍼 클로크', bomb='폭탄', bomber2a3='폭탄 ×3', bomber2a='폭탄', chocolate='초콜릿', cleaning='세탁', cookies='개다래 쿠키', divehole='서브스페이스/다이브', fireg='파이어 프리즈/그레네이드', fishcan='생선 통조림', grenade='블랙홀', kutukibomb3='끈끈이 폭탄/×3', kutukibomb='끈끈이 폭탄', lasersight='레이저 사이트',
 meat_l='큰 고기', meat_m='고기', meat_s='작은 고기', milk_l='큰 우유', milk_m='우유', milk_s='작은 우유', miss013='클러스터 미사일/×3', miss01='클러스터 미사일', mochi='퀀텀 스네어', pithole='보이드 트랩', retry='리트라이 하트', retryholder='리트라이 홀더', shoukabomb3='소화탄 ×3', shoukabomb='소화탄', silencer='소음기', smokeg='스페이스 버블', smoothie='기적의 스무디', spareammo='예비 탄창', sportsdrink='스포츠 드링크', sweeperpackl='청소기 팩 XL', sweeperpackm='청소기 팩 L', sweeperpacks='청소기 팩 M',
 timebowl='타임 보울', timeg='타임 그레네이드', togeball3='가시 철구 ×3', togeball='가시 철구', tomtombag='탐탐 가방', tomtomdecoy='디코이', truffescan='트러플 통조림', warptunnel='워프 터널'))
def make(n):
    q = N[n].split('/'); bg, bad = clean(n); A = base(n)[0]; h, w = bg.shape[:2]; m = K.mask(w, h, dict(font=K.kr_text.GOTH, size=18, lines=[(14.5 + 20 * i, 'l', 5, s) for i, s in enumerate(q)], rects=[], pitch=0, maxw=120))
    E = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)); st = np.clip(K.G(cv2.dilate(m, E), .6) * 1.05, 0, 1) * .75; c, a = K.over(np.full((h, w, 3), 150, np.float32), st, bg[..., :3], bg[..., 3] / 255); c, a = K.over(np.zeros((h, w, 3), np.float32), m, c, a)
    HOLE[n] = (int(bad.sum()), int((bad & (st < .3)).sum())); img = np.dstack([c.clip(0, 255), a.clip(0, 1) * 255]).round().astype(np.uint8); p = os.path.join(X, 'lng_us', 'dds', 'shp_i_%s_us.dds' % n); o = os.path.join(K.O, 'dds', os.path.basename(p)); os.makedirs(os.path.dirname(o), exist_ok=True); open(o, 'wb').write(encode(p, img, A[0].astype(np.uint8))); return A[0].astype(np.uint8), bg.astype(np.uint8), np.asarray(mix.load(o))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); ex = [n for n in N if os.path.exists(os.path.join(X, 'lng_us', 'dds', 'shp_i_%s_us.dds' % n))]; todo = sys.argv[1:] or ex
    import glob; have = {os.path.basename(p)[6:-7] for p in glob.glob(os.path.join(X, 'lng_us', 'dds', 'shp_i_*_us.dds'))}; print('상품', len(todo), '· 그대로 둘 것', sorted(have - set(N)))
    C = 12 if len(todo) > 20 else 3; three = C == 3; BGS = []; sh = Image.new('RGB', ((390 if three else 130) * C, 106 * (-(-len(todo) // C))), (70, 80, 105))
    for i, n in enumerate(todo):
        r = make(n); BGS.append(r[1])
        for j, a in enumerate(r if three else r[2:]): im = Image.fromarray(a).crop((0, 0, 128, 104)); sh.paste(im, (i % C * (390 if three else 130) + j * 130, i // C * 106), im)
    s2 = Image.new('RGB', (130 * 12, 106 * (-(-len(todo) // 12))), (70, 80, 105))
    for i, a in enumerate(BGS): im = Image.fromarray(a).crop((0, 0, 128, 104)); s2.paste(im, (i % 12 * 130, i // 12 * 106), im)
    s2 = s2.resize((s2.width, s2.height)); s2.save(os.path.join(K.R, 'work', 'bg', 'items_bg.png')); sh.save(os.path.join(K.R, 'work', 'bg', 'items.png')); print(sh.size, K.SQ); print('빈 화소(전체, 한글 밖으로 보이는 것)', {k: v for k, v in sorted(HOLE.items(), key=lambda t: -t[1][1]) if v[0]})
