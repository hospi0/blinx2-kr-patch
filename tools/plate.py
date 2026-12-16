# -*- coding: utf-8 -*-
r"""글자 없는 «공용 판» 만들기 — 같은 모양의 줄을 모든 그림 × 여섯 언어에서 모아 화소마다 가장 많이 겹치는 값(글자는 자리가 제각각이라 소수)을 고름
  python tools/plate.py → work/plate/*.npy · 확인판 work/plate/_sheet.png (왼쪽 판, 오른쪽 = 겹친 수가 모자라 이어 붙인 곳 빨강)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mix
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); X = os.path.join(R, 'work', 'x'); P = os.path.join(R, 'work', 'plate'); LG = ('us', 'jp', 'fr', 'ge', 'it', 'sp')
def img(n, l): return np.asarray(mix.load(os.path.join(X, 'lng_' + l, 'dds', '%s_%s.dds' % (n, l))).convert('RGBA')).astype(np.float32)
def pm(a): a = a.copy(); a[..., :3] *= a[..., 3:] / 255; return a
def un(a): return np.concatenate([np.where(a[..., 3:] > 1, a[..., :3] * 255 / np.maximum(a[..., 3:], 1), 0), a[..., 3:]], -1).clip(0, 255)
def rows(names, pitch, w, x0=0, which=None, y0=0):
    out = []
    for n in names:
        for l in LG:
            a = pm(img(n, l))
            for i in range((a.shape[0] - y0) // pitch):
                if which and i not in which.get(n, range(99)): continue
                out.append(a[y0 + i * pitch:y0 + (i + 1) * pitch, x0:x0 + w])
    return np.stack(out)
def mode(S, tol=20):
    """화소마다 자기와 비슷한 값이 가장 많은 표본 무리의 평균과 그 수"""
    S = np.unique(S.reshape(len(S), -1), axis=0).reshape(-1, *S.shape[1:]) if len(S) > 400 else S; n, h, w, _ = S.shape; best = np.zeros((h, w, 4), np.float32); sup = np.zeros((h, w), int)
    for y in range(h):
        s = S[:, y]; d = np.abs(s[:, None] - s[None]).max(-1) < tol; c = d.sum(1); j = c.argmax(0); sup[y] = c.max(0); m = np.take_along_axis(d, j[None, None], 1)[:, 0]; best[y] = (s * m[..., None]).sum(0) / m.sum(0)[:, None]
    return best, sup, n
def near(S, ref, box, tol=42):
    """box 안 = 기준 무늬(ref)와 비슷한 표본만 남겨 가운데값(글자색·글자 가장자리는 멀어서 빠짐), 하나도 없으면 기준 그대로"""
    y0, y1, x0, x1 = box; s = S[:, y0:y1, x0:x1]; r = ref[y0:y1, x0:x1]; d = np.abs(s - r[None]).max(-1); w = np.where((d < tol)[..., None], s, np.nan); out = ref.copy()
    import warnings
    with warnings.catch_warnings(): warnings.simplefilter('ignore'); m = np.nanmedian(w, 0)
    n = (d < tol).sum(0); f = np.clip(n / 4, 0, 1)[..., None]; out[y0:y1, x0:x1] = np.where(n[..., None] > 0, np.nan_to_num(m) * f + r * (1 - f), r); return out
def tile(b, y0, y1, x0, x1, s0, s1):
    """x0~x1 을 깨끗한 s0~s1 무늬로 이음. 주기 = 줄마다 자기 자신과 가장 잘 맞는 밀림"""
    src = b[y0:y1, s0:s1]; W = s1 - s0; e = [np.abs(src[:, k:] - src[:, :W - k]).mean() if k else 1e9 for k in range(W * 2 // 3)]; lo = min(e[3:]); k = next(i for i in range(3, len(e)) if e[i] <= lo * 1.15 + .3); k *= (W // k); o = b.copy(); xs = np.arange(x0, x1); o[y0:y1, x0:x1] = b[y0:y1, s0 + (xs - s0) % k]; return o, k
def flat(b, box, src):
    o = b.copy(); y0, y1, x0, x1 = box; o[y0:y1, x0:x1] = np.median(b[y0:y1, src[0]:src[1]], 1)[:, None]; return o
def finish(n, b, S):
    if n.startswith('zip'):
        S2 = S; r = flat(b, (6, 74, 14, 374), (14, 40)) if n == 'zip_pink' else flat(b, (8, 72, 40, 346), (14, 40))
        if n == 'zip_pink':                                        # 분홍은 짧은 글이 없어 가장자리까지 글자 → 파란 판의 무늬에 색만 옮김
            q = np.load(os.path.join(P, 'zip_blue.npy')); L = lambda a: np.concatenate([a[..., :3], np.ones(a.shape[:2] + (1,))], -1); m = np.zeros((80, 388), bool); m[6:16] = m[64:74] = True; m[:, :8] = m[:, 374:] = False; w = np.abs(b - np.median(b[m], 0)).max(-1) < 60; M = np.linalg.lstsq(L(q)[m & w], b[m & w][:, :3], rcond=None)[0]
            o = b.copy(); z = np.median(b[10:24, 20:370].reshape(-1, 4), 0); o[8:72, 8:374] = np.dstack([(L(q) @ M)[8:72, 8:374], q[8:72, 8:374, 3]]); g = q[29:51, 8:374, :3]; wh = np.clip((g.min(-1) - 40) / 150, 0, 1)[..., None]; o[29:51, 8:374, :3] = z[:3] * (1 - wh) + 206 * wh; return o.clip(0, 255)
        o = near(S2, r, (8, 72, 40, 346), 40); t, k = tile(b, 29, 51, 46, 376, 12, 46); o[29:51, 46:376] = t[29:51, 46:376]; return o
    if n.startswith('pause'): return b                       # 빈 줄이 원래 있음
    if n.startswith('cell'): o = b.copy(); o[2:30, 3:93] = np.median(b[3:8, 5:90].reshape(-1, 4), 0); return o
    if n == 'slant':
        m = (b[..., 3] > 20) & (np.arange(32)[:, None] > 8); c = np.median(b[10:12][m[10:12]], 0); r = b.copy(); core = np.zeros_like(m); core[11:30] = True; core &= np.roll(m, 4, 1) & np.roll(m, -4, 1); r[core] = c; return r
    if n in ('band', 'sold'):
        import cv2
        red = np.array([np.median(b[60:80, 30:60][b[60:80, 30:60][..., 3] > 200], 0)])[0] if 0 else None; c = b[20, 120] if n == 'band' else np.median(b[b[..., 3] > 250][(b[b[..., 3] > 250][:, 0] > 110) & (b[b[..., 3] > 250][:, 1] < 90)], 0)
        sil = (b[..., 3] > 128).astype(np.uint8); core = cv2.erode(sil, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)), borderValue=1) > 0; o = b.copy()
        if n == 'band': core[:, 100:] &= np.abs(np.arange(sil.shape[0]) - 20)[:, None] < 99
        o[core] = c; return o
    if n == 'wallet': o, k = tile(b, 18, 36, 62, 160, 150, 225); o, k = tile(o, 46, 66, 62, 160, 165, 225); return o
    if n == 'midasi': return flat(b, (0, 25, 0, 222), (200, 222))
    if n == 'title': return flat(b, (0, 32, 60, 232), (8, 50))
    if n == 'mark':
        o = b.copy(); t = b[2:5].mean(0); o[5:8] = t; o[24:29] = b[29:31].mean(0); x = np.arange(128); o[8:24] = t[np.where(x < 64, x + 16, x - 16)][None]; return o
    return b
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); os.makedirs(P, exist_ok=True)
    Z = ['nek_select_swe', 'nek_select_tom', 'sav_select00', 'sav_select01', 'sav_select02', 'shp_sellbuy_swe', 'shp_sellbuy_tom', 'slc_autocustom_swe', 'slc_autocustom_tom', 'vs_select01', 'vs_select02', 'vs_select03', 'vs_select04', 'gal_sortie_swe', 'gal_sortie_tom']
    z = rows(Z, 80, 388); med = np.median(z[:, 8:24, 10:370, :3].reshape(len(z), -1, 3), 1); REF = dict(orange=(172, 125, 20), blue=(15, 105, 180), red=(165, 40, 30), green=(80, 155, 45), pink=(185, 35, 60), teal=(35, 155, 125)); k = np.array([np.argmin([np.abs(m - v).sum() for v in REF.values()]) if m.sum() > 60 else -1 for m in med]); G = {'zip_' + c: z[k == i] for i, c in enumerate(REF)}
    for t in ('swe', 'tom'):
        G['btn_' + t] = rows(['com_button0%d_%s' % (i, t) for i in (3, 4)], 24, 100, which={'com_button03_' + t: [4], 'com_button04_' + t: [3, 4]}); G['pause_' + t] = rows(['pause_banner02_' + t], 24, 256, which={'pause_banner02_' + t: [3]}); a = [rows(['com_which_' + t], 32, 96, x) for x in (0, 96)]; G['cell_' + t] = np.concatenate(a)
    G['slant'] = np.concatenate([rows(['sav_modeselect_sl', 'sav_modeselect_mu'], 32, 128)]); G['wallet'] = rows(['shp_wallet_swe', 'shp_wallet_tom'], 128, 256); G['band'] = rows(['shp_Bsell', 'shp_Border'], 128, 256); G['sold'] = rows(['shp_Bsoldout'], 128, 256); G['film'] = rows(['nek_movies_title01_swe', 'nek_movies_title01_tom'], 25, 256, which={'nek_movies_title01_swe': [8], 'nek_movies_title01_tom': [8]}); G['midasi'] = rows(['opt_arrenjiment_midasi01'], 25, 256); G['title'] = rows(['vs_title01', 'vs_title02'], 32, 256); G['mark'] = rows(['bookmark'], 32, 128); G['exit'] = rows(['shp_Bexit'], 128, 256)
    T = []
    for n, s in G.items():
        b, u, c = mode(s); b = finish(n, b, s); np.save(os.path.join(P, n + '.npy'), b); np.save(os.path.join(P, n + '_n.npy'), u); print(n, c, '장 · 최소 겹침', u.min(), '· 3장 미만', int((u < 3).sum())); T.append((n, b, u, c))
    sh = Image.new('RGB', (1300, 2600), (70, 80, 105)); d = ImageDraw.Draw(sh); y = [0, 0]
    for n, b, u, c in T:
        j = y.index(min(y)); h, w = u.shape; d.text((j * 650, y[j]), '%s %d' % (n, c), fill=(255, 255, 0)); f = 1 if w > 130 else 2; im = Image.fromarray(un(b).astype(np.uint8)).resize((w * f, h * f), 0); sh.paste(im, (j * 650, y[j] + 12), im)
        v = np.zeros((h, w, 3), np.uint8); v[..., 1] = (255 * u / c); v[u < 3] = (255, 0, 0); sh.paste(Image.fromarray(v).resize((w * f // 2 if w > 260 else w * f, h * f // (2 if w > 260 else 1)), 0), (j * 650 + w * f + 8, y[j] + 12)); y[j] += h * f + 16
    sh.crop((0, 0, 1300, max(y))).save(os.path.join(P, '_sheet.png'))
