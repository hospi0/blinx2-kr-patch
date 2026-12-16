# -*- coding: utf-8 -*-
r"""무늬 있는 단추·간판의 글자 바꾸기 — 여섯 언어판으로 글자 없는 바탕을 만들고(모두 글자가 닿은 곳은 같은 줄의 깨끗한 화소로 이음) 한글을 얹음
  python tools/kart.py [이름…] → work/kr/ · 확인판 work/bg/art.png(영어·바탕·한글)"""
import os, sys, warnings
import cv2, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kimg as K, kcomp as C, mix
CR, BK, GY, WH = (214, 206, 190), (0, 0, 0), (206, 203, 206), (255, 255, 255); S = {}
def D(n, size, rows, col=GY, st=BK, sw=2, al='c', **o):                       # rows = [(x, y, 글)…]  st=None 이면 테두리 없음
    S[n] = dict(size=size, rows=rows, col=col, st=st, sw=sw, al=al, **o)
R = lambda x, y, p, t: [(x, y + p * i, s) for i, s in enumerate(t.split('/')) if s]
for f, c, s in (('swe', CR, (110, 60, 20)), ('tom', BK, (190, 190, 190))):
    for k, t in {'01': '결정/취소/섞기/끝내기/주문/모드 변경/미션/옵션/팔기/돌아가기', '02': '전환/삭제/지우기/정산/결제', '03': '조작 설명/선택/상태 보기/상태 닫기', '04': '지도/건너뛰기/참가'}.items(): D('com_button%s_%s' % (k, f), 18, R(38, 11.5, 24, t), c, s, 1 if f == 'swe' else 2, maxw=68)      # 오른쪽은 A·B·X·Y 아이콘이 덮음(실기)
    g = R(47, 16, 32, '재킷/바지/부츠/%s/장갑/액세서리/무기/아이템' % ('고글' if f == 'swe' else '안경')) + R(143, 16, 32, '파워 업/유니폼/보디/끝내기/%s/전차 부품/카트리지/%s' % (('금속', '피어스') if f == 'swe' else ('모자', '헬멧')))
    D('com_which_' + f, 22, g, BK, None, maxw=88); D('gal_which_' + f, 22, R(47, 16, 32, '보디/하체/헤드/장식') + [(143, 16, '카트리지')], BK, None, maxw=88)
D('pause_banner01_swe', 19, R(128, 12, 24, '게임 계속하기/라운드 다시 하기/타임 팩토리로 돌아가기/탐탐단 모드로/타이틀로 돌아가기')); D('pause_banner01_tom', 19, R(128, 12, 24, '게임 계속하기/라운드 다시 하기/탐탐 본부로 돌아가기/타임 스위퍼 모드로/타이틀로 돌아가기'))
for f in ('swe', 'tom'): D('pause_banner02_' + f, 19, R(128, 12, 24, '게임 계속하기/미니게임 다시 하기/미니게임 그만두기//타이틀로 돌아가기')); D('pause_banner03_' + f, 19, [(128, 12, '대기실로 돌아가기')])
B3 = lambda t: R(192, 39, 80, t)                                        # 512 폭 단추 세 개
for n, t in {'nek_select_swe': '메달 컬렉션/보너스 보기/전당 입성', 'nek_select_tom': '메달 컬렉션/보너스 보기/전당 입성', 'sav_select00': '1P 모드/2P 모드', 'sav_select01': '나들이 팩 만들기/나들이 되돌리기', 'sav_select02': '스페셜리스트 모드/노비스 모드', 'shp_sellbuy_swe': '사기/팔기/형님과 이야기', 'shp_sellbuy_tom': '사기/팔기/아저씨와 이야기', 'slc_autocustom_swe': '커스텀 셀렉트/오토 셀렉트', 'slc_autocustom_tom': '커스텀 셀렉트/오토 셀렉트',
    'vs_select01': '팀 선택/컨트롤러 설정/설정 끝내기', 'vs_select02': '다시 싸우기/설정 바꿔 싸우기/그만두기', 'vs_select03': '전차 선택', 'vs_select04': '팀 설정/핸디캡 설정/임시 로커 룸', 'gal_sortie_swe': '출격 준비/커스터마이즈', 'gal_sortie_tom': '출격 준비/커스터마이즈'}.items(): D(n, 46, B3(t), CR, BK, 5, maxw=345)
