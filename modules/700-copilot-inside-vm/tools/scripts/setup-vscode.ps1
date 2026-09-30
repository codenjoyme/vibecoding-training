[CmdletBinding()]
param(
    [string]$CodePath = "C:\workspaces\tools\VSCode-win32-x64-1.138.0\Code.exe",
    [string]$UserDataDir = "C:\workspaces\tools\vscode-settings\data",
    [string]$ExtensionsDir = "C:\workspaces\tools\vscode-settings\extensions",
    [string]$WorkspacePath
)

if (-not (Test-Path -LiteralPath $CodePath -PathType Leaf)) {
    throw "VS Code executable was not found: $CodePath"
}

New-Item -ItemType Directory -Force -Path $UserDataDir, $ExtensionsDir | Out-Null
$arguments = @(
    "--user-data-dir", ('"{0}"' -f $UserDataDir),
    "--extensions-dir", ('"{0}"' -f $ExtensionsDir)
)
if ($WorkspacePath) {
    $arguments += ('"{0}"' -f $WorkspacePath)
}

Start-Process -FilePath $CodePath -ArgumentList $arguments
