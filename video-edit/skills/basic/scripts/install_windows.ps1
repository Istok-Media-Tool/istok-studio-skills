# Everything the Istok Studio skills need on a PC with Windows 10 or 11. Each program comes ready-made from its
# own maker, into the member's own folder (%USERPROFILE%\.local\istok-studio). No administrator, no password.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File install_windows.ps1              programs + skills
#   powershell -NoProfile -ExecutionPolicy Bypass -File install_windows.ps1 -NoSkills    programs only
#
# Safe to run again: what is already there is skipped. Ends with exit code 1 if a part failed, and names it.
# Keep this file in plain ASCII: Windows PowerShell 5.1 reads anything else wrong.
param([switch]$NoSkills)
$ErrorActionPreference = 'Stop'
$Root = Join-Path $env:USERPROFILE '.local\istok-studio'
$Bin = Join-Path $Root 'bin'; $Py = Join-Path $Root 'python'; $Node = Join-Path $Root 'node'
$Fonts = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
$Tmp = Join-Path ([IO.Path]::GetTempPath()) ('istok-' + [Guid]::NewGuid().ToString('N').Substring(0, 8))
$Failed = @()
New-Item -ItemType Directory -Force $Bin, $Fonts, $Tmp | Out-Null

# Run a program and stop on its exit code. (What it writes to stderr is not an error: 5.1 would treat it as one.)
function Run([string]$Exe, [string[]]$Arguments) {
  $ErrorActionPreference = 'Continue'
  $out = & $Exe @Arguments 2>&1 | ForEach-Object { "$_" }
  if ($LASTEXITCODE -ne 0) { throw "$([IO.Path]::GetFileName($Exe)): $(($out | Select-Object -Last 4) -join ' ')" }
  $out
}
function Works([string]$Exe, [string[]]$Arguments) {
  if (-not (Test-Path $Exe)) { return $false }
  try { Run $Exe $Arguments | Out-Null; $true } catch { $false }
}
# A download counts only if it is exactly the file that was tested
function Get-Part([string]$Url, [string]$Sha, [string]$Name) {
  $f = Join-Path $Tmp $Name
  Run "$env:SystemRoot\System32\curl.exe" @('-fL', '--retry', '3', '--connect-timeout', '20', '-sS', '-o', $f, $Url) | Out-Null
  if ((Get-FileHash $f -Algorithm SHA256).Hash -ne $Sha) { throw "${Name}: not the file that was expected, not installed" }
  $f
}
# Unpack with Windows' own tar (reads .zip and .tar.gz) into an empty folder
function Expand-Part([string]$File) {
  $d = "$File.d"; New-Item -ItemType Directory -Force $d | Out-Null
  Run "$env:SystemRoot\System32\tar.exe" @('-xf', $File, '-C', $d) | Out-Null
  $d
}

