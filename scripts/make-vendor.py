#!/usr/bin/env python3
"""PerleOS の vendor.img を NEC 機用に直す。元のイメージは変更しない。
  1. タッチ・GPU などのファームウェアのうち、NEC 純正と違うものを純正に差し替える
  2. センサーの軸を 90 度回す (自動回転のずれ)
  3. --disable-pen を付けたときだけ、ペン入力を Android に無視させる
使い方: make-vendor.py PerleOSのvendor.img NEC純正のvendor.img 出力.img [--disable-pen]
必要なもの: e2fsprogs (debugfs, e2fsck)"""
import json, os, re, shutil, subprocess, sys, tempfile

FIRMWARE = re.compile(r'(goodix_|a615_zap\.|ipa_fws\.|widevine\.)')
ORIENT = {  # センサー側の軸 -> 出力側の軸
    'sdmmagpie_bmi160_0.json': {'x': '-y', 'y': '+x'},
    'sdmmagpie_mmc5603x_0.json': {'x': '+y', 'y': '-x'},
}
VER = '2'   # persist に保存済みの値 (0) より大きくないと読み込まれない
os.environ['PATH'] += ':/usr/sbin:/sbin'

def dbg(img, cmd): return subprocess.run(['debugfs', '-R', cmd, img], capture_output=True).stdout
def names(img, d): return {l.split('/')[5] for l in dbg(img, f'ls -p {d}').decode().splitlines() if l.count('/') > 5}

def rotate(text, axes):
    a = text.index('".orient"'); b = text.index('"z"', a); blk = text[a:b]
    for k, v in axes.items():
        blk, n = re.subn(r'("%s"\s*:\s*\{\s*"type"\s*:\s*"str"\s*,\s*"ver"\s*:\s*")\d+("\s*,\s*"data"\s*:\s*")[-+][xyz]"' % k,
                         lambda m: m[1] + VER + m[2] + v + '"', blk)
        assert n == 1, f'.orient の {k} が見つからない'
    text = text[:a] + blk + text[b:]; json.loads(text); return text

args = [a for a in sys.argv[1:] if a != '--disable-pen']; disable_pen = '--disable-pen' in sys.argv
perle, nec, out = args
new = {}    # イメージ内のパス -> (内容, 更新日時)
for f in sorted(names(perle, '/firmware') & names(nec, '/firmware')):
    if FIRMWARE.match(f):
        d = dbg(nec, f'cat /firmware/{f}'); assert d, f
        if d != dbg(perle, f'cat /firmware/{f}'): new[f'/firmware/{f}'] = d, '20090101000000'
assert '/firmware/goodix_firmware.bin' in new, 'タッチのファームウェアを差し替えられない'
for f, axes in ORIENT.items():
    p = f'/etc/sensors/config/{f}'     # 日時も新しくしないと読み込まれない
    new[p] = rotate(dbg(perle, f'cat {p}').decode(), axes).encode(), '20261223130000'
if disable_pen:
    p = '/etc/excluded-input-devices.xml'; s = dbg(perle, f'cat {p}').decode(); assert s.count('</devices>') == 1
    new[p] = s.replace('</devices>', '    <!-- 指のタップがペンとして誤検出され、マウスカーソルが出るため -->\n'
                       '    <device name="goodix_ts,pen"/>\n</devices>').encode(), '20090101000000'

shutil.copyfile(perle, out)
with tempfile.TemporaryDirectory() as t:
    cmd = []
    for i, (p, (data, mtime)) in enumerate(new.items()):
        d, f = os.path.split(p); open(f'{t}/{i}', 'wb').write(data)
        dbg(perle, f'ea_get -f {t}/{i}.se {p} security.selinux'); assert os.path.getsize(f'{t}/{i}.se'), p
        cmd += [f'cd {d}', f'rm {f}', f'write {t}/{i} {f}', f'sif {f} mode 0100644', f'sif {f} uid 0', f'sif {f} gid 0']
        cmd += [f'sif {f} {x} {mtime}' for x in ('mtime', 'ctime', 'atime', 'crtime')]
        cmd += [f'ea_set -f {t}/{i}.se {f} security.selinux']
    open(f'{t}/cmd', 'w').write('\n'.join(cmd) + '\n')
    subprocess.run(['debugfs', '-w', '-f', f'{t}/cmd', out], capture_output=True, check=True)
for p, (data, _) in new.items():
    assert dbg(out, f'cat {p}') == data, f'書き込みに失敗: {p}'
    print('変更', p)
subprocess.run(['e2fsck', '-fn', out], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print('OK', out, len(new), '個')
