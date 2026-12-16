# -*- coding: utf-8 -*-
"""블링스 2 한글 글 — 일본어판 기준, 용어·이름은 1편과 통일(블링스·탐탐단·시간의 결정). «/» = 줄바꿈"""
JUA, GOTH = 'Jua-Regular', 'NanumGothicExtraBold'
T = {}
def menu(n, txt): T['dds/' + n] = dict(fx='menu', font=GOTH, size=22, lines=[(11.5 + 25 * i, 'c', 128, s) for i, s in enumerate(txt)], maxw=176)
menu('h_b2_title_menu', ['스토리 모드', 'VS. 모드', 'VS. 플레이', '옵션', '게임 데모 보기'])
menu('h_b2_title_menu1', ['처음부터 하기', '이어서 하기', '게임 시작', '체험판 종료', '원정 준비'])
T['dds/h_b2_pressstart'] = dict(fx='press', font=GOTH, size=23, lines=[(12.5, 'c', 128, 'START 버튼을 누르세요')])
def bbs(k, s): q = s.split('/'); T['dds/bbs_title_words%02d' % k] = dict(fx='flat', color=(208, 121, 54), font=GOTH, size=20, lines=[(20 + 23 * i, 'c', 256, x) for i, x in enumerate(q)])
for k, s in enumerate(['스토리를 따라 진행하는 메인 모드야', '새 팀을 만들어 처음부터 게임을 시작해', '자, 게임을 시작하자', '게임 설정이나 컨트롤러 조작을 바꿀 수 있어', '게임을 이어서 할 수 있어', '다 함께 팀을 가져와서 대전하자!/최대 4명까지 참가할 수 있어',
    'Xbox의 다른 게임 데모를 볼 수 있어', '체험판을 종료할게', '다 함께 팀을 가져와서 대전하자!/최대 4명까지 참가할 수 있어', '정보를 메모리 유닛이나 Xbox 본체로 복사할 수 있어']): bbs(k, s)
def mv(n, s): q = s.split('/'); T['mvev/' + n] = dict(fx='sub', font=GOTH, size=25, lines=[(88 - 26 * (len(q) - 1 - i), 'g', 256, x) for i, x in enumerate(q)])
for l in '''mv_00_0001a=두목!정말 이런 곳에/보물이 있는 겁니까?
mv_00_0002a=잔말 말고 서둘러!
mv_00_0002b=예!
mv_00_0003a=두목!두목!/역시 돌아가자고요!
mv_00_0004a=왠지 불길한 예감이…
mv_00_0005a=시~끄러워!!/탐탐단이 겁먹으면 쓰냐!
mv_00_0006a=아……
mv_00_0007a=뭔가 굉장한 걸 찾아 버렸어!
mv_00_0008a=역시 뭔가 이상해!
mv_00_0009a=이런 시간의 결정은/본 적이 없어요.
mv_00_0009b=우리 같은 도둑단이/감당할 물건이 아니라고요!!
mv_00_0009c=뭐 이렇게 커다란 시간의 결정이…….'''.split('\n'): mv(*l.split('=', 1))

# ── 번역 파일(data/tr/<폴더>.txt: 판독 번호=글) + 판독 목록(work/read/<폴더>.tsv: 번호·이름) → 원본 배치에 맞춰 자동
import os, sys
_R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(_R, 'tools')); import numpy as _np, mix as _mix
_AF = os.path.join(_R, 'work', 'anchor.json'); import json as _js; _A = _js.load(open(_AF)) if os.path.exists(_AF) else {}; _AN = len(_A)
def anchor(p):
    k = os.path.relpath(p, _R).replace('\\', '/')
    if k not in _A: _A[k] = _anchor(p)
    return _A[k]
def _anchor(p):
    """'l'(왼쪽 정렬, x 기준) / 'g'(가운데 묶음) — 원본 그림의 글자 왼끝으로"""
    a = _np.asarray(_mix.load(p)).astype(int); v = (a[..., 3] > 150) & (a[..., :3].min(2) > 170); x = _np.nonzero(v.any(0))[0]; return a.shape[1], a.shape[0], int(x[0]) if len(x) else 999
