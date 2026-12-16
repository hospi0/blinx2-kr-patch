# -*- coding: utf-8 -*-
"""블링스 2 IPK1 묶음 — 머리 16B(IPK1, 정렬, 개수, 전체 크기) + 80B×개수(이름 64, 압축 1/0, 저장 크기, 위치, 원래 크기)"""
import ctypes, os, struct, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L = ctypes.CDLL(os.path.join(R, 'work', 'lzss.dll'))
def entries(d): return [(d[16 + 80 * i:80 + 80 * i].split(b'\0')[0].decode('cp932'),) + struct.unpack_from('<4I', d, 80 + 80 * i) for i in range(struct.unpack_from('<I', d, 8)[0])]
def unlz(b, n):
    o = ctypes.create_string_buffer(n); k = L.unlz(b, len(b), o, n); assert k == n, ('짧게 풀림', k, n); return o.raw
def enlz(b):
    o = ctypes.create_string_buffer(len(b) * 9 // 8 + 64); k = L.enlz(b, len(b), o); return o.raw[:k]
def read(d, e): n, c, cs, off, sz = e; b = d[off:off + cs]; return unlz(bytes(b), sz) if c else bytes(b)
def build(d, new, redo=False):
    """redo = 안 고친 압축 항목도 더 작아지면 다시 누름. d 에서 new={이름: 새 바이트} 만 바꿔 다시 짬. 배치 = 원본 순서·원본 정렬(머리 +4, 0 이면 붙여 쌓음). 같은 크기 이하면 제자리, 넘치면 뒤로 밀림"""
    al = struct.unpack_from('<I', d, 4)[0] or 1; E = entries(d); out = bytearray(d); order = sorted(range(len(E)), key=lambda i: E[i][3]); pos = E[order[0]][3]; o = bytearray(d[:pos])
    for k, i in enumerate(order):
        n, c, cs, off, sz = E[i]; nx = E[order[k + 1]][3] if k + 1 < len(order) else len(d)
        if n in new:
            b = new[n]; sz = len(b); b = enlz(b) if c else b; blk = b
            if c and len(b) >= sz: raise ValueError('압축이 더 큼 ' + n)
        elif redo and c:
            b = enlz(unlz(bytes(d[off:off + cs]), sz)); blk = b
            if len(b) >= cs: b = None; blk = d[off:nx]
        else: b = None; blk = d[off:nx]
        cs2 = len(b) if b is not None else cs; blk = blk + bytes(-len(blk) % al) if b is not None else blk
        struct.pack_into('<4I', o, 80 + 80 * i, c, cs2, len(o), sz); o += blk
    struct.pack_into('<I', o, 12, len(o)); return bytes(o)
if __name__ == '__main__':                                           # python tools/ipk.py <묶음.ipk> <출력 폴더>
    d = open(sys.argv[1], 'rb').read(); E = entries(d)
    for e in E:
        p = os.path.join(sys.argv[2], e[0].replace('\\', '/')); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(read(d, e))
    print(len(E), '개 →', sys.argv[2])
