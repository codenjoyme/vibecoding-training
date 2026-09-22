[CmdletBinding()]
param(
    [switch]$SkipExplorerCompatibility,
    [switch]$SkipExecutionPolicy,
    [switch]$SkipSystemInfo
)

if (-not $SkipExecutionPolicy) {
    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
}

if (-not $SkipExplorerCompatibility) {
    & reg.exe add "HKCU\Software\Classes\CLSID\{86ca1aa0-34aa-4e8b-a509-50c905bae2a2}\InprocServer32" /f /ve | Out-Null
}

if (-not $SkipSystemInfo) {
    Get-ComputerInfo | Select-Object OsName, OsEdition
}

Write-Host "Windows guest setup commands completed." -ForegroundColor Green