OVR = {'mv_01_0004a': '알겠습니다!', 'ev_r03s04_01d': '알겠습니다!'}      # 원문 그림은 같아도(了解！) 말하는 이가 달라 말투를 따로 줌: CEO 에게 · 늦게 온 대원
def load_tr(f, d=None):
    d = d or f
    tr = {}
    for l in open(os.path.join(_R, 'data', 'tr', f + '.txt'), encoding='utf-8'):
        if '=' in l: k, s = l.rstrip('\n').split('=', 1); assert int(k) not in tr, (d, k); tr[int(k)] = s
    used = set()
    for l in open(os.path.join(_R, 'work', 'read', f + '.tsv'), encoding='utf-8'):
        k, n, _ = l.rstrip('\n').split('\t'); k = int(k)
        if k not in tr: continue
        used.add(k); n = n[:-3] if n.endswith('_jp') else n; q = OVR.get(n, tr[k]).split('/'); p = None
        for e in ('.dds', '.mix'):
            t = os.path.join(_R, 'work', 'x', 'lng_jp', d, n + '_jp' + e); p = t if os.path.exists(t) else p
        w, h, x0 = anchor(p); m = len(q); key = d + '/' + n
        if n.startswith('shp_mes'):                                 # 상점 대사: 검은 글자, 묶음째 한가운데·왼쪽 맞춤
            pt = 25 if m <= 4 or h == 256 else 24; T[key] = dict(fx='ink', font=GOTH, size=23 if m <= 4 or h == 256 else 22, lines=[(h / 2 + pt * (i - (m - 1) / 2), 'g', 128, s) for i, s in enumerate(q)], maxw=242); continue
        if 'panel' in n: T[key] = dict(fx='ink', font=GOTH, size=44, lines=[(127 + 48 * (i - (m - 1) / 2), 'c', 256, s) for i, s in enumerate(q)], maxw=470); continue
        if d == 'mgtu_mix' and n.startswith('mg_') and m > 1:         # 규칙·조건·랭크 판: 제목 24 + 작은 글 18
            rk = q[0] == '랭크'; T[key] = dict(fx='sub', font=GOTH, size=23, lines=[(16, 'l', 6, q[0])], sub=(18, [(43 + (25 if rk else 24) * i, 'l', 14 if rk else 6 + 10 * (s[0] == ' '), s.strip()) for i, s in enumerate(q[1:])])); continue
        if (w, h) == (256, 128): assert m <= 4, key; T[key] = dict(fx='sub', font=GOTH, size=20, lines=[(16 + 26 * i, 'l', 9, s) for i, s in enumerate(q)], maxw=242); continue
        if (w, h) == (512, 64): assert m <= 2; T[key] = dict(fx='sub', font=GOTH, size=24, lines=[(16 + 26 * i, 'l', 6, s) for i, s in enumerate(q)]); continue
        assert (w, h) == (512, 128) and m <= 3, (key, w, h, m)
        if x0 < 30 and not n.startswith('hnpc_'): T[key] = dict(fx='sub', font=GOTH, size=25, lines=[(44 + 26 * (i - (m - 1) / 2), 'l', 20, s) for i, s in enumerate(q)])
        else: T[key] = dict(fx='sub', font=GOTH, size=25, lines=[(88 - 26 * (m - 1 - i), 'g', 256, s) for i, s in enumerate(q)])
    assert used == set(tr), (d, '목록에 없는 번호', sorted(set(tr) - used)[:10])
def load_ex(d='messex_mix'):
    import glob, re
    for l in open(os.path.join(_R, 'data', 'tr', d + '.txt'), encoding='utf-8'):
        if l.startswith('#') or '=' not in l: continue
        n, s = l.rstrip('\n').split('=', 1); f = glob.glob(os.path.join(_R, 'work', 'x', 'lng_us', d, n + '_us_c*.mix')); assert len(f) == 1, n; m = re.search(r'_c(\d+)x(\d+)', f[0]); nx, ny = int(m[1]), int(m[2]) + 11
        T[d + '/' + os.path.basename(f[0])[:-4]] = dict(fx='sub', font=GOTH, size=25, lines=[(int(a), 'l', 20, b) for a, b in (q.split(':', 1) for q in s.split('|'))], name=(nx, ny))
for _d in ('mvev', 'mess_mix', 'mis_mix', 'mgtu_mix'):
    for _k in [k for k in T if k.startswith(_d + '/')]: del T[_k]
    load_tr(_d)
load_ex()
load_tr('shpmes', 'dds')
def load_sum():
    for l in open(os.path.join(_R, 'data', 'tr', 'summary.txt'), encoding='utf-8'):
        if l.startswith('#') or '=' not in l: continue
        k, v = l.rstrip('\n').split('=', 1); n = 'tu_ts_summary_%s_01%s' % (k[:2], k[2]); p = os.path.join(_R, 'work', 'x', 'lng_us', 'mgtu_mix', n + '_us.mix'); I = lambda q, y, x: [(y + 25 * i, 'l', x + 22 * (s[0] == ' '), s.strip()) for i, s in enumerate(q.split('/'))]
        if k[2] == 'a': big = [(24, 'l', 44, '이번 시험의 내용은:')]; sm = I(v, 58, 44) + [(145, 'r', 470, '시험 번호 %d/7' % (int(k[1])))]
        else:
            a = _np.asarray(_mix.load(p))[:, :27, 3] > 100; r = _np.nonzero(a.any(1))[0]; g = _np.split(r, _np.nonzero(_np.diff(r) > 6)[0] + 1); assert len(g) == 2, (k, [(x[0], x[-1]) for x in g]); hy = int(g[1].mean()) + 1; u, t = v.split('|')      # 번개 그림 둘째 = 힌트 줄
            big = [(23, 'l', 30, '축하한다.너는 %s시험을 무사히 통과했다.' % ('졸업 ' if k == '17b' else '이 ')), (hy, 'l', 30, '힌트:')]; sm = [(58, 'l', 30, '이번에 배운 것의 포인트:')] + I(u, 83, 30) + I(t, hy + 27, 30); assert 83 + 25 * (len(u.split('/')) - 1) < hy - 16, (k, '힌트와 겹침', hy)
        T['mgtu_mix/' + n] = dict(fx='sub', font=GOTH, size=21, lines=big, sub=(18, sm), strip=28)
