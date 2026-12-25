#!/usr/bin/env python3
"""純正の vbmeta.img から、検証を無効にしたもの (flags = 3) を作る。
使い方: make-vbmeta.py 純正のvbmeta.img 出力.img"""
import sys
b = bytearray(open(sys.argv[1], 'rb').read()); assert b[:4] == b'AVB0'
b[120:124] = b'\0\0\0\3'; open(sys.argv[2], 'wb').write(b); print('OK', sys.argv[2])
