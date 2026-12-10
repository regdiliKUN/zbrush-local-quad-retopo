param(
    [string]$ZBrushDirectory,
    [switch]$InstallPython
)
$ErrorActionPreference = 'Stop'
$version = '1.5.1'
$workFolder = 'C:\LQR'
$privatePython = Join-Path $workFolder 'python'
$pluginName = 'LocalQuadRetopo.txt'
$compiled2022 = 'LocalQuadRetopo_2022.zsc'
$compiled2025 = 'LocalQuadRetopo_2025.zsc'
$compiled2026 = 'LocalQuadRetopo_2026.zsc'
$files = @('lqr_validate.py', 'lqr_run_pipeline.py', 'lqr_recover.py', 'lqr_local.py', 'lqr_mrgb.py', 'grid_continue.py', 'lqr_dyna.py',
           'recovery_geometry.py', 'patch_remesh.py', 'core_patch.py', 'LqrLaunch.exe')
# Python 3.12.10 is the last 3.12 release with Windows binaries.
$pythonUrls = @(
    'https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip',
    'https://registry.npmmirror.com/-/binary/python/3.12.10/python-3.12.10-embed-amd64.zip'
)
$getPipUrls = @('https://bootstrap.pypa.io/get-pip.py')
# Empty entry = the default package index; the others are mirrors tried in turn.
$pipIndexes = @('', 'https://pypi.tuna.tsinghua.edu.cn/simple', 'https://mirrors.aliyun.com/pypi/simple/')
$pythonCheck = '-c "import numpy, scipy, sys; from scipy.optimize import milp; print(sys.executable)"'
$selfTest = '-c "import sys, lqr_run_pipeline, lqr_recover, lqr_local, lqr_mrgb, grid_continue, lqr_dyna, core_patch, patch_remesh, recovery_geometry, lqr_validate; sys.exit(lqr_validate.main([''--self-test'']))"'

function Say([string]$text, [string]$color = 'Gray') {
    Write-Host $text -ForegroundColor $color
}

# Runs a program without showing its output. Never throws.
function Invoke-Quiet([string]$exe, [string]$arguments) {
    try {
        $info = New-Object System.Diagnostics.ProcessStartInfo
        $info.FileName = $exe
        $info.Arguments = $arguments
        $info.WorkingDirectory = $workFolder
        $info.UseShellExecute = $false
        $info.CreateNoWindow = $true
        $info.RedirectStandardOutput = $true
        $info.RedirectStandardError = $true
        $process = [System.Diagnostics.Process]::Start($info)
        $errors = $process.StandardError.ReadToEndAsync()
        $output = $process.StandardOutput.ReadToEnd()
        $process.WaitForExit()
        return @{ Code = $process.ExitCode; Output = $output.Trim(); Errors = $errors.Result.Trim() }
    } catch {
        return @{ Code = -1; Output = ''; Errors = $_.Exception.Message }
    }
}

# Returns the interpreter path if it can run the plugin, otherwise $null.
function Test-Python([string]$exe) {
    if (-not $exe) { return $null }
    $exe = $exe.Trim().Trim('"')
    if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) { return $null }
    # The WindowsApps entry is only a shortcut to the Microsoft Store.
    if ($exe -like '*\WindowsApps\*') { return $null }
    $result = Invoke-Quiet $exe $pythonCheck
    if ($result.Code -ne 0 -or -not $result.Output) { return $null }
    return (($result.Output -split "`r?`n")[-1]).Trim()
}

function Find-Python {
    $candidates = New-Object System.Collections.Generic.List[string]
    $candidates.Add((Join-Path $privatePython 'python.exe'))
    $saved = Join-Path $workFolder 'lqr_python_path.txt'
    if (Test-Path -LiteralPath $saved -PathType Leaf) {
        $candidates.Add(([IO.File]::ReadAllText($saved)).Trim())
    }
    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        $result = Invoke-Quiet $launcher.Source '-3 -c "import sys; print(sys.executable)"'
        if ($result.Code -eq 0 -and $result.Output) { $candidates.Add($result.Output) }
    }
    foreach ($command in @(Get-Command python.exe -All -ErrorAction SilentlyContinue)) {
        $candidates.Add($command.Source)
    }
    foreach ($candidate in $candidates) {
        $found = Test-Python $candidate
        if ($found) { return $found }
    }
    return $null
}