load_sum()
# ── 흐르는 안내: 파일 이름 끝 숫자 = 글 폭(게임이 흘리는 길이) → 그 안에 들어가게
import glob as _gl, re as _re
def load_bbs():
    tr = dict((int(a), b) for a, b in (l.rstrip('\n').split('=', 1) for l in open(os.path.join(_R, 'data', 'tr', 'bbsex.txt'), encoding='utf-8') if '=' in l)); us = {_re.sub(r'_us_\d+$', '', os.path.basename(p)[:-4]): p for p in _gl.glob(os.path.join(_R, 'work', 'x', 'lng_us', 'bbsex', '*.dds'))}
    for l in open(os.path.join(_R, 'work', 'read', 'bbsex.tsv'), encoding='utf-8'):
        k, n, _ = l.rstrip('\n').split('\t'); n = _re.sub(r'_jp_\d+$', '', n); p = us[n]; w = int(p[-8:-4]); T['bbsex/' + os.path.basename(p)[:-4]] = dict(fx='flat', color=(57, 207, 8), font=GOTH, size=20, lines=[(19, 'l', 3, tr[int(k)])], maxw=w - 5)
load_bbs()
# ── 메뉴·장비(data/kr_menu.py): 줄 자리 = 원본 글 줄
import kr_menu as _m
def rowsof(p, fx):
    k = 'R:' + fx + os.path.relpath(p, _R).replace('\\', '/')
    if k not in _A:
        a = _np.asarray(_mix.load(p)).astype(int); v = (a[..., 3] > 100) & (True if fx == 'ink' else a[..., :3].max(2) > 130); r = _np.nonzero(v.sum(1) > 0)[0]; o = []
        for g in (_np.split(r, _np.nonzero(_np.diff(r) > 1)[0] + 1) if len(r) else []):
            if len(g) > 5: x = _np.nonzero(v[g[0]:g[-1] + 1].any(0))[0]; o.append([int(g[0]), int(g[-1]), int(x[0]), int(x[-1])])
        _A[k] = [a.shape[1], a.shape[0], o]
    return _A[k]
BADROW = []
def load_menu():
    for n, fx, size, al, q, o in _m.Q:
        p = os.path.join(_R, 'work', 'x', 'lng_us', 'dds', n + '_us.dds'); w, h, r = rowsof(p, fx); rj = rowsof(p.replace('lng_us', 'lng_jp').replace('_us.', '_jp.'), fx)[2]; m = len(q); a = 'g' if al == 'g' else al
        if 'y0' in o: ys = [o['y0'] + o['pitch'] * i for i in range(m)]
        elif o.get('mid'): ys = [h / 2 - .5 + o['pitch'] * (i - (m - 1) / 2) for i in range(m)]
        else:
            c = r if len(r) == m else rj if len(rj) == m else None
            if c is None: BADROW.append((n, m, [tuple(x) for x in r], [tuple(x) for x in rj])); continue
            ys = [(x[0] + x[1]) / 2 for x in c]
            if m > 2: f = _np.polyfit(range(m), ys, 1); ys = [float(f[0] * i + f[1]) for i in range(m)]      # 줄 간격이 고르므로 직선으로 맞춤(받침·아래 삐침 영향 없앰)
        x = o.get('x', {'l': min([t[2] for t in r] or [2]), 'r': max([t[3] for t in r] or [w - 3]) + 1, 'c': w / 2, 'g': w / 2}[al]); sp = dict(fx={'gray': 'flat', 'orange': 'flat', 'white': 'sub', 'gray2': 'gray2'}.get(fx, fx), font=GOTH, size=size, lines=[(y, a, x, s) for y, s in zip(ys, q) if s])
        if fx in ('gray', 'orange'): sp['color'] = (206, 203, 206) if fx == 'gray' else (208, 121, 54)
        if 'green' in o: sp['green'] = ys[o['green']]
        T['dds/' + n] = sp
    T['mess_mix/demo_change01'] = dict(fx='box', font=GOTH, size=48, lines=[(242, 'c', 328, '한편,그 무렵')]); T['mess_mix/demo_or_mis'] = dict(fx='sub', font=GOTH, size=21, lines=[(16, 'l', 4, '또는')])
load_menu()
if len(_A) != _AN and __import__('multiprocessing').current_process().name == 'MainProcess': _js.dump(_A, open(_AF, 'w'))
