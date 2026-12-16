# -*- coding: utf-8 -*-
"""원본 xiso → work/kr 그림을 lng_us.ipk(낱개 + 안쪽 묶음 사본)·lng_us.iph 에 넣고 default.xbe 2바이트(언어 고정·Z: 캐시 끔) + 구획 해시
  python tools/build_iso.py → 예행(메모리 조립·검산) · --write → work/build/ 이미지(★하스피 허락 받고)"""
import glob, hashlib, os, shutil, struct, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import ipk, xfs
import json; LIM = json.load(open(os.path.join(R, 'data', 'pack_limit.json'))); OVER = []; ROOM = []      # 안쪽 묶음 크기 한도 = 여섯 언어 중 가장 큰 것(게임이 한 버퍼에 읽음)
def xbe(d):
    B = struct.unpack_from('<I', d, 0x104)[0]; h = struct.unpack_from('<I', d, 0x120)[0] - B; va, vs, ra, rs = struct.unpack_from('<4I', d, h + 4); o = bytearray(d)
    for a, old, new, why in ((0x5FAC8, '4883f805773f', '4883f805eb3f', '본체 언어 무시 → 늘 us(=한글)'), (0x166C87, '487407487504', '48740748eb04', '둘째 언어 검사도 일본어 아님으로'), (0x1B910F, '39bc242c0200007476', '39bc242c020000eb76', 'Z: 에 남은 옛 묶음 안 읽음')):
        p = ra + a - va; assert d[p:p + len(old) // 2].hex() == old, (hex(a), d[p:p + 9].hex()); o[p:p + len(new) // 2] = bytes.fromhex(new)
    o[h + 36:h + 56] = hashlib.sha1(struct.pack('<I', rs) + o[ra:ra + rs]).digest(); return bytes(o)
def pack(d):
    E = {e[0]: e for e in ipk.entries(d)}; new = {}; kr = os.path.join(R, 'work', 'kr')
    for p in glob.glob(os.path.join(kr, '*', '*')): n = 'lng_us\\' + os.path.relpath(p, kr); assert n in E, n; new[n] = open(p, 'rb').read(); assert len(new[n]) == E[n][4] or os.path.basename(p) == 'h_b2_nowloading_us.dds' and len(new[n]) == 8320, n      # 불러오는 중만 다른 네 언어와 같은 256×32
    c = 0; nest = {}
    for n, e in E.items():
        if n.endswith('.ipk'):
            q = ipk.read(d, e); inn = {x[0]: new[x[0]] for x in ipk.entries(q) if x[0] in new}
            if inn: nest[n] = ipk.build(q, inn); nest[n] = ipk.build(q, inn, True) if len(nest[n]) > LIM[n] - 20000 else nest[n]; c += len(inn); OVER.extend([(n, len(nest[n]) - LIM[n])] if len(nest[n]) > LIM[n] else []); ROOM.append((LIM[n] - len(nest[n]), n))
    o = ipk.build(d, {**new, **nest}); chk = {e[0]: ipk.read(o, e) for e in ipk.entries(o)}
    for n in E: assert chk[n] == new.get(n, nest.get(n, None) or ipk.read(d, E[n])), n
    for n in nest: assert all(ipk.read(chk[n], x) == new.get(x[0], None) or x[0] not in new for x in ipk.entries(chk[n]))
    return o, len(new), c, len(nest)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); f = open(xfs.ISO, 'rb'); F = {n: (s, z) for n, s, z in xfs.walk(f)}; rd = lambda n: (f.seek(F[n][0] * 2048), f.read(F[n][1]))[1]
    d = rd('lng_us.ipk'); o, a, b, c = pack(d); s, z = F['lng_us.ipk']; nxt = min(v[0] for v in F.values() if v[0] > s); room = (nxt - s) * 2048; print('그림 %d장 + 묶음 속 사본 %d장(묶음 %d개) · lng_us.ipk %d → %d (자리 %d)' % (a, b, c, len(d), len(o), room))
    hl = F['lng_us.iph'][1]; assert rd('lng_us.iph') == d[:hl]; P = {'lng_us.ipk': o, 'lng_us.iph': o[:hl], 'default.xbe': xbe(rd('default.xbe'))}
    print('묶음 한도: 넘침', OVER or '없음', '· 여유 작은 순', [(r, n[7:]) for r, n in sorted(ROOM)[:6]]); assert not OVER or '--write' not in sys.argv, '묶음이 한도를 넘음'
    if '--write' in sys.argv:
        dst = os.path.join(R, 'work', 'build', os.path.basename(xfs.ISO)); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(xfs.ISO, dst)
        with open(dst, 'r+b') as g:
            for n, v in P.items():
                s, z = F[n]
                if len(v) <= ((min([t[0] for t in F.values() if t[0] > s] or [1 << 40]) - s) * 2048): g.seek(s * 2048); g.write(v + bytes(-len(v) % 2048)); t = s
                else: g.seek(0, 2); t = g.tell() // 2048; assert g.tell() % 2048 == 0; g.write(v + bytes(-len(v) % 2048))      # 자리가 모자라면 이미지 끝에
                if (t, len(v)) != (s, z):                         # 폴더 항목(시작 섹터·크기)
                    f.seek(0x10000 + 20); rs, rz = struct.unpack('<II', f.read(8)); f.seek(rs * 2048); D = f.read(rz); i = D.index(bytes([len(n)]) + n.encode()) - 13; assert struct.unpack_from('<II', D, i + 4) == (s, z); g.seek(rs * 2048 + i + 4); g.write(struct.pack('<II', t, len(v))); print('  %s 섹터 %d → %d 크기 %d → %d' % (n, s, t, z, len(v)))
        g = open(dst, 'rb'); H = {n: (s, z) for n, s, z in xfs.walk(g)}; assert H.keys() == F.keys()
        for n in F:
            g.seek(H[n][0] * 2048); want = P.get(n)
            if want is not None: assert g.read(H[n][1]) == want, n
            else:
                assert H[n] == F[n]; f.seek(F[n][0] * 2048); k = F[n][1]
                while k: u = min(k, 1 << 24); assert f.read(u) == g.read(u), n; k -= u
        h = hashlib.md5(); g.seek(0)
        for x in iter(lambda: g.read(1 << 24), b''): h.update(x)
        print('→', dst, os.path.getsize(dst), 'md5', h.hexdigest(), '· 나머지 파일 모두 원본과 같음')