function Get-Download([string[]]$urls, [string]$destination, [string]$label) {
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    foreach ($url in $urls) {
        if (Test-Path -LiteralPath $destination) { Remove-Item -LiteralPath $destination -Force }
        Say "      $url"
        $ok = $false
        try {
            Start-BitsTransfer -Source $url -Destination $destination -DisplayName $label -Description 'ダウンロード中 ...' -ErrorAction Stop
            $ok = $true
        } catch {
            try {
                (New-Object System.Net.WebClient).DownloadFile($url, $destination)
                $ok = $true
            } catch {
                Say "      このアドレスは失敗しました。次のアドレスを試します。($($_.Exception.Message))" 'Yellow'
            }
        }
        if ($ok -and (Test-Path -LiteralPath $destination) -and (Get-Item -LiteralPath $destination).Length -gt 0) {
            return
        }
    }
    throw "$label をダウンロードできませんでした。ネット接続を確認して INSTALL.bat を再実行してください。"
}

# Installs a private Python with NumPy and SciPy into C:\LQR\python.
# Sets $script:pythonPath. Output of pip goes straight to the window.
function Install-PrivatePython {
    Say ''
    Say '使える Python が見つからないため、今からインストールします。' 'Cyan'
    Say "  インストール先：$privatePython" 'Cyan'
    Say '  このプラグイン専用です。PC にすでにある Python は変更しません。' 'Cyan'
    Say '  約 60 MB をダウンロードします（初回のインストール時のみ）。' 'Cyan'
    Say ''
    $temp = Join-Path $env:TEMP ('lqr_setup_' + [Guid]::NewGuid().ToString('N'))
    New-Item -Path $temp -ItemType Directory | Out-Null
    # pip writes warnings to its error stream; Windows PowerShell 5.1 can turn
    # those into fatal errors under 'Stop'. Exit codes are checked instead.
    $previous = $ErrorActionPreference
    try {
        Say '[1/3] Python をダウンロード中（約 11 MB）...' 'White'
        $zip = Join-Path $temp 'python.zip'
        Get-Download $pythonUrls $zip 'Python 3.12'
        if (Test-Path -LiteralPath $privatePython) {
            Remove-Item -LiteralPath $privatePython -Recurse -Force
        }
        Expand-Archive -LiteralPath $zip -DestinationPath $privatePython
        $exe = Join-Path $privatePython 'python.exe'
        $signature = Get-AuthenticodeSignature -FilePath $exe
        if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notlike '*Python Software Foundation*') {
            Remove-Item -LiteralPath $privatePython -Recurse -Force
            throw 'ダウンロードした Python がデジタル署名の検証に失敗したので削除しました。INSTALL.bat を再実行してください。'
        }
        # Turn on site-packages, and let the plugin's own modules be found.
        $pth = Get-ChildItem -LiteralPath $privatePython -Filter '*._pth' | Select-Object -First 1
        $lines = @([IO.File]::ReadAllLines($pth.FullName) | ForEach-Object {
            if ($_.Trim() -eq '#import site') { 'import site' } else { $_ }
        })
        $lines += $workFolder
        [IO.File]::WriteAllLines($pth.FullName, $lines)

        Say '[2/3] pip をインストール中 ...' 'White'
        $getPip = Join-Path $temp 'get-pip.py'
        Get-Download $getPipUrls $getPip 'pip'
        $ErrorActionPreference = 'Continue'
        & $exe $getPip --no-warn-script-location --disable-pip-version-check
        $ErrorActionPreference = $previous
        if ($LASTEXITCODE -ne 0) {
            throw 'pip をインストールできませんでした。ネット接続を確認して INSTALL.bat を再実行してください。'
        }

        Say '[3/3] NumPy と SciPy をダウンロード中（約 50 MB）。しばらくお待ちください ...' 'White'
        $done = $false
        foreach ($index in $pipIndexes) {
            $arguments = @('-m', 'pip', 'install', '--no-warn-script-location', '--disable-pip-version-check',
                           'numpy', 'scipy>=1.9')
            if ($index) {
                Say "      ミラーで再試行：$index" 'Yellow'
                $arguments += @('-i', $index)
            }
            $ErrorActionPreference = 'Continue'
            & $exe @arguments
            $ErrorActionPreference = $previous
            if ($LASTEXITCODE -eq 0) {
                $done = $true
                break
            }
        }
        if (-not $done) {
            throw 'NumPy / SciPy をダウンロードできませんでした。ネット接続を確認して INSTALL.bat を再実行してください。'
        }
    } finally {
        $ErrorActionPreference = $previous
        Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue
    }
    $script:pythonPath = Test-Python (Join-Path $privatePython 'python.exe')
    if (-not $script:pythonPath) {
        throw 'インストールした Python が動きません。このウィンドウのスクリーンショットを作者に送ってください。'
    }
    Say 'Python をインストールしました。' 'Green'
}

