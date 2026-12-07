param([switch]$NoBuild)

$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "../../../../..")).Path
Set-Location $root
$runnerArgs = @(
    "-TestDir", "iterative-prompt/scripts/lifecycle/tests/case1",
    "-BaseImage", "python:3.12-bookworm",
    "-ImageName", "df-iterative-prompt-lifecycle-test",
    "-Pattern", "*.md",
    "-Volume", "${root}:/workspace"
)
if ($NoBuild) { $runnerArgs += "-NoBuild" }
pwsh -NoProfile -File ".\cli-test-runner\run-scenarios.ps1" @runnerArgs
exit $LASTEXITCODE
