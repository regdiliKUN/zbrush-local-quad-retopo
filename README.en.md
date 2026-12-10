[简体中文](README.md) | **English** | [日本語](README.ja.md)

# LocalQuadRetopo

A ZBrush 2022 / 2025 / 2026 plug-in that rebuilds **only the masked area** of a mesh as quads. The new patch welds to the existing mesh along the mask border. The existing surface stays in place. If an all-quad patch needs one more boundary vertex, the plug-in can add a midpoint on the shared edge and split the one adjacent face outside the mask.

![Mask the triangles, run Retopo Mask - Regular, then compare the wireframes.](docs/media/LocalQuadRetopo.gif)

[19-second recording · Watch MP4](docs/media/LocalQuadRetopo.mp4) · [Chinese subtitles](docs/media/LocalQuadRetopo.zh-CN.srt) · [English subtitles](docs/media/LocalQuadRetopo.en.srt) · [Sample OBJ](docs/media/PatchGrid.obj)

In this ZBrush 2025.0.1 run, **Retopo Mask - Regular** rebuilt the 96 triangles and 8 quads inside the mask as 56 quads. The before and after wireframes are shown side by side from the same view; the yellow boxes mark the same exterior cells in both. Compared with the model re-exported from ZBrush, all 328 faces outside the mask kept their vertex positions and connectivity, with no new seam vertices.

> If you find it useful, please give it a ⭐ Star!

## Download

- [LocalQuadRetopo_1.5.0_EN.zip](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/download/v1.5.0/LocalQuadRetopo_1.5.0_EN.zip) — English
- [LocalQuadRetopo_1.5.0_CN.zip](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/download/v1.5.0/LocalQuadRetopo_1.5.0_CN.zip) — Chinese
- [LocalQuadRetopo_1.5.1_JA.zip](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/download/v1.5.1/LocalQuadRetopo_1.5.1_JA.zip) — Japanese (added in v1.5.1)

Click a link to download directly, or see all versions on the [Releases page](https://github.com/regdiliKUN/zbrush-local-quad-retopo/releases/latest).

Unzip the whole package and double-click `INSTALL.bat`. If no suitable Python is found, the installer downloads a private one for the plug-in (about 60 MB, first install only).

## Requirements

- Windows 10 / 11, 64-bit
- ZBrush 2022 (2022.0.5+), ZBrush 2025, or ZBrush 2026.1+
- From 2026.1 the install folder no longer has `ZStartup`; the plug-in goes into `ZData\ZPlugs64` (the installer detects this automatically)
- Internet connection for the first install

## Features

| | Regular | Honeycomb |
|---|---|---|
| Look | Continues the surrounding grid lines when the surroundings are a regular grid; otherwise a regular ZRemesher grid plus a ring of transition faces | Even-size quads |
| Speed | ~5–25 s | ~2–15 s |
| Uses ZRemesher | Only when the surroundings are not a regular grid | No |

- **Local ZRemesh**: runs ZRemesher on the masked area only, with your own ZRemesher settings and guide curves; the border stays welded
- **Local DynaMesh**: DynaMeshes the masked area only into even quads and welds it to the mesh outside the mask; the resolution is derived from the face target
- Target face count `0` = automatic, decided by the density around the mask
- **Recommend Faces** button
- **Back to Original** switches back to the source SubTool at any time
- A failed run rolls back automatically and says why, without damaging the model
- Polypaint and the mask are kept

Works well with Sculptris Pro: sculpt freely, mask the triangulated area, press one button to get quads back.

## Documentation

- English: [README](plugin/en/README.txt) · [User Guide](plugin/en/User%20Guide.txt)
- Chinese: [使用说明](plugin/cn/使用说明.txt) · [用户指南](plugin/cn/用户指南.txt)
- Japanese: [README](plugin/ja/README.txt) · [使い方](plugin/ja/使い方.txt)

## Limitations

- Models with UVs, materials or explicit normals are refused for now
- Keep each mask moderate in size; very large areas take longer
- Local DynaMesh needs a SubTool without subdivision levels, and only changes the layout of the masked area (it does not merge parts or close holes like a full DynaMesh)
- When the surroundings are not a regular grid, the regular layout calls ZRemesher, which can crash ZBrush on a few extreme meshes — save first

## Repository layout

```
plugin/cn/   Chinese edition (installer, panel, Python backend, docs)
plugin/en/   English edition
plugin/ja/   Japanese edition (panel built by tools/make_ja.py, installer by tools/make_ja_installer.py)
download/    ready-to-install zip packages
```

`LocalQuadRetopo.txt` is the ZScript panel; `LocalQuadRetopo_2022.zsc` / `_2025.zsc` / `_2026.zsc` are the panels compiled by each ZBrush version. A `.zsc` compiled by one version is not accepted by another (the 2025 build crashes 2026 on load), so each version ships its own. The `.py` files are the retopology backend (NumPy + SciPy).
