[简体中文](README.md) | [English](README.en.md) | **日本語**

# LocalQuadRetopo（部分四角形リトポロジー）

ZBrush 2022 / 2025 / 2026 用プラグイン：メッシュの**マスクした範囲だけ**を四角形ポリゴンで作り直し、新旧の部分をマスク境界で溶接します。残す部分の表面位置は変わりません。全四角形でつなぐために境界の頂点が 1 つ足りない場合は、共有エッジに中点を 1 つ加え、マスク外で隣接する 1 面を分割します。

![三角形をマスクし、Retopo Mask - Regular を実行してワイヤーフレームを比較](docs/media/LocalQuadRetopo.gif)

[19 秒の実録 · MP4 を見る](docs/media/LocalQuadRetopo.mp4) · [中国語字幕](docs/media/LocalQuadRetopo.zh-CN.srt) · [英語字幕](docs/media/LocalQuadRetopo.en.srt) · [サンプル OBJ](docs/media/PatchGrid.obj)

今回の ZBrush 2025.0.1 での実測では、**Retopo Mask - Regular** によりマスク内の三角形 96 面と四角形 8 面が四角形 56 面に作り直されました。前後のワイヤーフレームを同じ視点で並べ、黄色の枠で同じ外周のセルを示しています。ZBrush から書き出し直したモデルと比べ、マスク外の 328 面の頂点位置と接続順はすべて一致し、境界に追加された頂点は 0 でした。

> 便利だと思ったら ⭐ Star で応援してください！

## ダウンロード

- [LocalQuadRetopo_1.5.1_JA.zip](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/download/v1.5.1/LocalQuadRetopo_1.5.1_JA.zip) — 日本語版（v1.5.1 で追加）
- [LocalQuadRetopo_1.5.0_EN.zip](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/download/v1.5.0/LocalQuadRetopo_1.5.0_EN.zip) — 英語版
- [LocalQuadRetopo_1.5.0_CN.zip](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/download/v1.5.0/LocalQuadRetopo_1.5.0_CN.zip) — 中国語版

リンクをクリックすると直接ダウンロードできます。過去のバージョンは [Releases ページ](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/latest)を参照してください。

パッケージ全体を解凍し、`INSTALL.bat` をダブルクリックします。使える Python が PC にない場合は、インストーラがプラグイン専用の Python を自動でダウンロードします（約 60 MB、初回インストール時のみ）。

## 動作環境

- Windows 10 / 11、64 ビット
- ZBrush 2022（2022.0.5 以降）、ZBrush 2025、ZBrush 2026.1 以降
- 2026.1 からはインストール先に `ZStartup` がなく、プラグインは `ZData\ZPlugs64` に入ります（インストーラが自動判定）
- 初回インストール時はインターネット接続が必要

## 機能

| | 規則配置（Regular） | ハニカム（Honeycomb） |
|---|---|---|
| 見た目 | 周囲が規則的なグリッドならそのままグリッド線を延長。そうでなければ ZRemesher の規則グリッド + 一周の遷移面 | 大きさのそろった四角形 |
| 速度 | 約 5〜25 秒 | 約 2〜15 秒 |
| ZRemesher の使用 | 周囲が規則グリッドでないときのみ | なし |

- **局所 ZRemesh**（Local ZRemesh）：マスク範囲だけに ZRemesher を実行。あなたの ZRemesher 設定とガイドカーブを使い、境界は溶接されたまま
- **局所 DynaMesh**（Local DynaMesh）：マスク範囲だけを DynaMesh で均一な四角形にし、マスク外と溶接。解像度は目標面数から自動換算
- 目標面数 `0` = 自動。マスク周囲の密度で決定
- **推奨面数**（Recommend Faces）ボタン
- **元のモデルに戻す**（Back to Original）でいつでも元のサブツールへ切り替え
- 失敗時は自動でロールバックし理由を表示。モデルを壊しません
- ポリペイントとマスクを保持

Sculptris Pro との相性抜群：自由に彫り、三角形になった部分をマスクして、ボタン一つで四角形に戻せます。

## ドキュメント

- 日本語：[README](plugin/ja/README.txt) · [使い方](plugin/ja/使い方.txt)
- 英語：[README](plugin/en/README.txt) · [User Guide](plugin/en/User%20Guide.txt)
- 中国語：[使用说明](plugin/cn/使用说明.txt) · [用户指南](plugin/cn/用户指南.txt)

## 制限事項

- UV、マテリアル、明示的な法線を持つモデルは現在非対応です
- 1 回のマスクはほどほどの大きさに。範囲が非常に大きいと時間がかかります
- Local DynaMesh はサブディビジョンレベルのないサブツールが必要で、マスク範囲の配置だけを変えます（通常の DynaMesh のようにパーツの結合や穴埋めはしません）
- 周囲が規則グリッドでない場合、Regular は ZRemesher を呼び出し、ごく一部の極端なメッシュでは ZBrush がクラッシュすることがあります。先に保存してください

## リポジトリ構成

```
plugin/cn/   中国語版（インストーラ、パネル、Python バックエンド、ドキュメント）
plugin/en/   英語版
plugin/ja/   日本語版（パネルは tools/make_ja.py、インストーラーは tools/make_ja_installer.py で生成）
download/    すぐにインストールできる zip パッケージ
```

`LocalQuadRetopo.txt` は ZScript のパネル、`LocalQuadRetopo_2022.zsc` / `_2025.zsc` / `_2026.zsc` は各 ZBrush バージョンでコンパイルしたパネルです。あるバージョンでコンパイルした `.zsc` は別のバージョンでは読み込めない（2025 版を 2026 で読み込むとクラッシュする）ため、バージョンごとに同梱しています。`.py` ファイルはリトポロジーのバックエンド（NumPy + SciPy）です。
