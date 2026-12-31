# Checks the two packages for Windows without installing anything:
#   powershell -ExecutionPolicy Bypass -File scripts\check_windows_package.ps1
# It unpacks both into a new temporary folder (the .msi with "msiexec /a", which installs nothing), compares them, starts the
# programs there with temporary data folders, and reads the tables of the installer. A window opens for some seconds.
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$version = [regex]::Match([IO.File]::ReadAllText("$repo\lab_system\version.blood"), 'VERSION[^"\n]*"(\d+\.\d+\.\d+)"').Groups[1].Value
$msi = "$repo\build\OptoTable-$version.msi"
function Must($ok, $what) { if (-not $ok) { throw "FAILED: $what" }; "ok: $what" }

$new = Join-Path ([IO.Path]::GetTempPath()) ('optotable-check-' + [Guid]::NewGuid().ToString('N').Substring(0, 8))
New-Item -ItemType Directory $new | Out-Null
try {
    # ---- the tables ----
    $wi = New-Object -ComObject WindowsInstaller.Installer
    $db = $wi.GetType().InvokeMember('OpenDatabase', 'InvokeMethod', $null, $wi, @($msi, 0))
    function Rows($sql, $n) {
        $v = $db.GetType().InvokeMember('OpenView', 'InvokeMethod', $null, $db, @($sql))
        [void]$v.GetType().InvokeMember('Execute', 'InvokeMethod', $null, $v, $null)
        while ($r = $v.GetType().InvokeMember('Fetch', 'InvokeMethod', $null, $v, $null)) { , @(for ([int]$i = 1; $i -le $n; $i++) { $r.GetType().InvokeMember('StringData', 'GetProperty', $null, $r, [object[]]@($i)) }) }
        [void]$v.GetType().InvokeMember('Close', 'InvokeMethod', $null, $v, $null)
    }
    $prop = @{}; Rows 'SELECT `Property`, `Value` FROM `Property`' 2 | ForEach-Object { $prop[$_[0]] = $_[1] }
    Must ($prop.UpgradeCode -eq '{6F1B7A52-3C0E-4D8B-9E47-2A5D8C1F0B93}' -and $prop.ProductVersion -eq $version -and $prop.ProductName -eq 'OptoTable' -and $prop.ALLUSERS -eq '1') "installer: OptoTable $version for all users, with the UpgradeCode of the older versions"
    $up = @(Rows 'SELECT `VersionMin`, `VersionMax`, `Attributes`, `ActionProperty` FROM `Upgrade`' 4)
    Must (@($up | Where-Object { $_[1] -eq $version -and -not ([int]$_[2] -band 2) }).Count -eq 1) "it removes each version below $version"
    $seq = @{}; Rows 'SELECT `Action`, `Sequence` FROM `InstallExecuteSequence`' 2 | ForEach-Object { $seq[$_[0]] = [int]$_[1] }
    Must ($seq.RemoveExistingProducts -gt 0 -and $seq.RemoveExistingProducts -lt $seq.InstallFiles) 'it removes the older version before it puts its files there'
    $envs = @(Rows 'SELECT `Name`, `Value` FROM `Environment`' 2)
    Must ($envs.Count -eq 1 -and $envs[0][0] -eq '=-*PATH' -and $envs[0][1] -eq '[~];[INSTALLFOLDER]') 'PATH gets the folder of OptoTable at its end, and loses it when OptoTable is removed'
    # A name of more than 8 letters has a short one before it: SHORT|Name.
    $link = @(Rows 'SELECT `Directory_`, `Name`, `Target` FROM `Shortcut`' 3)
    Must ($link.Count -eq 1 -and $link[0][0] -eq 'ProgramMenuFolder' -and ($link[0][1] -replace '^.*\|') -eq 'OptoTable') 'one entry in the Start menu'
    $reg = @(Rows 'SELECT `Key`, `Value` FROM `Registry`' 2 | ForEach-Object { $_ -join ' = ' })
    Must (($reg -match '^\.labsetup = OptoTable\.Project').Count -eq 1 -and ($reg -match 'shell\\open\\command = "\[#OptoTableExe\]" "%1"').Count -eq 1) 'the file type .labsetup opens with OptoTable'
    $dirs = @(Rows 'SELECT `Directory`, `Directory_Parent`, `DefaultDir` FROM `Directory`' 3 | ForEach-Object { $_ -join ' ' })
    Must (($dirs -match '^INSTALLFOLDER ProgramFiles64Folder (\S+\|)?OptoTable$').Count -eq 1) 'folder: Program Files\OptoTable'
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($db); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($wi); $db = $null

    # ---- the files ----
    $p = Start-Process msiexec.exe -ArgumentList "/a `"$msi`" /qn TARGETDIR=`"$new\msi`"" -Wait -PassThru
    Must ($p.ExitCode -eq 0) 'the installer can be unpacked'
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory("$repo\build\OptoTable-v$version-windows-x64.zip", "$new\zip")
    $a = (Get-ChildItem "$new\msi" -Recurse -Filter optotable.exe).DirectoryName
    $b = "$new\zip\OptoTable"
    function Sums($d) { Get-ChildItem $d -Recurse -File | ForEach-Object { $_.FullName.Substring($d.Length + 1) + ' ' + (Get-FileHash $_.FullName).Hash } }
    $diff = Compare-Object (Sums $a) (Sums $b) | ForEach-Object { $_.SideIndicator + ($_.InputObject -split ' ')[0] }
    Must (($diff -join ' ') -in '=>README.txt <=installed-by-msi.txt', '<=installed-by-msi.txt =>README.txt') 'both hold the same files, apart from README.txt and installed-by-msi.txt'

    # ---- the programs, without the tools of this PC ----
    foreach ($n in 'DATA', 'CACHE', 'THEIRS') { New-Item -ItemType Directory "$new\$n" | Out-Null; Set-Item "env:LABSETUP_BLOOD_$n" "$new\$n" }
    $env:Path = "$env:SystemRoot\System32;$env:SystemRoot"
    Set-Location $new
    foreach ($d in $a, $b) {
        $what = if ($d -eq $a) { '.msi' } else { '.zip' }
        Must ((& "$d\optotable-cli.exe" --version) -match "^optotable-cli $([regex]::Escape($version))") "$what`: optotable-cli tells its version"
        Must (@(& "$d\optotable-cli.exe" catalog).Count -gt 50) "$what`: optotable-cli finds its library"
        $w = Start-Process "$d\optotable.exe" -ArgumentList '--time' -PassThru -RedirectStandardError "$new\time.txt" -RedirectStandardOutput "$new\out.txt"
        [void]$w.Handle
        Must ($w.WaitForExit(60000) -and $w.ExitCode -eq 0) "$what`: the window opens, turns the demo and closes: $((Get-Content "$new\time.txt", "$new\out.txt") -join ' | ')"
    }
} finally {
    Set-Location $repo
    if ($w -and -not $w.HasExited) { $w.Kill(); $w.WaitForExit() }
    Remove-Item -Recurse -Force $new -ErrorAction SilentlyContinue
}
