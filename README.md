**简体中文** | [English](README.en.md) | [日本語](README.ja.md)

# LocalQuadRetopo · 局部四边重拓扑

ZBrush 2022 / 2025 / 2026 plug-in that rebuilds **only the masked area** of a mesh as quads. The new patch welds to the existing mesh along the mask border. The existing surface stays in place. If an all-quad patch needs one more boundary vertex, the plug-in can share a midpoint with one adjacent face.

ZBrush 2022 / 2025 / 2026 插件：只把**遮罩区域**重新布成四边面，新旧两部分在遮罩边界上焊接。保留区域的表面位置不变。若全四边面拼接需要额外的边界顶点，插件可在共边上加一个中点，并细分遮罩外相邻的一面。

![Ctrl 拖出遮罩，点击规则布线；左侧为原始线框，右侧为重拓扑结果。 / Mask the triangles, run Retopo Mask - Regular, then compare the wireframes.](docs/media/LocalQuadRetopo.gif)

[19 秒实录 · Watch MP4](docs/media/LocalQuadRetopo.mp4) · [中文字幕](docs/media/LocalQuadRetopo.zh-CN.srt) · [English subtitles](docs/media/LocalQuadRetopo.en.srt) · [演示网格 · Sample OBJ](docs/media/PatchGrid.obj)

本次 ZBrush 2025.0.1 实测中，遮罩内的 96 个三角面和 8 个四边面重建为 56 个四边面。前后线框以相同视角并排显示，黄框标出同一处外围网格。对比 ZBrush 重新导出的模型，遮罩外 328 个面的顶点位置和连接顺序一致，边界新增顶点为 0。

In this run, **Retopo Mask - Regular** rebuilt 96 triangles and 8 quads as 56 quads. The yellow boxes mark the same exterior cells in both views. All 328 exterior faces retained their vertex positions and connectivity in the ZBrush re-export, with no new seam vertices.

> 觉得好用的话，点个 ⭐ Star 支持一下 · If you find it useful, please give it a ⭐ Star!

## Download · 下载

- [LocalQuadRetopo_1.5.0_CN.zip](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/download/v1.5.0/LocalQuadRetopo_1.5.0_CN.zip) — 中文版
- [LocalQuadRetopo_1.5.0_EN.zip](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/download/v1.5.0/LocalQuadRetopo_1.5.0_EN.zip) — English
- [LocalQuadRetopo_1.5.1_JA.zip](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/download/v1.5.1/LocalQuadRetopo_1.5.1_JA.zip) — 日本語（日文版，v1.5.1 新增）

Click a link to download directly, or see all versions on the [Releases page](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/latest). · 点链接直接下载，历史版本见 [Releases 页面](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/latest)。

Unzip the whole package and double-click `INSTALL.bat`. If no suitable Python is found, the installer downloads a private one (about 60 MB, first install only).

解压整个压缩包，双击 `INSTALL.bat`。电脑上没有可用的 Python 时，安装程序会自动下载一个插件专用的（约 60 MB，只在第一次安装时）。

## Requirements · 运行环境

- Windows 10 / 11, 64-bit
- ZBrush 2022 (2022.0.5+), ZBrush 2025, or ZBrush 2026.1+
- 2026.1 起安装目录不再有 `ZStartup`，插件装到 `ZData\ZPlugs64`（安装器会自动判断）
- Internet connection for the first install · 第一次安装需要联网

## Features · 功能

| | Regular · 规则布线 | Honeycomb · 蜂巢布线 |
|---|---|---|
| Look · 外观 | Continues a regular surrounding grid; otherwise ZRemesher grid + transition ring · 外面是规则网格时直接延续网格线，否则规则网格加一圈过渡面 | Even-size quads · 大小均匀的四边面 |
| Speed · 速度 | ~5–25 s | ~2–15 s |
| Uses ZRemesher · 调用 ZRemesher | Only when the surroundings are not a regular grid · 仅在外面不是规则网格时 | No · 否 |

- **Local ZRemesh** · 「局部 ZRemesh」: runs ZRemesher on the masked area only, with your own ZRemesher settings and guide curves; the border stays welded · 只对遮罩区运行 ZRemesher，沿用你的 ZRemesher 设置和引导曲线，边界保持焊接
- **Local DynaMesh** · 「局部 DynaMesh」: DynaMeshes the masked area only into even quads and welds it to the existing mesh; the resolution follows the face target · 只把遮罩区按 DynaMesh 布成均匀四边面并与遮罩外焊接，分辨率按目标面数自动换算
- Target face count `0` = automatic, follows the density around the mask · 目标面数为 0 时按遮罩周围密度自动决定
- **Recommend Faces** button · 「推荐面数」按钮
- **Back to Original** keeps the source SubTool · 「回到原模型」随时切回
- A failed run rolls back automatically and says why · 失败时自动回滚并说明原因，不会破坏模型
- Polypaint and the mask are kept · 保留顶点色（Polypaint）和遮罩

Works well with Sculptris Pro: sculpt freely, mask the triangulated area, press one button to get quads back.

适合配合 Sculptris Pro：放开雕，雕完一处，画遮罩，按一下回到四边面。

## Documentation · 文档

- 中文：[使用说明](plugin/cn/使用说明.txt) · [用户指南](plugin/cn/用户指南.txt)
- English: [README](plugin/en/README.txt) · [User Guide](plugin/en/User%20Guide.txt)
- 日本語: [README](plugin/ja/README.txt) · [使い方](plugin/ja/使い方.txt)

## Limitations · 限制

- Models with UVs, materials or explicit normals are refused · 带 UV、材质或显式法线的模型暂不支持
- Keep each mask moderate in size; very large areas take longer · 一次遮罩不宜过大
- Local DynaMesh needs a SubTool without subdivision levels, and only changes the layout of the masked area (it does not merge parts or close holes like a full DynaMesh) · 局部 DynaMesh 要求没有细分级别，只改遮罩区布线，不像整体 DynaMesh 那样合并零件或封洞
- When the surroundings are not a regular grid, the regular layout calls ZRemesher, which can crash ZBrush on a few extreme meshes — save first · 规则布线前建议先保存

## Repository layout · 目录

```
plugin/cn/   Chinese edition (installer, panel, Python backend, docs)
plugin/en/   English edition
plugin/ja/   Japanese edition (panel built by tools/make_ja.py, installer by tools/make_ja_installer.py)
download/    ready-to-install zip packages
```

`LocalQuadRetopo.txt` is the ZScript panel; `LocalQuadRetopo_2022.zsc` / `_2025.zsc` / `_2026.zsc` are the panels compiled by each ZBrush version. A `.zsc` compiled by one version is not accepted by another (the 2025 build crashes 2026 on load), so each version ships its own. The `.py` files are the retopology backend (NumPy + SciPy).