# Git, only when there is none: the skills arrive through it and Claude gets bash from it. The portable edition,
# because the normal installer asks for an administrator.
function Part-Git {
  $exe = "$Root\git\cmd\git.exe"
  $g = Get-Command git.exe -ErrorAction SilentlyContinue | Select-Object -First 1
  if (-not $g -and -not (Works $exe @('--version'))) {
    $f = Get-Part 'https://github.com/git-for-windows/git/releases/download/v2.56.1.windows.2/PortableGit-2.56.1.2-64-bit.7z.exe' '61c3b2828a05e801c8b0f70abfd6df3d8af8c25dfd117d96aadb28f6f326f391' 'git.exe'
    $p = Start-Process $f -ArgumentList '-y', "-o`"$Root\git`"" -PassThru -Wait -WindowStyle Hidden
    if ($p.ExitCode -ne 0) { throw "unpacking Git: $($p.ExitCode)" }
    Run $exe @('--version') | Out-Null
  }
  if (Test-Path $exe) {
    $env:Path = "$Root\git\cmd;$env:Path"
    [Environment]::SetEnvironmentVariable('CLAUDE_CODE_GIT_BASH_PATH', "$Root\git\bin\bash.exe", 'User')
  }
}
# FFmpeg with captions (libass). ffmpeg.org links to these builds.
function Part-Ffmpeg {
  if ((Works "$Bin\ffmpeg.exe" @('-version')) -and (Works "$Bin\ffprobe.exe" @('-version'))) { return }
  $d = Expand-Part (Get-Part 'https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip' 'b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd' 'ffmpeg.zip')
  Copy-Item "$d\*\bin\ffmpeg.exe", "$d\*\bin\ffprobe.exe" $Bin -Force
  Run "$Bin\ffmpeg.exe" @('-version') | Out-Null
}
# Rubber Band from its authors: changes the tempo of music without changing its pitch
function Part-Rubberband {
  if (Works "$Bin\rubberband.exe" @('--version')) { return }
  $d = Expand-Part (Get-Part 'https://breakfastquay.com/files/releases/rubberband-4.0.0-gpl-executable-windows.zip' 'f2d47fc64dbb42f6cc62edf7933ac4fa89d8f0ef8b9cf97b6afc263a7fe05644' 'rb.zip')
  Copy-Item "$d\*\rubberband.exe", "$d\*\sndfile.dll" $Bin -Force
  Run "$Bin\rubberband.exe" @('--version') | Out-Null
}
function Part-Node {
  if (Works "$Node\node.exe" @('--version')) { return }
  $d = Expand-Part (Get-Part 'https://nodejs.org/dist/v26.15.1/node-v26.15.1-win-x64.zip' 'd2547f11d5f9b9d227c73ae32ce7c47ea9acfdf1fe77421268909c5e0c37de1e' 'node.zip')
  if (Test-Path $Node) { Remove-Item $Node -Recurse -Force }
  Move-Item (Get-ChildItem $d -Directory | Select-Object -First 1).FullName $Node
  Run "$Node\node.exe" @('--version') | Out-Null
}
# Python in its own folder, so the one the member may already have stays as it is
function Part-Python {
  $libs = 'import numpy, scipy, cv2, fontTools, PIL, mediapipe, tkinter'
  if (Works "$Py\python3.exe" @('-c', $libs)) { return }
  if (-not (Works "$Py\python.exe" @('-c', 'import tkinter'))) {
    $d = Expand-Part (Get-Part 'https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.13.18%2B20261215-x86_64-pc-windows-msvc-install_only_stripped.tar.gz' '8eeb270d51cc9cd544cb6c314719f170b251859b61016ec7915494d016ef5932' 'python.tar.gz')
    if (Test-Path $Py) { Remove-Item $Py -Recurse -Force }
    Move-Item "$d\python" $Py
  }
  Copy-Item "$Py\python.exe" "$Py\python3.exe" -Force     # the skills say python3; without this Windows opens its Store
  Run "$Py\python3.exe" @('-m', 'pip', 'install', '--quiet', '--disable-pip-version-check', '--no-warn-script-location', '--prefer-binary', 'numpy', 'scipy', 'opencv-python', 'fonttools', 'pillow', 'mediapipe') | Out-Null
  Run "$Py\python3.exe" @('-c', $libs) | Out-Null
}
function Part-Font {
  if ((Test-Path "$Fonts\InterVariable.ttf") -and (Test-Path "$Fonts\Inter-Bold.otf")) { return }
  $d = Expand-Part (Get-Part 'https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip' '9883fdd4a49d4fb66bd8177ba6625ef9a64aa45899767dde3d36aa425756b11e' 'inter.zip')
  $key = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
  if (-not (Test-Path $key)) { New-Item $key -Force | Out-Null }
  foreach ($f in @(Get-ChildItem "$d\InterVariable*.ttf") + @(Get-ChildItem "$d\extras\otf\*.otf")) {
    Copy-Item $f.FullName $Fonts -Force
    $kind = if ($f.Extension -eq '.otf') { 'OpenType' } else { 'TrueType' }
    New-ItemProperty $key -Name "$($f.BaseName) ($kind)" -Value (Join-Path $Fonts $f.Name) -PropertyType String -Force | Out-Null
  }
}
# In front of older copies, in every new program. Read and written raw, so %NAMES% in the member's PATH stay.
function Part-Settings {
  $k = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true)
  $old = [string]$k.GetValue('Path', '', 'DoNotExpandEnvironmentNames')
  $mine = @($Bin, $Py, "$Py\Scripts", $Node)
  if (Test-Path "$Root\git\cmd") { $mine += "$Root\git\cmd" }
  $rest = $old -split ';' | Where-Object { $_ -and ($mine -notcontains $_) }
  $new = ($mine + $rest) -join ';'
  if ($new -ne $old) { $k.SetValue('Path', $new, 'ExpandString') }
  $k.Close()
  # Python reads and writes text as UTF-8. Setting it this way also tells Windows that PATH has changed.
  [Environment]::SetEnvironmentVariable('PYTHONUTF8', '1', 'User')
}

function Find-Claude {
  $c = Get-Command claude.exe, claude.cmd -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($c) { return $c.Source }
  $roots = @("$env:APPDATA\Claude\claude-code") + @(Get-ChildItem "$env:LOCALAPPDATA\Packages" -Directory -Filter 'Claude_*' -ErrorAction SilentlyContinue | ForEach-Object { "$($_.FullName)\LocalCache\Roaming\Claude\claude-code" })
  $roots | Where-Object { Test-Path $_ } | ForEach-Object { Get-ChildItem $_ -Recurse -Depth 5 -Filter claude.exe -ErrorAction SilentlyContinue } |
    Sort-Object LastWriteTime | Select-Object -Last 1 -ExpandProperty FullName
}
function Part-Skills {
  if (-not (Get-Command git.exe -ErrorAction SilentlyContinue)) { throw 'Git is missing, see above' }
  $c = Find-Claude
  if (-not $c) { throw 'the claude program was not found: add the skills by hand (INSTALL.md)' }
  try { Run $c @('plugin', 'marketplace', 'add', 'Istok-Media-Tool/istok-studio-skills') | Out-Null } catch { }   # already added
  Run $c @('plugin', 'marketplace', 'update', 'istok-studio-skills') | Out-Null
  foreach ($p in 'video-edit', 'web-design', 'brand') { Run $c @('plugin', 'install', "$p@istok-studio-skills", '--scope', 'user') | Out-Null }
  # new versions arrive by themselves: one line in the member's own Claude settings, the rest stays
  $code = @'
import json, os, pathlib, shutil
p = pathlib.Path(os.environ.get('CLAUDE_CONFIG_DIR') or pathlib.Path.home() / '.claude') / 'settings.json'
t = p.read_text(encoding='utf-8-sig') if p.exists() else ''
s = json.loads(t) if t.strip() else {}
m = s.setdefault('extraKnownMarketplaces', {}).setdefault('istok-studio-skills', {})
m.setdefault('source', {'source': 'github', 'repo': 'Istok-Media-Tool/istok-studio-skills'})
if m.get('autoUpdate') is not True:
    m['autoUpdate'] = True
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists(): shutil.copy(p, p.with_name('settings.json.before-istok-studio'))
    p.write_text(json.dumps(s, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
'@
  $f = Join-Path $Tmp 'autoupdate.py'; Set-Content $f $code -Encoding Ascii
  Run "$Py\python3.exe" @($f) | Out-Null
}
# The model that finds hands in close-ups. look.py would fetch it on first use; better now than in the middle of an edit.
function Part-Hands {
  $look = Join-Path $PSScriptRoot 'look.py'
  if (-not (Test-Path $look)) {
    $look = Get-ChildItem "$env:USERPROFILE\.claude\plugins" -Recurse -Filter look.py -ErrorAction SilentlyContinue |
      Where-Object { $_.FullName -like '*video-edit*' } | Sort-Object LastWriteTime | Select-Object -Last 1 -ExpandProperty FullName
  }
  if ($look) { Run "$Py\python3.exe" @($look, '--get') | Out-Null }
}

$parts = [ordered]@{ 'Part-Git' = 'Git'; 'Part-Ffmpeg' = 'video and sound'; 'Part-Rubberband' = 'music tempo'; 'Part-Node' = 'titles and animations'
  'Part-Python' = 'music, captions and faces'; 'Part-Font' = 'the Inter font'; 'Part-Settings' = 'settings' }
if (-not $NoSkills) { $parts['Part-Skills'] = 'the Istok Studio skills' }
$parts['Part-Hands'] = 'hands in close-ups'
foreach ($p in $parts.Keys) {
  Write-Output "- $($parts[$p])"
  try { & $p } catch { Write-Output "  FAILED: $($_.Exception.Message)"; $Failed += $parts[$p] }
}
Remove-Item $Tmp -Recurse -Force -ErrorAction SilentlyContinue
if ($Failed.Count) { Write-Output "Not finished: $($Failed -join ', ')"; exit 1 }
Write-Output 'Done. Quit and reopen Claude.'
