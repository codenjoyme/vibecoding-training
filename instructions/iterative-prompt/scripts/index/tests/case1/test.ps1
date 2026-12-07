param([switch]$NoBuild)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "../../../../..")).Path
Set-Location $repoRoot

$args = @(
    "-TestDir", "iterative-prompt/scripts/index/tests/case1",
    "-BaseImage", "python:3.12-slim",
    "-ImageName", "df-iterative-prompt-test",
    "-Pattern", "*.md",
    "-Volume", "${repoRoot}:/workspace"
)
if ($NoBuild) { $args += "-NoBuild" }

pwsh -NoProfile -File ".\cli-test-runner\run-scenarios.ps1" @args
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }