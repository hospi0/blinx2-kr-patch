# -*- coding: utf-8 -*-
"""MIXF(+0x18 텍스처 수, 이름 → 0x800 부터 XPR0) 글 그림 읽기. tex(바이트) → (PIL RGBA, 형식, 자료 위치) · DDS 도 열어 줌"""
import io, struct
from PIL import Image
def dds(fc, w, h, body): return b'DDS ' + struct.pack('<7I44x', 124, 0x81007, h, w, len(body), 0, 0) + struct.pack('<2I4s5I', 32, 4, fc, 0, 0, 0, 0, 0) + struct.pack('<5I', 0x1000, 0, 0, 0, 0) + body
def tex(d):
    x = d.find(b'XPR0'); tot, hs = struct.unpack_from('<2I', d, x + 4); f = struct.unpack_from('<I', d, x + 24)[0]; cf = f >> 8 & 255; w, h = 1 << (f >> 20 & 15), 1 << (f >> 24 & 15)
    fc, bpp = {0x0C: (b'DXT1', 8), 0x0E: (b'DXT3', 16), 0x0F: (b'DXT5', 16)}[cf]; o = x + hs; return Image.open(io.BytesIO(dds(fc, w, h, d[o:o + w * h * bpp // 16]))).convert('RGBA'), fc.decode(), o
def load(p):
    d = open(p, 'rb').read(); return Image.open(io.BytesIO(d)).convert('RGBA') if d[:4] == b'DDS ' else tex(d)[0]