function Find-ZBrush {
    $places = New-Object System.Collections.Generic.List[string]
    $saved = Join-Path $workFolder 'lqr_zbrush_dirs.txt'
    if (Test-Path -LiteralPath $saved -PathType Leaf) {
        foreach ($line in [IO.File]::ReadAllLines($saved)) { $places.Add($line) }
    }
    $keys = @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*',
              'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*',
              'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*')
    foreach ($key in $keys) {
        foreach ($entry in @(Get-ItemProperty -Path $key -ErrorAction SilentlyContinue)) {
            if ($entry.DisplayName -like '*ZBrush*' -and $entry.InstallLocation) {
                $places.Add([string]$entry.InstallLocation)
            }
        }
    }
    foreach ($base in @($env:ProgramFiles, ${env:ProgramFiles(x86)})) {
        if (-not $base -or -not (Test-Path -LiteralPath $base)) { continue }
        $folders = @(Get-ChildItem -LiteralPath $base -Directory -ErrorAction SilentlyContinue |
                     Where-Object { $_.Name -like '*ZBrush*' -or $_.Name -like 'Pixologic*' -or $_.Name -like 'Maxon*' })
        foreach ($folder in $folders) {
            $places.Add($folder.FullName)
            foreach ($child in @(Get-ChildItem -LiteralPath $folder.FullName -Directory -ErrorAction SilentlyContinue |
                                 Where-Object { $_.Name -like '*ZBrush*' })) {
                $places.Add($child.FullName)
            }
        }
    }
    $result = @()
    foreach ($place in $places) {
        $dir = ([string]$place).Trim().Trim('"').TrimEnd('\')
        if ($dir -and (Test-Path -LiteralPath (Join-Path $dir 'ZBrush.exe') -PathType Leaf)) {
            $full = (Resolve-Path -LiteralPath $dir).Path
            if ($result -notcontains $full) { $result += $full }
        }
    }
    return $result
}

function Get-ZBrushYear([string]$dir) {
    $info = (Get-Item -LiteralPath (Join-Path $dir 'ZBrush.exe')).VersionInfo
    foreach ($text in @($info.ProductVersion, $info.FileVersion, $info.ProductName, $dir)) {
        if ($text -and ([string]$text -match '(20[1-9][0-9])')) { return [int]$Matches[1] }
    }
    return 0
}

