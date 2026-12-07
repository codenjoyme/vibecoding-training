param([switch]$NoBuild)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..\..\..\..")).Path
Set-Location $repoRoot

$suiteArgs = @(
    "-TestDir", "iterative-prompt\scripts\read-file\tests\case1",
    "-BaseImage", "python:3.12-slim",
    "-ImageName", "df-iterative-prompt-test",
    "-Pattern", "*.md",
    "-Volume", "${repoRoot}:/workspace"
)
if ($NoBuild) { $suiteArgs += "-NoBuild" }

pwsh -NoProfile -File ".\cli-test-runner\run-scenarios.ps1" @suiteArgs
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
