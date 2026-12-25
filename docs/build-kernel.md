# カーネルのビルド (任意)

[タッチのパッチ](touch.md)を使う場合だけ必要です。

Podman (または Docker) が必要です。

```sh
git clone https://github.com/PerleOS/android_kernel_lenovo_sm6150.git src
git -C src checkout e499c9cd9a974a2381e618c65ca22b8814a6f156
for p in patches/*.patch; do patch -d src -p1 < "$p"; done

make -C tests KERNEL=../src run    # PC 上のテスト。最後が bad=0 なら合格

podman build -t lavie-kernel-build kernel
mkdir -p out
podman run --rm --security-opt label=disable \
  -v "$PWD/src:/src" -v "$PWD/out:/out" -v "$PWD/kernel/build.sh:/build.sh:ro" \
  lavie-kernel-build /build.sh Image.gz LOCALVERSION=+
```

できあがりは `out/arch/arm64/boot/Image.gz` です。

- **`LOCALVERSION=+` を付けてください。** PerleOS のモジュールと版の文字列をそろえるためです。
- カーネルの版と設定が PerleOS と同じなので、Wi-Fi や音のモジュールは PerleOS のものをそのまま使えます。PerleOS の版が違うときは、対応するコミットを使ってください。
- `0002` のパッチは、新しい OpenSSL でビルドするためのもので、カーネルの動作には関係しません。