function Select-ZBrush {
    if ($ZBrushDirectory) {
        $choice = $ZBrushDirectory
    } else {
        # Always ask: a ZBrush outside Program Files may not be found, and
        # installing silently into the only one found could be the wrong one.
        $found = @(Find-ZBrush)
        if ($found.Count -gt 0) {
            Say '次の ZBrush が見つかりました。インストール先を選んでください：' 'White'
            for ($i = 0; $i -lt $found.Count; $i++) {
                Say ('  {0}. ZBrush {1}    {2}' -f ($i + 1), (Get-ZBrushYear $found[$i]), $found[$i]) 'White'
            }
            Say '  0. 一覧にない（フォルダのパスを入力）' 'White'
            $answer = ([string](Read-Host '番号を入力して Enter（Enter だけなら 1）')).Trim()
            if (-not $answer) { $answer = '1' }
            if ($answer -match '^\d+$' -and [int]$answer -ge 1 -and [int]$answer -le $found.Count) {
                $choice = $found[[int]$answer - 1]
            } elseif ($answer -eq '0') {
                $choice = Read-Host 'ZBrush.exe があるフォルダを入力して Enter'
            } else {
                $choice = $answer
            }
        } else {
            Say 'ZBrush のインストール先が自動で見つかりませんでした。' 'Yellow'
            $choice = Read-Host 'ZBrush.exe があるフォルダを入力して Enter'
        }
    }
    $choice = ([string]$choice).Trim().Trim('"').TrimEnd('\')
    if ($choice -like '*\ZBrush.exe') { $choice = Split-Path -Parent $choice }
    if (-not $choice -or -not (Test-Path -LiteralPath (Join-Path $choice 'ZBrush.exe') -PathType Leaf)) {
        throw "$choice に ZBrush.exe がありません。"
    }
    return (Resolve-Path -LiteralPath $choice).Path
}

function Copy-Checked([string]$source, [string]$destination, [string]$backupFolder) {
    if (Test-Path -LiteralPath $destination) {
        if ((Get-FileHash -LiteralPath $source).Hash -eq (Get-FileHash -LiteralPath $destination).Hash) {
            return
        }
        Copy-Item -LiteralPath $destination -Destination $backupFolder
    }
    Copy-Item -LiteralPath $source -Destination $destination
    if ((Get-FileHash -LiteralPath $source).Hash -ne (Get-FileHash -LiteralPath $destination).Hash) {
        throw "コピーしたファイルが元と一致しません：$destination"
    }
    # Files from a downloaded zip carry an internet mark; without removing it
    # Windows may stop LqrLaunch.exe with a security prompt.
    Unblock-File -LiteralPath $destination -ErrorAction SilentlyContinue
}

try {
    Say "局所四角リトポ（Local Quad Retopo）$version インストーラー" 'Cyan'
    Say ''
    foreach ($name in @($pluginName) + $files) {
        if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot $name) -PathType Leaf)) {
            throw "パッケージが不完全です（$name がありません）。zip 全体をもう一度解凍してください。"
        }
    }
    New-Item -Path $workFolder -ItemType Directory -Force | Out-Null

    # ---- ZBrush ------------------------------------------------------------
    $zbrush = Select-ZBrush
    $exe = Join-Path $zbrush 'ZBrush.exe'
    $year = Get-ZBrushYear $zbrush
    if ($year -eq 0) {
        Say 'この ZBrush のバージョンを判別できないため、ZBrush 2025 として扱います。' 'Yellow'
        $year = 2025
    }
    Say "インストール先：ZBrush $year    $zbrush" 'White'
    if ($year -lt 2022) {
        Say "このプラグインは ZBrush 2022 / 2025 / 2026 でのみ確認済みです。ZBrush $year では動かない可能性があります。" 'Yellow'
        $go = [string](Read-Host 'それでもインストールしますか？ 続けるなら Y、それ以外で中止')
        if ($go.Trim() -notmatch '^[Yy]') { throw 'インストールを中止しました。' }
    }
    if (Get-Process -Name ZBrush -ErrorAction SilentlyContinue | Where-Object { -not $_.Path -or $_.Path -eq $exe }) {
        throw 'ZBrush が起動中です。作業を保存して ZBrush を終了してから、INSTALL.bat を再実行してください。'
    }

    # ---- Python ------------------------------------------------------------
    Say ''
    Say 'Python を確認中 ...' 'White'
    $script:pythonPath = $null
    if (-not $InstallPython) { $script:pythonPath = Find-Python }
    if ($script:pythonPath) {
        Say "インストール済みの Python を使います：$script:pythonPath" 'Green'
    } else {
        Install-PrivatePython
    }
    $python = $script:pythonPath

    # ---- Files -------------------------------------------------------------
    Say ''
    Say 'プラグインのファイルをコピー中 ...' 'White'
    # ZBrush 2026.1 dropped ZStartup from the install folder: built-in and
    # third-party plug-ins now live in ZData\ZPlugs64. Older versions keep
    # using ZStartup\ZPlugs64.
    if ($year -ge 2026) { $pluginFolder = Join-Path $zbrush 'ZData\ZPlugs64' }
    else { $pluginFolder = Join-Path $zbrush 'ZStartup\ZPlugs64' }
    New-Item -Path $pluginFolder -ItemType Directory -Force | Out-Null
    $backupFolder = Join-Path $workFolder ('backup_143_' + (Get-Date -Format 'yyyyMMdd_HHmmss_fff'))
    New-Item -Path $backupFolder -ItemType Directory | Out-Null
    foreach ($name in $files) {
        Copy-Checked (Join-Path $PSScriptRoot $name) (Join-Path $workFolder $name) $backupFolder
    }
    $pythonConfig = Join-Path $workFolder 'lqr_python_path.txt'
    if (Test-Path -LiteralPath $pythonConfig -PathType Leaf) {
        Copy-Item -LiteralPath $pythonConfig -Destination $backupFolder
    }
    [IO.File]::WriteAllText($pythonConfig, $python)

    # The panel script declares the interface version it was written for.
    # ZBrush 2022.0.5 ships its own scripts with [IConfig,2021] and
    # [IConfig,4.8]; 2021 is the newest value known to work before 2025.
    if ($year -ge 2025) { $config = 2025 } else { $config = [Math]::Min($year, 2021) }
    $pluginText = [IO.File]::ReadAllText((Join-Path $PSScriptRoot $pluginName))
    if ($config -ne 2025) {
        if (-not $pluginText.Contains('[IConfig, 2025]')) { throw 'プラグインのファイルが壊れています。zip 全体をもう一度解凍してください。' }
        $pluginText = $pluginText.Replace('[IConfig, 2025]', "[IConfig, $config]")
    }
    $destination = Join-Path $pluginFolder $pluginName
    $legacySource = Join-Path $pluginFolder 'LocalQuadRetopo.v113.bak.txt'
    if (Test-Path -LiteralPath $legacySource -PathType Leaf) {
        Move-Item -LiteralPath $legacySource -Destination $backupFolder
    }
    if (Test-Path -LiteralPath $destination) {
        Copy-Item -LiteralPath $destination -Destination $backupFolder
    }
    [IO.File]::WriteAllText($destination, $pluginText, [Text.Encoding]::ASCII)
    (Get-Item -LiteralPath $destination).LastWriteTimeUtc = [DateTime]::UtcNow
    if ([IO.File]::ReadAllText($destination) -ne $pluginText) {
        throw "コピーしたファイルが元と一致しません：$destination"
    }

    # ZBrush only loads compiled .zsc files from ZPlugs64 at startup; a .txt
    # there is ignored unless a .zsc of the same name already exists. So each
    # version gets a copy compiled by that version, dated after the .txt so
    # ZBrush does not try to recompile it.
    # A .zsc compiled by one version is not accepted by another (2025's build
    # crashes 2026 on load), so each major version gets its own compiled panel.
    if ($year -ge 2026) { $compiledSource = $compiled2026 }
    elseif ($year -ge 2025) { $compiledSource = $compiled2025 }
    else { $compiledSource = $compiled2022 }
    $compiledDestination = Join-Path $pluginFolder 'LocalQuadRetopo.zsc'
    if (Test-Path -LiteralPath $compiledDestination) {
        Copy-Item -LiteralPath $compiledDestination -Destination $backupFolder
        Remove-Item -LiteralPath $compiledDestination -Force
    }
    $script:manualLoad = $null
    if (Test-Path -LiteralPath (Join-Path $PSScriptRoot $compiledSource) -PathType Leaf) {
        Copy-Checked (Join-Path $PSScriptRoot $compiledSource) $compiledDestination $backupFolder
        (Get-Item -LiteralPath $compiledDestination).LastWriteTimeUtc = [DateTime]::UtcNow.AddSeconds(5)
    } else {
        $script:manualLoad = $destination
    }

    $savedDirs = Join-Path $workFolder 'lqr_zbrush_dirs.txt'
    $known = @()
    if (Test-Path -LiteralPath $savedDirs -PathType Leaf) { $known = @([IO.File]::ReadAllLines($savedDirs)) }
    if ($known -notcontains $zbrush) { [IO.File]::WriteAllLines($savedDirs, @($known + $zbrush)) }

    # ---- Check -------------------------------------------------------------
    Say ''
    Say 'インストールを確認中 ...' 'White'
    $test = Invoke-Quiet $python $selfTest
    if ($test.Code -ne 0) {
        Say $test.Output
        Say $test.Errors
        throw 'インストール後の自己診断に失敗しました。このウィンドウのスクリーンショットを作者に送ってください。'
    }

    Say ''
    Say "インストール完了：局所四角リトポ $version" 'Green'
    Say "  ZBrush: ZBrush $year    $zbrush" 'Green'
    Say "  Python: $python" 'Green'
    Say "  古いファイルのバックアップ：$backupFolder" 'Green'
    Say ''
    Say 'ZBrush を起動し、Zプラグイン メニューの「局所四角リトポ」を開いてください。' 'White'
    if ($script:manualLoad) {
        Say ''
        Say "このパッケージには ZBrush $year 用のコンパイル済みパネルがないので、一度だけ手で読み込んでください：" 'Yellow'
        Say '  ZBrush を起動し Zscript > Load で下のファイルを選びます。次回からは自動で読み込まれます。' 'Yellow'
        Say "    $script:manualLoad" 'Yellow'
    }
} catch {
    Say ''
    Say "インストールが完了しませんでした：$($_.Exception.Message)" 'Red'
    exit 1
}
