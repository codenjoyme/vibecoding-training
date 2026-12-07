param([switch]$NoBuild)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "../../..")).Path
Set-Location $repoRoot

$suites = @(
    "iterative-prompt/scripts/index/tests/case1/test.ps1",
    "iterative-prompt/scripts/find/tests/case1/test.ps1",
    "iterative-prompt/scripts/read-file/tests/case1/test.ps1",
    "iterative-prompt/scripts/write/tests/case1/test.ps1",
    "iterative-prompt/scripts/status/tests/case1/test.ps1",
    "iterative-prompt/scripts/watch/tests/case1/test.ps1",
    "iterative-prompt/scripts/beep/tests/case1/test.ps1"
)
$reuseImage = [bool]$NoBuild
foreach ($suite in $suites) {
    $suiteArgs = @("-NoProfile", "-File", $suite)
    if ($reuseImage) { $suiteArgs += "-NoBuild" }
    & pwsh @suiteArgs
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    $reuseImage = $true
}

$integrationArgs = @(
    "-TestDir", "iterative-prompt/tests/case1",
    "-BaseImage", "python:3.12-slim",
    "-ImageName", "df-iterative-prompt-test",
    "-Volume", "${repoRoot}:/workspace",
    "-NoBuild"
)
pwsh -NoProfile -File ".\cli-test-runner\run-scenarios.ps1" @integrationArgs
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }