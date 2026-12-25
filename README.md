# LAVIE T11 で PerleOS (Android 17) を動かす

[English summary](README.en.md)

NEC のタブレット **LAVIE T11 (T1195/BAS、PC-T1195BAS)** で [PerleOS](https://github.com/PerleOS) 1.0 を動かすための、カーネルのパッチ、スクリプト、手順です。
PerleOS は Lenovo Tab P11 Pro (TB-J706F) 用の、LineageOS 24 ベースの OS です。LAVIE T11 は、この機種とほぼ同じハードウェアです。

> [!WARNING]
> - **1 台で試しただけの、個人の記録です。** 起動しなくなったり、部品が正しく動かなくなったりする可能性があります。保証は受けられなくなると考えてください。
> - ブートローダーのアンロックと PerleOS への入れ替えで、**データはすべて消えます**。
> - **PerleOS の公式 zip を、この機種にそのまま入れないでください。** 理由は[導入手順](docs/install.md)にあります。
> - PerleOS も NEC も Lenovo も、この構成をサポートしていません。**ここの内容について問い合わせないでください。**

## 直したこと

| 症状 | 原因 | 対処 |
|---|---|---|
| 画面の向きが 90 度ずれる | センサーの軸が縦持ち基準になっている | vendor の設定 ([説明](docs/rotation.md)) |
| 机に置いてタップすると黒いカーソルが出る | 指がペンと誤検出される | vendor の設定 ([説明](docs/touch.md)) |
| 机に置くとフリックが空振りする | 同上。その間、指の入力が捨てられる | カーネル ([説明](docs/touch.md)) |
| フリック中にリンクが開く | 接触がごく短く途切れ、タップに見える | カーネル ([説明](docs/touch.md)) |

代わりに、**ペン (スタイラス) は使えなくなります。**

## 中身

- `patches/`: カーネルのパッチ。対象は [PerleOS/android_kernel_lenovo_sm6150](https://github.com/PerleOS/android_kernel_lenovo_sm6150) の `e499c9cd`
- `kernel/`: ビルド用のコンテナとスクリプト ([手順](docs/build-kernel.md))
- `scripts/`: PerleOS のイメージを NEC 機用に組み替えるスクリプト
- `tests/`: タッチのフィルターを PC 上で確かめるテスト
- `docs/`: [導入手順](docs/install.md)、[タッチの調査](docs/touch.md)、[自動回転の調査](docs/rotation.md)

**ビルド済みのイメージや、NEC・Lenovo のファイルは含みません。** 権利の都合で再配布できないため、自分で用意したものから作ります。入手先の案内もしません。

## 確認した範囲

- 確認できた: 起動、データの暗号化、タッチ、文字入力、2 本指の拡大・縮小、自動回転
- 認識だけ確認: Wi-Fi、スピーカー、カメラ 2 台
- 未確認: Bluetooth 機器との接続、指紋、キーボードカバー、方位、長時間の安定性、電池の持ち
- Google アプリは入っていません (PerleOS は microG を使います)。

## この記録の作り方

調査、パッチ、スクリプト、文章の大半は、AI (Anthropic の Claude) が作りました。実機の操作と動作の確認は人が行いました。

## ライセンス

- `patches/`、`tests/`: GPL-2.0 ([LICENSE.GPL-2.0](LICENSE.GPL-2.0))
- それ以外 (スクリプト、文書): MIT ([LICENSE](LICENSE))
