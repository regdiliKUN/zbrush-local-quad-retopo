"""Build the Japanese panel plugin/ja/LocalQuadRetopo.txt from the Chinese one.

Run from the repository root:  python tools/make_ja.py
The CN panel sets its UI strings (variables LQRCN*) from UTF-8 byte lists
with StrFromAsc, because the ZScript must stay ASCII. This script replaces
each of those byte lists with the Japanese text below; everything else is
copied unchanged, so the logic stays identical to the Chinese build.
After changing the panel, compile it in ZBrush 2022 / 2025 / 2026 and copy
the three .zsc files to plugin/ja (Install.ps1 installs the matching one).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "plugin" / "cn" / "LocalQuadRetopo.txt"
DST = ROOT / "plugin" / "ja" / "LocalQuadRetopo.txt"

PAL = "ZPlugin:局所四角リトポ"
JA = {
    "LQRCN2": "先に編集可能なポリメッシュを選んでください。",
    "LQRCN3": "必要な ZBrush の機能のうち ",
    "LQRCN4": " 個が使えません。停止しました。",
    "LQRCN15": "検証に失敗しました。レポート：",
    "LQRCN16": "検証プログラムが応答しません。元のモデルを残しました。",
    "LQRCN20": "現在のツールには戻せる前回の結果がありません。",
    "LQRCN22": "先に T で編集モードにし、PolyMesh3D のサブツールを選んでください。",
    "LQRCN23": "ZRemesher が使えません。最も低いサブディビジョンレベルに切り替えてください。",
    "LQRCN24": "現在のサブツールは有効な PolyMesh3D ではありません（表面積が 0）。",
    "LQRCN25": PAL + ":目標面数（0 で自動）",
    "LQRCN45": "処理できるマスクがありません。サブツールの一部だけを覆うマスクを描いてください。",
    "LQRCN51": "FreezeBorder が見つからず局所的な溶接を保証できないため、中止しました。",
    "LQRCN71": PAL,
    "LQRCN88": "0 で周囲の密度に合わせます。100 以上で目標面数を指定。実際の面数は境界と面の形で変わります。",
    "LQRCN120": PAL + ":マスクをリトポ（ハニカム）",
    "LQRCN121": "マスク部分を均一なハニカム状の四角面で作り直します。ZRemesher を使わず、最速で最も安定です。",
    "LQRCN122": "マスク範囲の自己交差が多いため、ハニカム配置に切り替えました。",
    "LQRCN110": PAL + ":推奨面数",
    "LQRCN111": "マスクを描いてから押すと、マスク周囲の面密度から推奨の目標面数を計算してスライダーに入れます。",
    "LQRCN112": "推奨の目標面数：",
    "LQRCN100": PAL + ":マスクをリトポ（規則配置）",
    "LQRCN101": "マスク後に押す。外側が規則的なグリッドならそのまま延長、違えば ZRemesher の四角面＋移行帯。できなければ理由を表示しモデルは不変。",
    "LQRCN104": PAL + ":元のモデルに戻す",
    "LQRCN105": "現在のツールで前回実行する前のサブツールに戻します。",
    "LQRCN130": "規則配置にできずモデルは不変：外側が規則グリッドでなく、ZRemesher の結果も境界に合いません。マスクや面数を変えるか、ハニカムを使って。",
    "LQRCN131": "完了：マスク外のグリッド線を延長し、新しい面は周囲と同じ密度です（目標面数は使っていません）。",
    "LQRCN132": "完了。目標面数 ",
    "LQRCN133": " が推奨値 ",
    "LQRCN134": " と大きく違うので、つながりが不自然かもしれません。「推奨面数」を押すかスライダーを 0 に。",
    "LQRCN140": PAL + ":局所 ZRemesh",
    "LQRCN141": "マスク範囲だけ ZRemesher を実行し、外側は変えません。ZRemesher パネルの設定（Adaptive、グループ保持、ガイドカーブ）を使い、境界に合わなければ移行帯を追加。",
    "LQRCN142": PAL + ":局所 DynaMesh",
    "LQRCN143": "マスク範囲だけ DynaMesh で均一な四角面に作り直し、外側は不変、境界は点ごとに溶接。目標面数 0 で周囲と同じ密度。サブディビジョンなしが必要。",
    "LQRCN144": "DynaMesh が使えません。先にサブディビジョンレベルを削除してください（Geometry > Del Lower / Del Higher）。",
    "LQRCN145": "DynaMesh ボタンが見つからないため停止しました。",
    "LQRCN146": "局所 DynaMesh がマスク境界につながらず、モデルは変えていません。マスクを大きくするか面数を変えて再試行してください。",
    "LQRCN147": "完了：ZRemesher の結果をそのまま使いました。",
    "LQRCN148": "完了：ZRemesher の中央の規則的なブロックを残し、境界に移行帯を 1 周追加しました。",
    "LQRCN149": "局所 ZRemesh がマスク境界につながらず、モデルは変えていません。マスクや面数を変えるか、局所 DynaMesh を使ってください。",
    "LQRCN150": "マスク範囲の自己交差が多く、ZRemesher で ZBrush が落ちる恐れがあるため停止しました。局所 DynaMesh かハニカムを使ってください。",
    "LQRCN151": "完了：マスク範囲を DynaMesh で作り直し、境界と溶接しました。",
}

CHUNK = 9
LINE = re.compile(r"^(\s*)\[VarSet,\s*(LQRCN\d+),\s*\[StrMerge,\s*(#\w+\s*,\s*)?.*StrFromAsc.*\]\]\s*$")


def chain(indent, var, text):
    data = text.encode("utf-8")
    assert len(data) < 250, (var, len(data))
    assert ":" not in text.replace(PAL + ":", "", 1).replace(PAL, "") or not text.startswith("ZPlugin"), var
    parts = ["[StrFromAsc, %d]" % b for b in data]
    out = ["%s[VarSet, %s, [StrMerge, %s]]" % (indent, var, ",".join(parts[:CHUNK]))]
    for i in range(CHUNK, len(parts), CHUNK):
        out.append("%s[VarSet, %s, [StrMerge, #%s, %s]]" % (indent, var, var, ",".join(parts[i:i + CHUNK])))
    return out


def main():
    src = SRC.read_bytes().decode("ascii")
    nl = "\r\n" if "\r\n" in src else "\n"
    out, done = [], set()
    for line in src.split(nl):
        m = LINE.match(line)
        if m:
            indent, var = m.group(1), m.group(2)
            if var not in JA:
                raise SystemExit("no Japanese text for " + var)
            if var not in done:          # first line of the chain: write the whole Japanese chain
                out.extend(chain(indent, var, JA[var]))
                done.add(var)
            continue
        out.append(line.replace("StrFromAsc supplies the Chinese UI strings.",
                                "StrFromAsc supplies the Japanese UI strings (built by tools/make_ja.py)."))
    missing = set(JA) - done
    if missing:
        raise SystemExit("not used: %s" % sorted(missing))
    text = nl.join(out)
    text.encode("ascii")
    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_bytes(text.encode("ascii"))
    print("written", DST, len(text), "bytes,", len(done), "strings")


if __name__ == "__main__":
    main()
