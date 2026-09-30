#requires -RunAsAdministrator
[CmdletBinding()]
param(
    [string]$VHDPath = "C:\workspaces\Virtual\iso\projects_share.vhdx",
    [ValidatePattern("^[A-Za-z]$")]
    [string]$DriveLetter = "X",
    [ValidateRange(1024, 67108864)]
    [int]$SizeMB = 5000,
    [string]$VolumeLabel = "AI-Projects"
)

if (Test-Path -LiteralPath $VHDPath) {
    throw "A VHD already exists at $VHDPath. Do not overwrite it accidentally."
}

$parent = Split-Path -Parent $VHDPath
New-Item -ItemType Directory -Force -Path $parent | Out-Null
$scriptFile = Join-Path $env:TEMP ("create-share-vhd-{0}.txt" -f ([guid]::NewGuid()))
$diskpartScript = @"
create vdisk file="$VHDPath" maximum=$SizeMB type=expandable
attach vdisk
convert gpt
create partition primary
format fs=ntfs label="$VolumeLabel" quick
assign letter=$DriveLetter
"@

try {
    Set-Content -LiteralPath $scriptFile -Value $diskpartScript -Encoding ASCII
    & diskpart.exe /s $scriptFile
    if ($LASTEXITCODE -ne 0) {
        throw "diskpart failed with exit code $LASTEXITCODE."
    }
}
finally {
    Remove-Item -LiteralPath $scriptFile -Force -ErrorAction SilentlyContinue
}

Write-Host "Created and mounted $VHDPath as ${DriveLetter}:." -ForegroundColor Green