D('gal_colordecal__swe', 22, R(64, 14, 31.5, '색칠/엠블럼'), BK, (200, 200, 200)); D('gal_colordecal__tom', 22, R(64, 14, 31.5, '색칠/엠블럼'))
for n, t, x in (('combo', '콤보 카트리지', 205), ('packL', '청소기 팩 XL', 202), ('packM', '청소기 팩 L', 206), ('packS', '청소기 팩 M', 205), ('silincer', '소음기', 205), ('site', '레이저 사이트', 205), ('stock', '예비 탄창', 201)): D('equip_custom_' + n, 17, [(x, 20, t)], GY, None, al='r')
D('opt_arrenjiment_midasi01', 20, R(4, 12, 25, '컨트롤러 설정/음량 밸런스/언어 설정/난이도 설정/모두 처음 값으로'), al='l'); D('vs_title01', 24, [(230, 11.5, '전체 규칙 설정')], al='r'); D('vs_title02', 24, [(230, 11.5, '상세 설정')], al='r')
D('sav_modeselect_mu', 19, R(64, 20.5, 32, '만들기/되돌리기'), BK, None); D('sav_modeselect_sl', 19, R(64, 20.5, 32, '세이브/로드'), BK, None)
D('shp_Badjustment', 27, [(84, 51, '매각')], BK, (225, 190, 120), circle=(84, 51, 31)); D('shp_Bpayment', 27, [(84, 51, '결제')], BK, (225, 190, 120), circle=(84, 51, 31)); D('shp_Bexit', 29, [(76, 53, '나가기')], (205, 85, 60), (240, 205, 200)); D('shp_sentaku_tyuu', 34, [(128, 32, '세탁 중')], (75, 190, 215), (25, 70, 95))
D('shp_Border', 24, [(54, 63, '주문')], CR, None, rot=50); D('shp_Bsell', 24, [(57, 60, '팔기')], CR, None, rot=50); D('shp_Bsoldout', 27, [(66, 51, '품절')], CR, None, rot=50)
for f in ('swe', 'tom'): D('shp_wallet_' + f, 18, [(66, 26, '합계'), (66, 57, '지갑 속')], BK, None, al='l')
D('slc_keyboard_sozai', 18, R(32, 12, 22, '전환/삭제/끝내기'), GY, None, maxw=58, y1=66); D('slc_keyboard_soza02', 18, R(32, 11.5, 22, '지우기/모두 지움/돌아가기/취소'), GY, None, maxw=60)
D('nek_movies_title01_swe', 20, R(230, 12, 25, '무비 01/무비 02/무비 03/무비 04/캐릭터 01/몬스터/엔딩/월드 01//다음'), al='r', rmax=1); D('nek_movies_title01_tom', 20, R(230, 12, 25, '웃긴 무비 01/웃긴 무비 02/웃긴 무비 03/웃긴 무비 04/캐릭터 02/무비/V.S./월드 02//다음'), al='r', rmax=1)
D('nek_movies_title02_swe', 18, R(230, 12, 25, '프롤로그/라스보스/경보!/탐탐단의 통신/엔딩/에필로그/브로마이드/레전드/스페셜/이전'), al='r', rmax=1); D('nek_movies_title02_tom', 18, R(230, 12, 25, '오프닝/프롤로그/시작의 세계로/-/엔딩/에필로그/브로마이드/위성 레이저/스페셜/이전'), al='r', rmax=1)
D('nek_banner01', 16, R(128, 9, 18, '아트 컬렉션 획득!/무비 컬렉션 획득!'), GY, None); D('nek_member_status', 15, [(142, 75, '연계치'), (37, 100, '랭크')], GY, None, y1=110); D('slc_member_status', 15, [(142, 75, '연계치'), (142, 98, '세탁 지수'), (37, 101, '랭크')], GY, None, y1=110)
D('res_result_banner01', 20, R(235, 10, 30, '클리어 타임/보너스/이번 수입/전체 수입/총 소지금/발견한 비밀'), GY, None, al='r', y1=175); D('res_result_banner02', 19, R(8, 10, 24, '라이프:/아이템:/잡동사니:/시간 조작:/크리스탈:/남은 탄:/클리어:/골드:'), GY, None, al='l', x1=160)
D('gal_taiki', 27, [(128, 33, '출격 준비')], (205, 225, 190), (50, 95, 30))
D('vs_load', 23, [(256, 15, '세이브 데이터에서 팀 읽기')], GY, BK, 1); D('vs_load_odekake', 23, [(256, 15, '나들이 팩에서 팀 읽기')], GY, BK, 1); D('vs_no_tank', 23, [(256, 15, '전차를 쓸 수 없음')], GY, BK, 1); D('vs_side_guest', 23, [(256, 15, '게스트 팀 선택')], GY, BK, 1); D('vs_side_swe', 23, [(256, 15, '타임 스위퍼 게스트 팀 선택')], (160, 235, 110), (30, 80, 10), 1); D('vs_side_tom', 23, [(256, 15, '탐탐단 게스트 팀 선택')], (240, 150, 150), (110, 20, 25), 1)
D('vs_pressstart', 23, [(256, 15, 'START 버튼을 누르세요')], (240, 225, 225), (150, 30, 40), 1); D('vs_waiting', 23, [(256, 15, '잠시 기다려 주세요')], (240, 225, 225), (150, 30, 40), 1); D('vs_port', 22, [(102, 13, '컨트롤러 단자')], GY, None, x1=198); D('bookmark', 20, [(64, 15.5, '체크포인트')], (250, 225, 225), (130, 15, 20)); D('h_b2_nowloading', 22, [(8, 13, '불러오는 중…')], WH, BK, 1.5, al='l', big='fr')     # us 는 256×16(세로로 눌림) → 프·독·이·스판과 같은 256×32 로
import plate as PL
PN = {}
FULL = [(0, 999, 0, 999)]
for _n in ('vs_load', 'vs_load_odekake', 'vs_side_guest', 'vs_side_swe', 'vs_side_tom', 'vs_pressstart', 'vs_waiting', 'h_b2_nowloading', 'nek_banner01'): S[_n]['clear'] = FULL
S['vs_no_tank']['clear'] = [(0, 32, 172, 340)]; S['vs_port']['clear'] = [(0, 32, 0, 200)]; S['shp_sentaku_tyuu']['clear'] = [(0, 64, 62, 198)]; S['res_result_banner01']['clear'] = [(0, 178, 0, 236)]; S['res_result_banner02']['clear'] = [(0, 256, 0, 165)]
S['nek_member_status']['clear'] = [(64, 87, 60, 188), (90, 109, 10, 66)]; S['slc_member_status']['clear'] = [(64, 87, 60, 200), (87, 109, 106, 200), (90, 109, 10, 66)]
D('equip_Sboard_icon', 17, R(32, 11, 22, '예/아니요'), GY, None, black=1); D('mis_getmedal00', 22, [(128, 16, '메달 발견!')], (110, 225, 10), (35, 85, 5), 2, dir='mis_mix'); D('mis_getmedal01', 20, [(128, 16, '이런,겹쳤네…')], (95, 200, 220), (20, 65, 90), 2, dir='mis_mix', clear=FULL)
for _n, _t, _x, _z in (('com_leader01', '리더 전용', 66, 16), ('com_vs01', 'VS 전용', 66, 16), ('com_weapon01', '무기2 전용', 70, 16)): D(_n, _z, [(_x, 12.5, _t)], GY, None, maxw=80, fill=(5, 21, 31, 112))
for _t, _c, _s in (('swe', BK, None), ('tom', GY, BK)): D('slc_board_' + _t, 22, R(112, 113.5, 31.5, '색과 무늬/엠블럼 무늬/바탕 무늬/색1/색2'), _c, _s, col0=(98, 256, 30, 195))
D('gal_edit01_tom', 22, [(113, 19.5, '상태')], GY, BK, 2, clear=FULL); D('shp_sellbuy', 46, B3('사기/팔기/나가기'), CR, BK, 5, maxw=345)
D('nek_bar_dendou1', 14, R(62, 7, 16, '승:/패:'), GY, None, al='r', clear=FULL); D('equip_life', 16, [(2, 10.5, '라이프:')], GY, None, al='l', clear=FULL, maxw=60); D('slc_exibition_bbs_words01', 25, [(5, 17, '대전 준비를 하세요')], (49, 203, 16), None, al='l', clear=FULL, maxw=198)
def pl(k): PN[k] = PN.get(k) if k in PN else np.load(os.path.join(PL.P, k + '.npy')); return PN[k]
REF = dict(orange=(172, 125, 20), blue=(15, 105, 180), red=(165, 40, 30), green=(80, 155, 45), pink=(185, 35, 60), teal=(35, 155, 125))
def exitbox(h, w):
    f = 8; im = Image.new('L', (w * f, h * f)); d = ImageDraw.Draw(im); P = [(33, 44), (37, 44), (37, 64), (114, 64), (117, 52), (140, 75), (39, 75), (33, 69)]; d.polygon([(x * f, y * f) for x, y in P], fill=255); d.rectangle([33 * f, 39 * f, 36 * f, 41 * f], fill=255); m = np.asarray(im.resize((w, h), Image.BOX)).astype(np.float32) / 255
    e = np.clip(K.G(cv2.dilate(m, np.ones((3, 3), np.uint8)), .5) * 1.1, 0, 1); a = e; o = np.zeros((h, w, 4), np.float32); o[..., :3] = (205 * np.clip(e - m, 0, 1))[..., None]; o[..., 3] = a * 255; return o
