param([switch]$NoBuild, [switch]$Local)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..\..\..')).Path
$runner = Join-Path $repo 'cli-test-runner\run-scenarios.ps1'
Push-Location $repo
try {
    $argsToRun = @('-TestDir', $PSScriptRoot, '-BaseImage', 'python:3.12-slim', '-ImageName', 'df-context-assembler-test', '-Volume', "${repo}:/workspace:ro")
    if ($NoBuild) { $argsToRun += '-NoBuild' }
    if ($Local) { $argsToRun += @('-Local', '-Shell', 'pwsh') }
    & pwsh -NoProfile -File $runner @argsToRun
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
