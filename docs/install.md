# 導入手順

**自分で復旧できる人向けです。** 途中の 1 つでも想定と違ったら、書き込まずに止めてください。

確認した端末は、純正のビルドが `11QHD1_S210268_230810_NEC`、使用中のスロットが **b** です。スロットや版が違う場合の動作は確かめていません。11 インチの T1175/BAS は別の機種なので、対象外です。

## 公式 zip をそのまま入れてはいけない理由

- **タッチ IC が書き換わる可能性があります。** PerleOS には Lenovo 用のファームウェアが入っています。ドライバは、IC と版が違うと書き換えます。
- **使っていない側のスロットに書き込まれます。** 確認した端末では、スロット a に古い版の起動用ファームウェアが入っていました。
- PerleOS の公式手順は、Lenovo 版のファームウェアを前提にしています。

同じ理由で、導入後も **PerleOS の「システムアップデート」を使わないでください。**

## 1. バックアップ

1. 自分のデータを PC などにコピーします。
2. 端末固有のパーティションを読み出します。少なくとも `persist`、`modemst1`、`modemst2`、`fsg`、`devinfo` です。ロックしたままでも、EDL モードで [qdl](https://github.com/linux-msm/qdl) を使って読み出せました。**読み出しだけを行い、書き込みや消去のコマンドは使わないでください。**
3. 端末と同じ版の純正ファームウェアを用意します。復旧と、次の手順の両方に必要です。

バックアップには端末固有の情報が含まれます。公開しないでください。

## 2. イメージを作る

用意するもの:

- PerleOS 1.0 の zip (`perleos-1.0-20261201-UNOFFICIAL-j706f.zip`、SHA-256: `3ca19b7eb6ad2dad17e306f003bd8415bdc1f4c4d254072487f52575c831db6a`)
- 純正の `boot.img`、`vbmeta.img`、`vendor` のイメージ。`vendor` は、純正の `super` から `lpunpack` で取り出します。`super` が分割されている場合は、`rawprogram*.xml` の開始位置に従って先に 1 つにまとめます。
- 任意: [タッチのパッチを当ててビルドしたカーネル](build-kernel.md)。必要かどうかは[タッチの説明](touch.md)を見て決めてください。
- Python 3、e2fsprogs

手を離して触れると、黒いカーソルが出ることがあります。ペンが使えなくなってもカーソルを消したい場合は、`make-vendor.py` の最後に `--disable-pen` を付けてください。

```sh
python3 scripts/extract-payload.py perleos-1.0-20261201-UNOFFICIAL-j706f.zip perleos
python3 scripts/make-vendor.py perleos/vendor.img stock/vendor_a.img vendor-nec.img
python3 scripts/make-boot.py perleos/boot.img stock/boot.img boot-nec.img
python3 scripts/make-vbmeta.py stock/vbmeta.img vbmeta-disabled.img
python3 scripts/verify-image.py perleos/vendor.img vendor-nec.img work
```

**どれか 1 つでも`OK` が出なければ、できたファイルは使わないでください。** `verify-image.py` では、変わったファイルが 19 個 (ファームウェア 17、センサー 2) だけなら正常です。`--disable-pen` を付けた場合は、入力装置の設定が加わって 20 個になります。

パッチを当てたカーネルを使う場合は、`make-boot.py` の最後に `out/arch/arm64/boot/Image.gz` を付け足します。

`make-boot.py` は、DTB とセキュリティパッチの日付を純正に合わせます。日付が前後すると、暗号化されたデータを読めなくなるおそれがあります。

## 3. ブートローダーをアンロックする

**データがすべて消えます。** 充電を十分にしてから始めてください。開発者向けオプションで「OEM ロック解除」を有効にし、次を実行します。

```sh
adb reboot bootloader
fastboot flashing unlock
```

## 4. 書き込む

> この端末では、間に LineageOS の GSI を使っていました。**純正の Android から直接入れる手順は試していません。**

```sh
adb reboot bootloader
fastboot getvar current-slot          # b であること
fastboot flash vbmeta_b vbmeta-disabled.img
fastboot reboot fastboot
fastboot getvar is-userspace          # yes であること
fastboot flash system_b perleos/system.img
fastboot flash system_ext_b perleos/system_ext.img
fastboot flash vendor_b vendor-nec.img
fastboot flash product_b perleos/product.img
fastboot flash boot_b boot-nec.img
fastboot -w                           # データをすべて消去する
fastboot reboot
```

**`recovery`、`dtbo`、ブートローダーは書き換えません。** PerleOS の `recovery.img` には Lenovo の構成情報が入っています。

`adb reboot bootloader` の直後は、最初の `fastboot` コマンドに応答しないことがありました。もう一度実行するか、fastboot の画面のままケーブルを差し直してください。

## 5. 更新アプリを無効にする

Wi-Fi につなぐ前に、開発者向けオプションで USB デバッグを有効にして行います。**データを消去すると元に戻るので、そのたびに必要です。**

```sh
adb shell pm disable-user --user 0 org.lineageos.updater
```

## カーネルだけを試す

書き込まずに 1 回だけ起動できます。普通に再起動すれば元に戻ります。

```sh
adb reboot bootloader
fastboot boot boot-nec.img
```

## 起動しなくなったら

まず、電源ボタンと音量ボタンの操作で fastboot の画面を出せるか確かめてください。出せれば、次の方法で戻せる見込みです。

- **カーネルだけを変えた後なら:** `fastboot flash boot_b` で、直前まで動いていた `boot` を書き戻します。データは消えません。PerleOS の `vendor` と純正の `boot` は組み合わせられません (Wi-Fi と音が動きません)。
- **純正に戻すなら:** `boot_b`、`vbmeta_b` と、fastbootd から `system_b`、`system_ext_b`、`vendor_b`、`product_b` を、すべて同じ版の純正イメージに書き戻し、`fastboot -w` を実行します。**データは消えます。**
- **fastboot も出ないなら:** EDL モードから純正ファームウェアを書き込む方法が残ります。`persist` などの端末固有のパーティションを上書きしたり、全消去したりしないでください。

**純正への復旧は、どれも実際には試していません。** また、純正に戻しても、[センサーの軸の設定は残ると考えられます](rotation.md)。

## 守ること

- 純正以外が入った状態で、ブートローダーを再ロックしない。
- スロット a に切り替えない。
- `persist` などの端末固有のパーティションを、手で書き換えない。
- Lenovo 版のファームウェア一式を書き込まない。
