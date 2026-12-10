"""Build plugin/ja/Install.ps1 from plugin/en/Install.ps1 with Japanese messages.

Run from the repository root:  python tools/make_ja_installer.py
Only user-facing text changes; every English message must be found exactly
once, so an edit to the English installer cannot silently drop a translation.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "plugin" / "en" / "Install.ps1"
DST = ROOT / "plugin" / "ja" / "Install.ps1"

MSG = [
    ("$version = '1.5.0'", "$version = '1.5.1'"),   # the Japanese edition was added in 1.5.1
    ("-Description 'Downloading ...'", "-Description 'ダウンロード中 ...'"),
    ('"      This address failed; trying the next one. ($($_.Exception.Message))"',
     '"      このアドレスは失敗しました。次のアドレスを試します。($($_.Exception.Message))"'),
    ('"$label could not be downloaded. Check the network connection and run INSTALL.bat again."',
     '"$label をダウンロードできませんでした。ネット接続を確認して INSTALL.bat を再実行してください。"'),
    ("'No usable Python was found. Installing one now.'", "'使える Python が見つからないため、今からインストールします。'"),
    ('"  Location: $privatePython"', '"  インストール先：$privatePython"'),
    ("'  It is used by this plug-in only; any Python already on this computer is left alone.'",
     "'  このプラグイン専用です。PC にすでにある Python は変更しません。'"),
    ("'  About 60 MB is downloaded, on the first installation only.'",
     "'  約 60 MB をダウンロードします（初回のインストール時のみ）。'"),
    ("'[1/3] Downloading Python (about 11 MB) ...'", "'[1/3] Python をダウンロード中（約 11 MB）...'"),
    ("'The downloaded Python failed its digital signature check and was deleted. Run INSTALL.bat again.'",
     "'ダウンロードした Python がデジタル署名の検証に失敗したので削除しました。INSTALL.bat を再実行してください。'"),
    ("'[2/3] Installing pip ...'", "'[2/3] pip をインストール中 ...'"),
    ("'pip could not be installed. Check the network connection and run INSTALL.bat again.'",
     "'pip をインストールできませんでした。ネット接続を確認して INSTALL.bat を再実行してください。'"),
    ("'[3/3] Downloading NumPy and SciPy (about 50 MB), please wait ...'",
     "'[3/3] NumPy と SciPy をダウンロード中（約 50 MB）。しばらくお待ちください ...'"),
    ('"      Retrying with mirror: $index"', '"      ミラーで再試行：$index"'),
    ("'NumPy / SciPy could not be downloaded. Check the network connection and run INSTALL.bat again.'",
     "'NumPy / SciPy をダウンロードできませんでした。ネット接続を確認して INSTALL.bat を再実行してください。'"),
    ("'The Python that was just installed does not run. Please send a screenshot of this window to the plug-in author.'",
     "'インストールした Python が動きません。このウィンドウのスクリーンショットを作者に送ってください。'"),
    ("'Python is installed.'", "'Python をインストールしました。'"),
    ("'These ZBrush installations were found. Choose one to install into:'",
     "'次の ZBrush が見つかりました。インストール先を選んでください：'"),
    ("'  0. Not listed; type the folder path'", "'  0. 一覧にない（フォルダのパスを入力）'"),
    ("'Type a number and press Enter (Enter alone picks 1)'", "'番号を入力して Enter（Enter だけなら 1）'"),
    ("'Type the folder that contains ZBrush.exe and press Enter'", "'ZBrush.exe があるフォルダを入力して Enter'"),
    ("'No ZBrush installation was found automatically.'", "'ZBrush のインストール先が自動で見つかりませんでした。'"),
    ('"ZBrush.exe was not found in $choice."', '"$choice に ZBrush.exe がありません。"'),
    ('"The copied file did not match the original: $destination"', '"コピーしたファイルが元と一致しません：$destination"'),
    ('"Local Quad Retopo $version installer"', '"局所四角リトポ（Local Quad Retopo）$version インストーラー"'),
    ('"The package is incomplete; $name is missing. Extract the whole zip file again."',
     '"パッケージが不完全です（$name がありません）。zip 全体をもう一度解凍してください。"'),
    ("'The version of this ZBrush could not be identified; treating it as ZBrush 2025.'",
     "'この ZBrush のバージョンを判別できないため、ZBrush 2025 として扱います。'"),
    ('"Installing into: ZBrush $year    $zbrush"', '"インストール先：ZBrush $year    $zbrush"'),
    ('"This plug-in is tested on ZBrush 2022, 2025 and 2026 only; it may not work in ZBrush $year."',
     '"このプラグインは ZBrush 2022 / 2025 / 2026 でのみ確認済みです。ZBrush $year では動かない可能性があります。"'),
    ("'Install anyway? Type Y to continue, anything else to cancel'",
     "'それでもインストールしますか？ 続けるなら Y、それ以外で中止'"),
    ("{ throw 'Installation cancelled.' }", "{ throw 'インストールを中止しました。' }"),
    ("'ZBrush is running. Save your work, quit ZBrush, then run INSTALL.bat again.'",
     "'ZBrush が起動中です。作業を保存して ZBrush を終了してから、INSTALL.bat を再実行してください。'"),
    ("'Checking for Python ...'", "'Python を確認中 ...'"),
    ('"Using the Python already installed: $script:pythonPath"', '"インストール済みの Python を使います：$script:pythonPath"'),
    ("'Copying the plug-in files ...'", "'プラグインのファイルをコピー中 ...'"),
    ("'The plug-in file is damaged. Extract the whole zip file again.'",
     "'プラグインのファイルが壊れています。zip 全体をもう一度解凍してください。'"),
    ("'Checking the installation ...'", "'インストールを確認中 ...'"),
    ("'The self-test after installation failed. Please send a screenshot of this window to the plug-in author.'",
     "'インストール後の自己診断に失敗しました。このウィンドウのスクリーンショットを作者に送ってください。'"),
    ('"Installed: Local Quad Retopo $version"', '"インストール完了：局所四角リトポ $version"'),
    ('"  Backup of old files: $backupFolder"', '"  古いファイルのバックアップ：$backupFolder"'),
    ("'Start ZBrush and open Local Quad Retopo in the ZPlugin menu.'",
     "'ZBrush を起動し、Zプラグイン メニューの「局所四角リトポ」を開いてください。'"),
    ('"This package has no compiled panel for ZBrush $year, so load it once by hand:"',
     '"このパッケージには ZBrush $year 用のコンパイル済みパネルがないので、一度だけ手で読み込んでください："'),
    ("'  Start ZBrush, choose Zscript > Load and pick the file below. It loads by itself after that.'",
     "'  ZBrush を起動し Zscript > Load で下のファイルを選びます。次回からは自動で読み込まれます。'"),
    ('"Installation did not finish: $($_.Exception.Message)"', '"インストールが完了しませんでした：$($_.Exception.Message)"'),
]
# the same English text appears twice in the installer
TWICE = {'"The copied file did not match the original: $destination"',
         "'Type the folder that contains ZBrush.exe and press Enter'"}


def main():
    raw = SRC.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf"), "en/Install.ps1 should have a BOM (PowerShell 5.1 reads it as UTF-8)"
    s = raw[3:].decode("utf-8")
    for en, ja in MSG:
        n = s.count(en)
        want = 2 if en in TWICE else 1
        if n != want:
            raise SystemExit("expected %d x %r, found %d" % (want, en, n))
        s = s.replace(en, ja)
    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_bytes(b"\xef\xbb\xbf" + s.encode("utf-8"))
    print("written", DST)


if __name__ == "__main__":
    main()