def background(n, us, sp):
    """글자 없는 바탕 = work/plate 의 공용 판을 줄마다 깖(알파 곱한 값)"""
    o = PL.pm(us); h, w = us.shape[:2]; t = n[-3:]
    if sp['size'] == 46:                                           # 지퍼 단추
        for i in range(h // 80):
            m = np.median(o[80 * i + 8:80 * i + 24, 10:370, :3].reshape(-1, 3), 0)
            if m.sum() > 60: o[80 * i:80 * i + 80, :388] = pl('zip_' + min(REF, key=lambda c: np.abs(m - REF[c]).sum()))
    elif n.startswith('com_button'):
        for x, y, s in sp['rows']: i = int(y // 24); o[24 * i:24 * i + 24, :100] = pl('btn_' + t)
    elif n.startswith('pause'):
        for x, y, s in sp['rows']: i = int(y // 24); o[24 * i:24 * i + 24] = pl('pause_' + t)
    elif 'which' in n:
        for x, y, s in sp['rows']: i = int(y // 32); c = 96 * int(x // 96); o[32 * i:32 * i + 32, c:c + 96] = pl('cell_' + t)
    elif n.startswith('sav_modeselect'):
        for i in (0, 1): o[32 * i:32 * i + 32] = pl('slant')
    elif n.startswith('shp_wallet'): o = pl('wallet').copy()
    elif n in ('shp_Border', 'shp_Bsell'): x = o[18:40, 98:126].copy(); o = pl('band').copy(); o[18:40, 98:126] = x if n == 'shp_Border' else o[18:40, 98:126]
    elif n == 'shp_Bsoldout': o = pl('sold').copy()
    elif n == 'bookmark': o = pl('mark').copy()
    elif n.startswith('vs_title'): o = pl('title').copy()
    elif n == 'opt_arrenjiment_midasi01':
        for i in range(5): o[25 * i:25 * i + 25] = pl('midasi')
    elif n.startswith('nek_movies'):                               # 검은 막대: 글 없는 세로줄(x=30)로 채움
        c = o[:25, 30:31].copy()
        for i in range(9): o[25 * i:25 * i + 25, :230] = c
        o[225:250, 30:230] = o[225:250, 30:31]
    elif n.startswith('gal_colordecal'): o[:, 6:122] = o[:, 4:5]
    elif n.startswith('slc_keyboard'): y = sp.get('y1', 88); q = o[:y]; q[q[..., :3].max(-1) > 12] = (0, 0, 0, 255)
    elif n.startswith('equip_custom'): a = us[..., 3].max(0); x = 203 if n.endswith('packL') else max(x for x in range(190, 226) if a[x] < 12); o[:, :x] = 0
    elif n == 'shp_Bexit': o = exitbox(h, w)
    elif 'circle' in sp: cx, cy, cr = sp['circle']; yy, xx = np.mgrid[:h, :w]; aa = np.clip(cr + .5 - np.hypot(xx - cx, yy - cy), 0, 1)[..., None]; c = np.median(us[cy - cr + 6:cy - cr + 12, cx - 6:cx + 6].reshape(-1, 4), 0); o = np.concatenate([np.tile(c[:3], (h, w, 1)) * aa, aa * c[3]], -1).astype(np.float32)
    elif 'fill' in sp: 
        sat = [(lambda a: (a[..., :3].max(-1) - a[..., :3].min(-1) > 28) & (a[..., 3] > 90))(PL.img(k, 'us')) for k in ('com_leader01', 'com_vs01', 'com_weapon01')]; me = sat[('com_leader01', 'com_vs01', 'com_weapon01').index(n)]; z = np.median(o[me], 0); U = np.sum(sat, 0) >= 2
        for y in range(h):                                         # 줄마다 테두리 안쪽(세 표시판에서 함께 색이 있는 왼끝~오른끝)만 채움
            c = np.nonzero(U[y])[0]
            if len(c) <= 20: continue
            v = PL.img('com_vs01', 'us')[y, :, 0]; e = next(x for x in range(94, 128) if v[x] > 45) - 1      # 오른쪽 = VS 표시판(글이 짧음)에서 흰 테두리 바로 앞
            o[y, c[0]:e] = z
            if n != 'com_vs01':                                   # 테두리 자체도 공용: 글자가 닿은 흰 선은 VS 표시판의 선으로
                t = PL.pm(PL.img('com_vs01', 'us'))[y]; g = np.arange(e, min(e + 6, 128)); g = g[t[g, :3].max(-1) - t[g, :3].min(-1) < 28]; o[y, g] = t[g]
    elif 'col0' in sp: y0, y1, x0, x1 = sp['col0']; o[y0:y1, x0:x1] = o[y0:y1, x0 - 4:x0 - 3]
    elif sp.get('black'): o[o[..., :3].max(-1) > 12] = (0, 0, 0, 255)
    elif n == 'mis_getmedal00':
        for y in range(h): o[y, 40:217] = np.linspace(o[y, 38], o[y, 218], 177)
    elif n == 'gal_taiki': o = PL.mode(np.stack([PL.pm(PL.img(n, l)) for l in PL.LG]))[0]; o[20:46] = 0
    else:
        for y0, y1, x0, x1 in sp['clear']: o[y0:y1, x0:x1] = 0     # 투명 바탕 위 글자
    if sp['size'] == 46: q = PL.pm(us); o[:, :3] = q[:, :3]          # 단추 바깥 테두리 세로줄은 원본대로
    return PL.un(o)
def make(n):
    sp = S[n]; fd = sp.get('dir', 'dds'); ext = '.dds' if fd == 'dds' else '.mix'; us = PL.img(n, sp.get('big', 'us')) if fd == 'dds' else np.asarray(mix.load(os.path.join(C.X, 'lng_us', fd, n + '_us.mix'))).astype(np.float32); bg = background(n, us, sp); h, w = us.shape[:2]; rows = sp['rows']; f = lambda rs, W, H: K.mask(W, H, dict(font=K.kr_text.GOTH, size=sp['size'], lines=[(y, sp['al'], x, s) for x, y, s in rs], rects=[], pitch=0, edge=sp['sw'] if sp['st'] else 1, maxw=sp.get('maxw', w - 4)))
    if 'rot' in sp: x, y, s = rows[0]; m = f([(64, 32, s)], 128, 64); M = cv2.getRotationMatrix2D((64, 32), sp['rot'], 1); M[:, 2] += (x - 64, y - 32); m = cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_CUBIC).clip(0, 1)
    elif sp.get('rmax'):                                           # 영화 목록: 글은 오른쪽 맞춤, 아이콘은 떼어 한글 바로 왼쪽으로 옮김
        m = np.zeros((h, w), np.float32)
        for x, y, s in rows:
            r = f([(x, y, s)], w, h); m = np.maximum(m, r); i = int(y // 25)
            if i == 9 or s == '-': continue
            v = (us[25 * i + 2:25 * i + 23, :, :3].max(-1) > 120).any(0); c = np.nonzero(v)[0]; c = c[c > 20]; q = [(c[k + 1] - c[k], -k) for k in range(len(c) - 1) if c[k] < c[0] + 42]; e = c[-max(q)[1]]; a, b = c[0] - 2, e + 3; L = np.nonzero(r.max(0) > .2)[0][0]; z = L - 5 - (b - a); bg[25 * i:25 * i + 25, z:z + b - a] = us[25 * i:25 * i + 25, a:b]
    else: m = f(rows, w, h)
    full = lambda c: np.tile(np.float32(c), (h, w, 1)); c, a = bg[..., :3], bg[..., 3] / 255
    if sp['st'] is not None: k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(2 * sp['sw']) + 1,) * 2); c, a = K.over(full(sp['st']), np.clip(K.G(cv2.dilate(m, k), .55) * 1.05, 0, 1), c, a)
    c, a = K.over(full(sp['col']), m, c, a); img = np.dstack([c.clip(0, 255), a.clip(0, 1) * 255]).round().astype(np.uint8); p = os.path.join(C.X, 'lng_' + sp.get('big', 'us'), fd, n + '_' + sp.get('big', 'us') + ext); o = os.path.join(K.O, fd, n + '_us' + ext); open(o, 'wb').write(C.encode(p, img, us.astype(np.uint8), sp['col'] if 'clear' in sp and sp['st'] is None else None)); return us.astype(np.uint8), bg.astype(np.uint8), np.asarray(mix.load(o))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); T = []
    for n in sys.argv[1:] or S:
        try: T.append((n, make(n)))
        except Exception as e: print('실패', n, type(e).__name__, e)
    y = [0, 0, 0]; W = 3 * 170 + 8; H = 4000; sh = Image.new('RGB', (W * 3, H), (20, 20, 20)); d = ImageDraw.Draw(sh)
    for n, r in T:
        c = y.index(min(y)); z = min(1, 168 / r[0].shape[1]); hh = int(r[0].shape[0] * z); d.text((c * W, y[c]), n, fill=(255, 255, 0))
        for j, a in enumerate(r): im = Image.fromarray(a); g = Image.new('RGBA', im.size, (70, 80, 105, 255)); g.alpha_composite(im); sh.paste(g.convert('RGB').resize((int(im.width * z), hh), Image.LANCZOS), (c * W + j * 170, y[c] + 12))
        y[c] += hh + 16
    sh.crop((0, 0, W * 3, max(y))).save(os.path.join(K.R, 'work', 'bg', 'art.png')); print(len(T), '장', max(y), K.SQ)
