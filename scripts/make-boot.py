#!/usr/bin/env python3
"""PerleOS の boot.img を NEC 機用に組み替える (header v2)。
カーネルと ramdisk は PerleOS、DTB とセキュリティパッチの日付は NEC 純正の boot.img から取る。
使い方: make-boot.py PerleOSのboot.img NEC純正のboot.img 出力.img [自分でビルドした Image.gz]"""
import hashlib, struct, sys

def parts(path):
    b = open(path, 'rb').read(); assert b[:8] == b'ANDROID!', path
    ks, _, rs, _, ss, _, _, ps, ver, osv = struct.unpack('<10I', b[8:48])
    ro, = struct.unpack('<I', b[1632:1636]); ds, = struct.unpack('<I', b[1648:1652])
    assert ver == 2 and ss == 0 and ro == 0, f'{path}: 想定外の形式'
    up = lambda n: (n + ps - 1) // ps * ps
    k = ps; r = k + up(ks); d = r + up(rs)
    return b[:ps], b[k:k+ks], b[r:r+rs], b[d:d+ds], ps, osv

perle, nec, out = sys.argv[1:4]
head, kernel, ramdisk, _, page, osv = parts(perle)
_, _, _, dtb, _, nec_osv = parts(nec)
if len(sys.argv) > 4: kernel = open(sys.argv[4], 'rb').read()
assert kernel[:2] == b'\x1f\x8b', 'カーネルが gzip ではない'
h = bytearray(head)
h[8:12] = struct.pack('<I', len(kernel)); h[1648:1652] = struct.pack('<I', len(dtb))
h[44:48] = struct.pack('<I', osv & ~0x7ff | nec_osv & 0x7ff)   # 下位 11 ビットがパッチの年月
sha = hashlib.sha1()
for x in (kernel, ramdisk, b'', b'', dtb): sha.update(x); sha.update(struct.pack('<I', len(x)))
h[576:608] = sha.digest().ljust(32, b'\0')
pad = lambda x: x + b'\0' * (-len(x) % page)
open(out, 'wb').write(bytes(h) + pad(kernel) + pad(ramdisk) + pad(dtb))
print('OK', out)
