#!/usr/bin/env python3
"""A/B OTA (full) の payload.bin からパーティションイメージを取り出し、マニフェストの SHA-256 と照合する。
使い方: extract-payload.py OTA.zip 出力先"""
import bz2, hashlib, lzma, os, struct, sys, zipfile
from concurrent.futures import ProcessPoolExecutor

def varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1; r |= (c & 127) << s; s += 7
        if c < 128: return r, i

def fields(b):
    i = 0; out = {}
    while i < len(b):
        k, i = varint(b, i); f, w = k >> 3, k & 7
        if w == 0: v, i = varint(b, i)
        elif w == 2: n, i = varint(b, i); v = b[i:i+n]; i += n
        elif w == 5: v = b[i:i+4]; i += 4
        elif w == 1: v = b[i:i+8]; i += 8
        else: raise ValueError(f'wire type {w}')
        out.setdefault(f, []).append(v)
    return out

one = lambda m, f, d=0: m.get(f, [d])[0]

def extract(job):
    path, base, blk, part, outdir = job
    p = fields(part); name = one(p, 1).decode(); info = fields(one(p, 7)); size = one(info, 1)
    dst = os.path.join(outdir, name + '.img'); kinds = {}
    with open(path, 'rb') as f, open(dst, 'wb') as o:
        o.truncate(size)
        for raw in p.get(8, []):
            op = fields(raw); t = one(op, 1); kinds[t] = kinds.get(t, 0) + 1
            ext = [fields(e) for e in op.get(6, [])]
            if t in (6, 7): continue            # ZERO / DISCARD: truncate 済みで 0
            f.seek(base + one(op, 2)); d = f.read(one(op, 3))
            if op.get(8) and hashlib.sha256(d).digest() != op[8][0]: raise SystemExit(f'{name}: data hash NG')
            if t == 0: pass
            elif t == 1: d = bz2.decompress(d)
            elif t == 8: d = lzma.decompress(d)
            else: raise SystemExit(f'{name}: 未対応の操作 {t}')
            i = 0
            for e in ext:
                n = one(e, 2) * blk; o.seek(one(e, 1) * blk); o.write(d[i:i+n]); i += n
    h = hashlib.sha256()
    with open(dst, 'rb') as f:
        while c := f.read(1 << 22): h.update(c)
    ok = h.digest() == one(info, 2, b'')
    return f'{name:12} {size:>11} ops={kinds} {"SHA-256 OK" if ok else "SHA-256 不一致"}', ok

def main():
    path, outdir = sys.argv[1:3]; os.makedirs(outdir, exist_ok=True)
    with zipfile.ZipFile(path) as z:
        zi = z.getinfo('payload.bin'); assert zi.compress_type == 0, 'payload が圧縮されている'
    with open(path, 'rb') as f:
        f.seek(zi.header_offset); h = f.read(30); a, b = struct.unpack('<HH', h[26:30])
        start = zi.header_offset + 30 + a + b; f.seek(start)
        magic, ver, mlen, slen = struct.unpack('>4sQQI', f.read(24)); assert magic == b'CrAU' and ver == 2
        man = fields(f.read(mlen))
    base = start + 24 + mlen + slen; blk = one(man, 3, 4096)
    print('minor_version', one(man, 12), 'block', blk)
    with ProcessPoolExecutor(6) as ex:
        res = list(ex.map(extract, [(path, base, blk, p, outdir) for p in man[13]]))
    print('\n'.join(r[0] for r in res)); sys.exit(0 if all(r[1] for r in res) else 1)

if __name__ == '__main__': main()
