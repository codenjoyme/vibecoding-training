param([switch]$NoBuild)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..\..\..')).Path
$arguments = @('-TestDir', $PSScriptRoot, '-BaseImage', 'python:3.12-slim', '-ImageName', 'df-creating-instructions-entrypoints-test', '-Volume', "${repo}:/workspace:ro")
if ($NoBuild) { $arguments += '-NoBuild' }
pwsh -NoProfile -File (Join-Path $repo 'cli-test-runner\run-scenarios.ps1') @arguments
exit $LASTEXITCODE
