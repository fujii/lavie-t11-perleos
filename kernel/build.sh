#!/bin/bash
# コンテナ内で実行する。使い方は docs/build-kernel.md
set -e -o pipefail
A="-C /src O=/out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang LD=ld.lld CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_ARM32=arm-linux-gnueabi- KBUILD_BUILD_USER=local KBUILD_BUILD_HOST=local"
make $A vendor/pearl_row_wifi-perf_defconfig
make $A -j"$(nproc)" "${@:-Image.gz}"
