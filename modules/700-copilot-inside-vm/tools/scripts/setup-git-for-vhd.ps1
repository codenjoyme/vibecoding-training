[CmdletBinding()]
param(
    [string]$RepositoryUrl = "https://github.com/codenjoyme/vibecoding-training.git",
    [string]$DestinationPath = "\\tsclient\X\vibecoding-training"
)

Get-Command git -ErrorAction Stop | Out-Null
git config --global windows.appendAtomically false

if (Test-Path -LiteralPath $DestinationPath) {
    throw "The destination already exists: $DestinationPath"
}

git clone $RepositoryUrl $DestinationPath
Write-Host "Cloned the repository to $DestinationPath." -ForegroundColor Green
