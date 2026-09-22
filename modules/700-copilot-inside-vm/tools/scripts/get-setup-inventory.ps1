[CmdletBinding()]
param(
    [string]$SetupPath = (Join-Path $PSScriptRoot "..\..\..\..\requests\bp\work\700-copilot-inside-vm\setup"),
    [string]$OutputPath = (Join-Path $PSScriptRoot "..\SETUP-INVENTORY.md")
)

$resolvedSetupPath = (Resolve-Path -LiteralPath $SetupPath -ErrorAction Stop).ProviderPath
$files = Get-ChildItem -LiteralPath $resolvedSetupPath -Recurse -File | Sort-Object LastWriteTime, FullName
$rootLength = $resolvedSetupPath.TrimEnd([IO.Path]::DirectorySeparatorChar).Length
$lines = [System.Collections.Generic.List[string]]::new()
$lines.Add("# Setup Artifact Inventory")
$lines.Add("")
$lines.Add("Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss K')")
$lines.Add("")
$lines.Add("| Relative path | Size (bytes) | Created | Modified |")
$lines.Add("| --- | ---: | --- | --- |")
foreach ($file in $files) {
    $relativePath = $file.FullName.Substring($rootLength + 1).Replace("\", "/")
    $created = $file.CreationTime.ToString('yyyy-MM-dd HH:mm:ss')
    $modified = $file.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')
    $lines.Add(('| `{0}` | {1} | {2} | {3} |' -f $relativePath, $file.Length, $created, $modified))
}

New-Item -ItemType Directory -Force -Path (Split-Path -Parent $OutputPath) | Out-Null
Set-Content -LiteralPath $OutputPath -Value $lines -Encoding UTF8
Write-Host "Wrote inventory to $OutputPath." -ForegroundColor Green
