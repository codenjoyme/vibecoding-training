[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$NodeHome,
    [Parameter(Mandatory = $true)]
    [string]$PythonHome
)

foreach ($path in @($NodeHome, $PythonHome)) {
    if (-not (Test-Path -LiteralPath $path -PathType Container)) {
        throw "Tool directory was not found: $path"
    }
}

[Environment]::SetEnvironmentVariable("NODE_HOME", $NodeHome, "User")
[Environment]::SetEnvironmentVariable("PYTHON_HOME", $PythonHome, "User")

$currentPath = [Environment]::GetEnvironmentVariable("Path", "User")
$entries = @($currentPath -split ";" | Where-Object { $_ })
$additions = @($NodeHome, $PythonHome, (Join-Path $PythonHome "Scripts"))
foreach ($entry in $additions) {
    if ((Test-Path -LiteralPath $entry) -and ($entries -notcontains $entry)) {
        $entries += $entry
    }
}
[Environment]::SetEnvironmentVariable("Path", ($entries -join ";"), "User")

Write-Host "NODE_HOME, PYTHON_HOME, and the user PATH were updated. Open a new terminal before testing node or python." -ForegroundColor Green
