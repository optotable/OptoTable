# Builds the two programs and packs them:  powershell -ExecutionPolicy Bypass -File scripts\package_windows.ps1 [-SkipBuild]
#
#   build\OptoTable-VERSION.msi               the installer, made with WiX 4 or newer
#   build\OptoTable-vVERSION-windows-x64.zip  the same without installing
#
# It needs what Blood needs (README.md, "Build and test") and WiX. It installs nothing. -SkipBuild takes the programs that
# are in build\package\programs. docs/PLAN.md, "Packages for Windows", tells why things are as they are.
param([switch]$SkipBuild)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$version = [regex]::Match([IO.File]::ReadAllText("$repo\lab_system\version.blood"), 'VERSION[^"\n]*"(\d+\.\d+\.\d+)"').Groups[1].Value
if (-not $version) { throw 'lab_system\version.blood names no version' }
if ((& blood --version) -notmatch '0\.0\.27') { throw 'Blood 0.0.27 is needed' }

function Find-Newest($pattern, $what) {
    $f = Get-ChildItem $pattern -ErrorAction SilentlyContinue | Sort-Object FullName | Select-Object -Last 1
    if (-not $f) { throw "$what is missing: $pattern" }
    $f.FullName
}
$rc = Find-Newest "${env:ProgramFiles(x86)}\Windows Kits\10\bin\10.*\x64\rc.exe" 'the resource compiler of the Windows SDK'
$runtime = Find-Newest "${env:ProgramFiles(x86)}\Microsoft Visual Studio\2022\*\VC\Redist\MSVC\14.*\x64\Microsoft.VC143.CRT\vcruntime140.dll" 'the Visual C++ runtime'
$wix = if ($env:LABSETUP_WIX) { $env:LABSETUP_WIX } elseif (Get-Command wix.exe -ErrorAction SilentlyContinue) { (Get-Command wix.exe).Source } else { Find-Newest "$env:ProgramFiles\WiX Toolset v*\bin\wix.exe" 'WiX' }

$root = "$repo\build\package"
$programs = "$root\programs"
$stage = "$root\OptoTable"
New-Item -ItemType Directory -Force $programs | Out-Null
if (-not $SkipBuild) {
    # AVX2, as Blood's own default.
    if (-not $env:BLOOD_CPU) { $env:BLOOD_CPU = 'x86-64-v3' }
    Push-Location $repo
    try {
        foreach ($p in @(@('lab_app', 'optotable'), @('lab_cli', 'optotable-cli'))) {
            & blood build "$($p[0]).main" --release -o "build/package/programs/$($p[1]).exe"
            if ($LASTEXITCODE) { throw "$($p[1]) was not built" }
        }
    } finally { Pop-Location }
}
if (Test-Path $stage) { Remove-Item -Recurse -Force $stage }
New-Item -ItemType Directory -Force $stage | Out-Null

# The icon and the file properties: compiled to a .res file, whose entries Windows then puts into the program.
Add-Type -Name Resources -Namespace OptoTable -MemberDefinition @'
[DllImport("kernel32", CharSet = CharSet.Unicode, SetLastError = true)] public static extern IntPtr BeginUpdateResource(string file, bool empty);
[DllImport("kernel32", SetLastError = true)] public static extern bool UpdateResource(IntPtr h, IntPtr type, IntPtr name, ushort lang, byte[] data, int size);
[DllImport("kernel32", SetLastError = true)] public static extern bool EndUpdateResource(IntPtr h, bool discard);
'@
function Add-Resources($exe, $what) {
    $name = Split-Path $exe -Leaf
    $res = "$root\$name.res"
    $text = [IO.File]::ReadAllText("$repo\packaging\optotable.rc").Replace('@NUMBERS@', ($version -replace '\.', ',') + ',0').Replace('@VERSION@', $version).Replace('@WHAT@', $what).Replace('@FILE@', $name)
    [IO.File]::WriteAllText("$root\$name.rc", $text)
    & $rc /nologo /i "$repo\packaging" /fo $res "$root\$name.rc"
    if ($LASTEXITCODE) { throw "the resources of $name were not made" }
    $b = [IO.File]::ReadAllBytes($res)
    $h = [OptoTable.Resources]::BeginUpdateResource($exe, $false)
    if ($h -eq [IntPtr]::Zero) { throw "$name cannot be changed" }
    # Each entry: size of the data, size of the head, type, name (both as numbers here), 6 bytes, language, 8 bytes, data.
    $at = 0
    while ($at -lt $b.Length) {
        $size = [BitConverter]::ToInt32($b, $at); $head = [BitConverter]::ToInt32($b, $at + 4)
        if ($size -gt 0) {
            $data = New-Object byte[] $size
            [Array]::Copy($b, $at + $head, $data, 0, $size)
            $type = [BitConverter]::ToUInt16($b, $at + 10); $id = [BitConverter]::ToUInt16($b, $at + 14); $lang = [BitConverter]::ToUInt16($b, $at + 22)
            if (-not [OptoTable.Resources]::UpdateResource($h, [IntPtr][int]$type, [IntPtr][int]$id, $lang, $data, $size)) { throw "a resource of $name was refused" }
        }
        $at = ($at + $head + $size + 3) -band -bnot 3
    }
    if (-not [OptoTable.Resources]::EndUpdateResource($h, $false)) { throw "$name could not be written" }
}
Copy-Item "$programs\optotable.exe", "$programs\optotable-cli.exe" $stage
Add-Resources "$stage\optotable.exe" 'OptoTable'
Add-Resources "$stage\optotable-cli.exe" 'OptoTable command line'
Copy-Item $runtime $stage
Copy-Item "$repo\library" "$stage\library" -Recurse
Copy-Item "$repo\packaging\licenses" "$stage\licenses" -Recurse
Copy-Item "$repo\LICENSE" "$stage\licenses\OptoTable-LICENSE.txt"
# Texts that only concern Linux.
Remove-Item "$stage\licenses\wgpu-native-*"

# Nothing of the person who builds it may be inside.
foreach ($f in Get-ChildItem $stage -Recurse -File) {
    $t = [Text.Encoding]::GetEncoding(28591).GetString([IO.File]::ReadAllBytes($f.FullName)) -replace "`0", ''
    foreach ($w in @($repo, ($repo -replace '\\', '/'), "\$env:USERNAME\", "/$env:USERNAME/")) { if ($t.IndexOf($w, [StringComparison]::OrdinalIgnoreCase) -ge 0) { throw "$($f.Name) holds a path of this PC: $w" } }
}

$msi = "$repo\build\OptoTable-$version.msi"
& $wix build "$repo\packaging\optotable.wxs" -arch x64 -d "Version=$version" -d "StageDir=$stage" -pdbtype none -o $msi
if ($LASTEXITCODE) { throw 'the installer was not made' }

$zip = "$repo\build\OptoTable-v$version-windows-x64.zip"
if (Test-Path $zip) { Remove-Item $zip }
Copy-Item "$repo\packaging\README-Windows.txt" "$stage\README.txt"
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
$z = [IO.Compression.ZipFile]::Open($zip, 'Create')
try { foreach ($f in Get-ChildItem $stage -Recurse -File | Sort-Object FullName) { [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($z, $f.FullName, 'OptoTable/' + $f.FullName.Substring($stage.Length + 1).Replace('\', '/'), 'Optimal') } } finally { $z.Dispose() }
Get-FileHash $msi, $zip -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower())  $(Split-Path $_.Path -Leaf)  $((Get-Item $_.Path).Length) bytes" }
