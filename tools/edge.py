# -*- coding: utf-8 -*-
"""그림 위·아래 끝에서 글자가 잘렸는지 전수 검사(원본보다 끝줄 밝은 화소가 늘어난 것)"""
import os, sys, glob, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mix; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = os.path.join(R, 'work', 'kr'); sys.stdout.reconfigure(encoding='utf-8')
def br(p): a = np.asarray(mix.load(p).convert('RGBA')).astype(float); return a[..., :3].max(-1) * a[..., 3] / 255
n = 0
for p in sorted(glob.glob(O + '/**/*.*', recursive=True)):
    if not p.endswith(('.dds', '.mix')): continue
    a, b = br(p), br(os.path.join(R, 'work', 'x', 'lng_us', os.path.relpath(p, O)) if 'nowloading' not in p else os.path.join(R, 'work', 'x', 'lng_fr', 'dds', 'h_b2_nowloading_fr.dds')); n += 1; r = [(k, int((a[i] > 110).sum()), int((b[i] > 110).sum())) for k, i in (('위', 0), ('아래', -1))]; r = [x for x in r if x[1] > x[2] + 1]
    m = os.path.basename(p); f = os.path.basename(os.path.dirname(p))
    if a.shape == (128, 512) and (f == 'messex_mix' or f == 'mess_mix' and m.startswith(('demo_r', 'sm_')) or m.startswith('tu_')) and not m.startswith('tu_ts_summary'):      # 대사 창 폭: 원본 여섯 언어 모두 오른끝 458 이하
        c = np.nonzero((a > 150).any(0))[0]; r += [('대사 창 밖', int(c[-1]))] if len(c) and c[-1] > 458 else []
    if r: print(os.path.relpath(p, O), r)
print(n, '장 검사')
