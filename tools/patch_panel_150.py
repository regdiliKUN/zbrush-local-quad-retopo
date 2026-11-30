"""Add Local ZRemesh and Local DynaMesh to the 1.4.4 panels (CN and EN).

Run once from the repository root:  python tools/patch_panel_150.py
The ZScript must stay ASCII, so the Chinese strings are written as
StrFromAsc byte lists, the way the rest of the CN panel builds them.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STRINGS = {
    "LQRCN140": ("ZPlugin:Local Quad Retopo:Local ZRemesh",
                 "ZPlugin:局部四边重拓扑:局部 ZRemesh"),
    "LQRCN141": ("Runs ZRemesher on the masked area only; the rest stays as it is. Uses your ZRemesher "
                 "settings (adaptive size, keep groups, guide curves). If its result does not join the border, "
                 "a transition ring is added.",
                 "只对遮罩区运行 ZRemesher，遮罩外不动。"
                 "沿用 ZRemesher 面板的自适应、保持组和"
                 "引导曲线设置；接不上边界时自动"
                 "补一圈过渡面。"),
    "LQRCN142": ("ZPlugin:Local Quad Retopo:Local DynaMesh",
                 "ZPlugin:局部四边重拓扑:局部 DynaMesh"),
    "LQRCN143": ("DynaMeshes the masked area only into even quads; the rest stays as it is and the border is "
                 "welded point for point. Face target 0 matches the density around the mask. Needs a SubTool "
                 "without subdivision levels.",
                 "只把遮罩区用 DynaMesh 重新布成均匀四"
                 "边面，遮罩外不动、边界逐点焊接"
                 "。目标面数为 0 时与周围密度一致"
                 "。需要没有细分级别。"),
    "LQRCN144": ("DynaMesh is unavailable. Delete the subdivision levels first (Geometry > Del Lower / Del Higher).",
                 "DynaMesh 不可用：请先删除细分级别"
                 "（Geometry > Del Lower / Del Higher）。"),
    "LQRCN145": ("The DynaMesh button was not found. Stopped.",
                 "没有找到 DynaMesh 按钮，已停止。"),
    "LQRCN146": ("Local DynaMesh could not join the mask border; nothing was changed. Draw the mask a little "
                 "larger or adjust the face target, then try again.",
                 "局部 DynaMesh 没能接上遮罩边界，模型"
                 "未改动。可把遮罩画大一点或调整"
                 "面数再试。"),
    "LQRCN147": ("Done: ZRemesher's own result was used.",
                 "完成：直接使用了 ZRemesher 的结果。"),
    "LQRCN148": ("Done: ZRemesher's regular block was kept and a transition ring joins it to the border.",
                 "完成：保留了 ZRemesher 中间的规则块，"
                 "边界补了一圈过渡面。"),
    "LQRCN149": ("Local ZRemesh could not join the mask border; nothing was changed. Adjust the mask or face "
                 "target, or use Local DynaMesh.",
                 "局部 ZRemesh 没能接上遮罩边界，模型"
                 "未改动。可调整遮罩或面数，或改"
                 "用局部 DynaMesh。"),
    "LQRCN150": ("The masked area passes through itself a lot and ZRemesher may crash ZBrush on it. Stopped. "
                 "Use Local DynaMesh or the honeycomb layout.",
                 "遮罩区自相穿插较多，ZRemesher 可能让"
                 " ZBrush 闪退，已停止。请改用局部 DynaMesh"
                 " 或蜂巢布线。"),
    "LQRCN151": ("Done: the masked area was DynaMeshed and welded to the border.",
                 "完成：遮罩区已按 DynaMesh 重建并与边"
                 "界焊接。"),
}

VARDEFS = "\n".join(f'[VarDef, {name}, ""]' for name in STRINGS) + """
[VarDef, LQRZR, 0]
[VarDef, LQRHEAD, ""]
[VarDef, LQRSLAB, ""]
[VarDef, LQRDYRES, 0]
[VarDef, LQRDYQT, 0]
[VarDef, LQRDYQ, 0]
[VarDef, LQRSQ, 1]
[VarDef, LQRDYSER, 0]
[VarDef, LQRDM, "Tool:Geometry:DynaMesh:DynaMesh"]
[VarDef, LQRDMRES, "Tool:Geometry:DynaMesh:Resolution"]
"""


def cn_lines(name, text):
    data = text.encode("utf-8")
    if len(data) > 250:
        raise SystemExit(f"{name} is {len(data)} bytes; ZScript strings stop at 255")
    out = []
    for start in range(0, len(data), 9):
        chunk = ",".join(f"[StrFromAsc, {b}]" for b in data[start:start + 9])
        head = f"#{name}, " if start else ""
        out.append(f"[VarSet, {name}, [StrMerge, {head}{chunk}]]")
    return "\n".join(out)


def en_lines(name, text):
    if len(text.encode("ascii")) > 250:
        raise SystemExit(f"{name} is too long for ZScript")
    return f'[VarSet, {name}, "{text}"]'


DYNA = r"""
// -----------------------------------------------------------------------------
// Local DynaMesh. DynaMesh remeshes a whole SubTool and needs a closed volume,
// so the worker cuts the masked area with a margin out of the source and
// closes it into a slab (mode 4). The working duplicate takes the slab and is
// DynaMeshed; the worker keeps the part of that result on the masked surface
// and joins it to the mask border (mode 5). The result is imported and
// checked like every other layout.
// -----------------------------------------------------------------------------
// Import the slab into the working duplicate and DynaMesh it at LQRDYRES.
// LQRDYQ receives the face count of the result, 0 when it did not run.
[RoutineDef, LQRDynaSlab,
  [VarSet, LQRDYQ, 0]
  [If, (([ToolGetActiveIndex] = LQRTOOL) * ([SubToolGetCount] = (LQRSUBCOUNT + 1)) * [FileExists, #LQRSLAB]),
    [SubToolSelect, LQRWORK]
    [VarSet, LQRTMP, [SubToolGetStatus, LQRWORK]]
    [If, ((LQRTMP & 1) = 0), [SubToolSetStatus, LQRWORK, (LQRTMP + 1)]]
    // A duplicate of a DynaMesh SubTool is in DynaMesh mode: switch it off,
    // so that the press below remeshes instead of switching it off.
    [IUnPress, #LQRDM]
    [If, [IExists, "Tool:Import:Tri2Quad"], [ISet, "Tool:Import:Tri2Quad", 0]]
    [FileNameSetNext, #LQRSLAB]
    [IPress, "Tool:Import"]
    [IUpdate, 2, 1]
    [If, (([ToolGetActiveIndex] = LQRTOOL) * ([SubToolGetCount] = (LQRSUBCOUNT + 1)) * ([SubToolGetActiveIndex] = LQRWORK)),
      [IPress, "Tool:Visibility:ShowPt"]
      [IPress, "Tool:Masking:Clear"]
      [IUnPress, #LQRDM]
      [If, ([IsEnabled, #LQRDM] * ([IGet, #LQRDM] = 0)),
        [If, [IExists, "Tool:Geometry:DynaMesh:Project"], [ISet, "Tool:Geometry:DynaMesh:Project", 0]]
        [If, [IExists, "Tool:Geometry:DynaMesh:Groups"], [ISet, "Tool:Geometry:DynaMesh:Groups", 0]]
        [If, [IExists, "Tool:Geometry:DynaMesh:Polish"], [ISet, "Tool:Geometry:DynaMesh:Polish", 0]]
        [If, [IExists, "Tool:Geometry:DynaMesh:Blur"], [ISet, "Tool:Geometry:DynaMesh:Blur", 0]]
        [If, [IExists, #LQRDMRES], [ISet, #LQRDMRES, LQRDYRES]]
        [IPress, #LQRDM]
        [IUpdate, 2, 1]
        [VarSet, LQRDYQ, 0]
        [VarSet, LQRTMP, [Mesh3DGet, 1, , , LQRDYQ]]
        [If, ((LQRTMP != 0) + ([IGet, #LQRDM] = 0)), [VarSet, LQRDYQ, 0]]
      ]
    ]
  ]
]

[RoutineDef, LQRDyna,
  [IShowActions, 0]
  [NoteBar, ""]
  [VarSet, LQRREADY, 0]
  [VarSet, LQRVSTAT, 0]
  [VarSet, LQRPHASE, 1]
  [VarSet, LQRZR, 0]
  [VarSet, LQRN, [IGet, "Transform:Edit"]]
  [If, (LQRN = 1),
    ,
    [VarSet, LQRMSG, [StrMerge, #LQRCN22, ""]]
    [RoutineCall, LQRFail]
  ]
  [If, [IExists, #LQRDM],
    ,
    [VarSet, LQRMSG, [StrMerge, #LQRCN145, ""]]
    [RoutineCall, LQRFail]
  ]
  [If, [IsEnabled, #LQRDM],
    ,
    [VarSet, LQRMSG, [StrMerge, #LQRCN144, ""]]
    [RoutineCall, LQRFail]
  ]
  [VarSet, LQRAREAFULL, [GetPolyMesh3DArea]]
  [If, (LQRAREAFULL <= 0),
    [VarSet, LQRMSG, [StrMerge, #LQRCN24, ""]]
    [RoutineCall, LQRFail]
  ]
  [VarSet, LQRUSERT, [IGet, #LQRCN25]]
  // The Recommend check stops on a missing or whole-SubTool mask and leaves
  // a solid mask on exactly the region it measured.
  [VarSet, LQRQUIET, 1]
  [RoutineCall, LQRRecommend]
  [IShowActions, 0]
  [NoteBar, ""]
  [VarSet, LQRREADY, 0]
  [VarSet, LQRVSTAT, 0]
  [VarSet, LQRPHASE, 1]
  // Job target: 0.09 is automatic, otherwise thousands of faces.
  [VarSet, LQRJOBT, 0.09]
  [If, (LQRUSERT > 0.5),
    [VarSet, LQRN, LQRUSERT]
    [If, (LQRN < 100), [VarSet, LQRN, 100]]
    [VarSet, LQRJOBT, (LQRN / 1000)]
  ]
  [RoutineCall, LQREnsurePaths]
  [RoutineCall, LQRSelfCheck]
  [VarSet, LQRBASEIDX, [SubToolGetActiveIndex]]
  [VarSet, LQRTOOL, [ToolGetActiveIndex]]
  [If, ([SubToolGetCount] > 256),
    [VarSet, LQRMSG, "Too many SubTools for the visibility snapshot."]
    [RoutineCall, LQRFail]
  ]
  [VarSet, LQRPIPE, [StrMerge, #LQRDIR, "lqr_run_pipeline.py"]]
  [If, ([FileExists, #LQRPIPE] * [FileExists, #LQRLAUNCHER]), ,
    [VarSet, LQRMSG, "LocalQuadRetopo background files are missing. Re-run INSTALL.bat."]
    [RoutineCall, LQRFail]
  ]
  [VarSet, LQRSTAGE, 31] [RoutineCall, LQRMark]
  [RoutineCall, LQRSnap]
  // The prepare job (mode 4) and its follow-up (mode 5) share the head of
  // their names; the follow-up takes the next serial number.
  [VarSet, LQRHEAD, [StrMerge, "lqr", [ZBrushInfo, 7], "_", [ZBrushInfo, 2], "_"]]
  [VarInc, LQRSERIAL]
  [VarSet, LQRDYSER, (LQRSERIAL + 1)]
  [VarSet, LQRPREFIX, [StrMerge, #LQRHEAD, LQRSERIAL, "_", LQRRATIO, "_4_", LQRJOBT, "_"]]
  [VarSet, LQRBEFORE, [StrMerge, #LQRDIR, #LQRPREFIX, "before.obj"]]
  [VarSet, LQRAFTER, [StrMerge, #LQRDIR, #LQRPREFIX, "after.obj"]]
  [VarSet, LQRREPORT, [StrMerge, #LQRDIR, #LQRPREFIX, "report.txt"]]
  [VarSet, LQRSLAB, [StrMerge, #LQRDIR, #LQRPREFIX, "slab.obj"]]
  [If, [FileExists, #LQRSLAB], [FileDelete, #LQRSLAB]]

  // Export the original for the worker.
  [VarSet, LQRKEEP, LQRBASEIDX]
  [RoutineCall, LQRHideOthers]
  [If, [FileExists, #LQRBEFORE], [FileDelete, #LQRBEFORE]]
  [If, [IExists, "Tool:Export:QUD"], [ISet, "Tool:Export:QUD", 1]]
  [If, [IExists, "Tool:Export:TRI"], [ISet, "Tool:Export:TRI", 0]]
  [If, [IExists, "Tool:Export:MRG"], [ISet, "Tool:Export:MRG", 0]]
  [If, [IExists, "Tool:Export:GRP"], [ISet, "Tool:Export:GRP", 0]]
  [FileNameSetNext, #LQRBEFORE]
  [IPress, "Tool:Export"]
  [RoutineCall, LQRRestoreVis]
  [VarSet, LQRSTAGE, 32] [RoutineCall, LQRMark]

  // Working duplicate; the original stays for rollback.
  [IPress, "Tool:SubTool:Duplicate"]
  [If, ([SubToolGetCount] = (LQRSUBCOUNT + 1)),
    [VarSet, LQRORIG, LQRBASEIDX]
    [VarSet, LQRWORK, (LQRBASEIDX + 1)]
    [SubToolSelect, LQRWORK]
  ,
    [VarSet, LQRMSG, "Could not create the working duplicate."]
    [RoutineCall, LQRFail]
  ]
  [VarSet, LQRREADY, 1]
  [RoutineCall, LQRRestoreVis]
  [VarSet, LQRKEEP, LQRORIG]
  [RoutineCall, LQREyeOff]

  // Same mask refinement as the other layouts, then mask -> visibility.
  [Loop, 3, [IPress, "Tool:Masking:GrowMask"]]
  [Loop, 3, [IPress, "Tool:Masking:ShrinkMask"]]
  [Loop, 2, [IPress, "Tool:Masking:BlurMask"]]
  [IPress, "Tool:Visibility:HidePt"]
  [IPress, "Tool:Masking:Clear"]
  [IUpdate, 2, 1]
  [VarSet, LQRAREAVIS, [GetPolyMesh3DArea]]
  [If, ((LQRAREAVIS <= 0) + (LQRAREAVIS >= (LQRAREAFULL * 0.999))),
    [IPress, "Tool:Visibility:ShowPt"]
    [VarSet, LQRMSG, [StrMerge, #LQRCN45, ""]]
    [RoutineCall, LQRRollback]
    [RoutineCall, LQRFail]
  ]
  // The masked faces go to the prepare job as its after.obj.
  [VarSet, LQRKEEP, LQRWORK]
  [RoutineCall, LQRHideOthers]
  [If, [FileExists, #LQRAFTER], [FileDelete, #LQRAFTER]]
  [FileNameSetNext, #LQRAFTER]
  [IPress, "Tool:Export"]
  [IPress, "Tool:Visibility:ShowPt"]
  [RoutineCall, LQRRestoreVis]
  [VarSet, LQRKEEP, LQRORIG]
  [RoutineCall, LQREyeOff]
  [VarSet, LQRSTAGE, 33] [RoutineCall, LQRMark]

  // ---- Prepare: the worker writes the slab and the DynaMesh settings ------
  [VarSet, LQRLINE, ""]
  [RoutineCall, LQRValidate]
  [VarSet, LQRDYRES, 0]
  [VarSet, LQRDYQT, 0]
  [If, ([StrFind, "LQR_STATUS:SLAB", #LQRLINE] = 0),
    // "LQR_STATUS:SLAB RRRRR QQQQQQQQ": resolution, then the face count the
    // slab should come back with.
    [VarSet, LQRI, 16]
    [Loop, 5,
      [VarSet, LQRDIGIT, ([StrToAsc, #LQRLINE, LQRI] - 48)]
      [If, ((LQRDIGIT >= 0) * (LQRDIGIT <= 9)), [VarSet, LQRDYRES, ((LQRDYRES * 10) + LQRDIGIT)]]
      [VarInc, LQRI]
    ]
    [VarSet, LQRI, 22]
    [Loop, 8,
      [VarSet, LQRDIGIT, ([StrToAsc, #LQRLINE, LQRI] - 48)]
      [If, ((LQRDIGIT >= 0) * (LQRDIGIT <= 9)), [VarSet, LQRDYQT, ((LQRDYQT * 10) + LQRDIGIT)]]
      [VarInc, LQRI]
    ]
  ]
  [If, ((LQRDYRES < 8) + (LQRDYQT < 1)),
    [RoutineCall, LQRRollback]
    [IShowActions, -1]
    [If, (LQRVSTAT = 3), [NoteBar, #LQRCN16, 0], [NoteBar, [StrMerge, #LQRCN15, " ", #LQRREPORT], 0]]
    [Exit]
  ]
  [VarSet, LQRSTAGE, 34] [RoutineCall, LQRMark]

  // ---- DynaMesh the slab; correct the resolution once from the result ----
  [RoutineCall, LQRDynaSlab]
  [If, (LQRDYQ > 0),
    [VarSet, LQRTMP, (LQRDYQT / LQRDYQ)]
    [If, ((LQRTMP < 0.7) + (LQRTMP > 1.4)),
      // Face count grows with the square of the resolution.
      [VarSet, LQRSQ, 1]
      [Loop, 12, [VarSet, LQRSQ, ((LQRSQ + (LQRTMP / LQRSQ)) / 2)]]
      [VarSet, LQRDYRES, (LQRDYRES * LQRSQ)]
      [If, (LQRDYRES < 16), [VarSet, LQRDYRES, 16]]
      [If, (LQRDYRES > 4096), [VarSet, LQRDYRES, 4096]]
      [VarSet, LQRSTAGE, 35] [RoutineCall, LQRMark]
      [RoutineCall, LQRDynaSlab]
    ]
  ]
  [If, (LQRDYQ <= 0),
    [RoutineCall, LQRRollback]
    [IShowActions, -1]
    [NoteBar, #LQRCN146, 0]
    [Exit]
  ]
  [VarSet, LQRSTAGE, 36] [RoutineCall, LQRMark]

  // ---- Follow-up job: its after.obj is the DynaMesh of the slab ----------
  [VarSet, LQRPREFIX, [StrMerge, #LQRHEAD, LQRDYSER, "_", LQRRATIO, "_5_", LQRJOBT, "_"]]
  [VarSet, LQRSERIAL, LQRDYSER]
  [VarSet, LQRBEFORE, [StrMerge, #LQRDIR, #LQRPREFIX, "before.obj"]]
  [VarSet, LQRAFTER, [StrMerge, #LQRDIR, #LQRPREFIX, "after.obj"]]
  [VarSet, LQRREPORT, [StrMerge, #LQRDIR, #LQRPREFIX, "report.txt"]]
  [VarSet, LQRSELECTION, [StrMerge, #LQRDIR, #LQRPREFIX, "selection.obj"]]
  [VarSet, LQRRECOVERED, [StrMerge, #LQRDIR, #LQRPREFIX, "recovered.obj"]]
  [VarSet, LQRROUNDTRIP, [StrMerge, #LQRDIR, #LQRPREFIX, "roundtrip.obj"]]
  [If, [FileExists, #LQRRECOVERED], [FileDelete, #LQRRECOVERED]]
  [If, [FileExists, #LQRROUNDTRIP], [FileDelete, #LQRROUNDTRIP]]
  [SubToolSelect, LQRWORK]
  [VarSet, LQRKEEP, LQRWORK]
  [RoutineCall, LQRHideOthers]
  [If, [FileExists, #LQRAFTER], [FileDelete, #LQRAFTER]]
  [FileNameSetNext, #LQRAFTER]
  [IPress, "Tool:Export"]
  // Leave DynaMesh mode, so the recovered mesh is never remeshed again.
  [IUnPress, #LQRDM]
  [RoutineCall, LQRShowOriginal]
  [VarSet, LQRSTAGE, 37] [RoutineCall, LQRMark]

  [VarSet, LQRPHASE, 1]
  [RoutineCall, LQRValidate]
  [If, (LQRVSTAT = 4), [RoutineCall, LQRApplyRecovery]]
  [If, (LQRVSTAT = 1), [RoutineCall, LQRShowResult], [RoutineCall, LQRRollback]]
  [VarSet, LQRSTAGE, 38] [RoutineCall, LQRMark]
  [IShowActions, -1]
  [RoutineCall, LQRShowStatus]
  [If, (LQRVSTAT = 1), [NoteBar, #LQRCN151, 0]]
  [If, ((LQRVSTAT = 2) * ([StrFind, "LQR_STATUS:FAIL DY", #LQRLINE] = 0)), [NoteBar, #LQRCN146, 0]]
  [VarSet, LQRSTAGE, 39] [RoutineCall, LQRMark]
]
"""


def edit(text, old, new, count=1):
    if text.count(old) != count:
        raise SystemExit(f"expected {count} of: {old[:70]!r}, found {text.count(old)}")
    return text.replace(old, new)


def patch(path, chinese):
    text = path.read_text(encoding="ascii")
    if "LQRCN140" in text:
        raise SystemExit(f"{path} is already patched")
    text = edit(text, "// LocalQuadRetopo for ZBrush 2022 and 2025 (the installer sets IConfig to the target version)\n",
                "// LocalQuadRetopo for ZBrush 2022 and 2025 (the installer sets IConfig to the target version)\n"
                "// 1.5.0: Local ZRemesh and Local DynaMesh buttons.\n")
    text = edit(text, '[VarDef, LQRCN134, ""]\n', '[VarDef, LQRCN134, ""]\n' + VARDEFS)
    strings = "\n".join((cn_lines(n, cn) if chinese else en_lines(n, en)) for n, (en, cn) in STRINGS.items())
    if chinese:
        anchor = "\n\n// -----------------------------------------------------------------------------\n// Installed worker"
    else:
        anchor = '"]\n\n// -----------------------------------------------------------------------------\n// Installed worker'
    at = text.index(anchor) + (2 if not chinese else 0)
    text = text[:at] + "\n" + strings + text[at:]

    # ---- Local ZRemesh rides on the regular-layout run (LQRZR = 1) --------
    text = edit(text, """    [If, ((LQRRISK = 1) * (LQRCONT = 0)), [VarSet, LQRGRID, 0]]
  ]""", """    [If, ((LQRRISK = 1) * (LQRCONT = 0) * (LQRZR = 0)), [VarSet, LQRGRID, 0]]
  ]
  // Local ZRemesh always runs ZRemesher, so a self-crossing mask stops it:
  // ZRemesher crashed ZBrush on such a patch.
  [If, (LQRZR = 1),
    [VarSet, LQRCONT, 0]
    [If, (LQRRISK = 1),
      [If, (LQRAUTO = 1), [ISet, #LQRCN25, 0]]
      [VarSet, LQRMSG, [StrMerge, #LQRCN150, ""]]
      [RoutineCall, LQRFail]
    ]
  ]""")
    text = edit(text, """    [If, (LQRMODE = 2), [VarSet, LQRJOBT, 0.09]]
    [VarSet, LQRJOBMODE, 1]
  ]""", """    [If, (LQRMODE = 2), [VarSet, LQRJOBT, 0.09]]
    [VarSet, LQRJOBMODE, 1]
    [If, (LQRZR = 1), [VarSet, LQRJOBMODE, 6]]
  ]""")
    # Local ZRemesh keeps the user's own ZRemesher options.
    text = edit(text, """  [If, [IExists, "Tool:Geometry:FreezeGroups"], [ISet, "Tool:Geometry:FreezeGroups", 0]]
  [If, [IExists, "Tool:Geometry:KeepGroups"],
    [ISet, "Tool:Geometry:KeepGroups", 0]
  ]
  [If, [IExists, "Tool:Geometry:SmoothGroups"],
    [ISet, "Tool:Geometry:SmoothGroups", 1]
  ]
  [If, [IExists, "Tool:Geometry:DetectEdges"], [ISet, "Tool:Geometry:DetectEdges", 0]]
  [If, [IExists, "Tool:Geometry:AdaptiveSize"],
    [ISet, "Tool:Geometry:AdaptiveSize", 10]
  ,
    [If, [IExists, "Tool:Geometry:ZRemesher:AdaptiveSize"],
      [ISet, "Tool:Geometry:ZRemesher:AdaptiveSize", 10]
    ]
  ]""", """  [If, (LQRZR = 0),
  [If, [IExists, "Tool:Geometry:FreezeGroups"], [ISet, "Tool:Geometry:FreezeGroups", 0]]
  [If, [IExists, "Tool:Geometry:KeepGroups"],
    [ISet, "Tool:Geometry:KeepGroups", 0]
  ]
  [If, [IExists, "Tool:Geometry:SmoothGroups"],
    [ISet, "Tool:Geometry:SmoothGroups", 1]
  ]
  [If, [IExists, "Tool:Geometry:DetectEdges"], [ISet, "Tool:Geometry:DetectEdges", 0]]
  [If, [IExists, "Tool:Geometry:AdaptiveSize"],
    [ISet, "Tool:Geometry:AdaptiveSize", 10]
  ,
    [If, [IExists, "Tool:Geometry:ZRemesher:AdaptiveSize"],
      [ISet, "Tool:Geometry:ZRemesher:AdaptiveSize", 10]
    ]
  ]
  ]""")
    text = edit(text, """  [If, ((LQRGRID = 1) * (LQRCONT = 0)),
  // ---- (I) Configure ZRemesher.""", """  [If, (((LQRGRID = 1) * (LQRCONT = 0)) + (LQRZR = 1)),
  // ---- (I) Configure ZRemesher.""")
    text = edit(text, """  [VarSet, LQRSTAGE, 14] [RoutineCall, LQRMark]
]""", """  // Local ZRemesh: say which result was kept, or why nothing was changed.
  [If, (LQRZR = 1),
    [If, (LQRVSTAT = 1),
      [If, ([StrFind, "LQR_STATUS:PASS B", #LQRLINE] = 0), [NoteBar, #LQRCN148, 0], [NoteBar, #LQRCN147, 0]]
    ]
    [If, ((LQRVSTAT = 2) * ([StrFind, "LQR_STATUS:FAIL ZR", #LQRLINE] = 0)), [NoteBar, #LQRCN149, 0]]
  ]
  [VarSet, LQRSTAGE, 14] [RoutineCall, LQRMark]
]
""" + DYNA)

    # ---- Panel -------------------------------------------------------------
    text = edit(text, "[VarSet, LQRWANT, 1] [RoutineCall, LQRRun]", "[VarSet, LQRWANT, 1] [VarSet, LQRZR, 0] [RoutineCall, LQRRun]")
    text = edit(text, "[VarSet, LQRWANT, 0] [RoutineCall, LQRRun], 0, 1]\n",
                "[VarSet, LQRWANT, 0] [VarSet, LQRZR, 0] [RoutineCall, LQRRun], 0, 1]\n"
                "[IButton, #LQRCN140, #LQRCN141, [VarSet, LQRWANT, 1] [VarSet, LQRZR, 1] [RoutineCall, LQRRun], 0, 1]\n"
                "[IButton, #LQRCN142, #LQRCN143, [RoutineCall, LQRDyna], 0, 1]\n")
    text = text.replace("Version 1.4.4.", "Version 1.5.0.")
    if any(ord(c) > 127 for c in text):
        raise SystemExit("the ZScript must stay ASCII")
    path.write_text(text, encoding="ascii", newline="\n")
    print(f"patched {path}")


if __name__ == "__main__":
    patch(ROOT / "plugin" / "cn" / "LocalQuadRetopo.txt", True)
    patch(ROOT / "plugin" / "en" / "LocalQuadRetopo.txt", False)
