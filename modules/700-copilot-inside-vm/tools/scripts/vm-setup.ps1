#requires -RunAsAdministrator
#requires -Modules Hyper-V
[CmdletBinding()]
param(
    [string]$VMName = "WinDev-VSCode",
    [Parameter(Mandatory = $true)]
    [string]$ISOPath,
    [string]$VMRoot = "C:\workspaces\Virtual\windows-vscode-copilot",
    [ValidateRange(1, 64)]
    [int]$ProcessorCount = 4,
    [UInt64]$StartupMemoryBytes = 4GB,
    [UInt64]$MinimumMemoryBytes = 2GB,
    [UInt64]$MaximumMemoryBytes = 6GB,
    [UInt64]$VhdSizeBytes = 60GB,
    [string]$SwitchName
)

if (-not (Test-Path -LiteralPath $ISOPath -PathType Leaf)) {
    throw "ISO file was not found: $ISOPath"
}

if (Get-VM -Name $VMName -ErrorAction SilentlyContinue) {
    throw "A virtual machine named '$VMName' already exists. Choose another name or remove it intentionally."
}

New-Item -ItemType Directory -Force -Path $VMRoot | Out-Null
$vhdPath = Join-Path $VMRoot "disk.vhdx"

New-VM -Name $VMName -Generation 2 -MemoryStartupBytes $StartupMemoryBytes -NewVHDPath $vhdPath -NewVHDSizeBytes $VhdSizeBytes -Path $VMRoot | Out-Null
Set-VMProcessor -VMName $VMName -Count $ProcessorCount
Set-VMMemory -VMName $VMName -DynamicMemoryEnabled $true -MinimumBytes $MinimumMemoryBytes -StartupBytes $StartupMemoryBytes -MaximumBytes $MaximumMemoryBytes

Add-VMDvdDrive -VMName $VMName -Path $ISOPath | Out-Null
$dvd = Get-VMDvdDrive -VMName $VMName
Set-VMFirmware -VMName $VMName -FirstBootDevice $dvd -EnableSecureBoot On -SecureBootTemplate "MicrosoftWindows"

if ($SwitchName) {
    if (-not (Get-VMSwitch -Name $SwitchName -ErrorAction SilentlyContinue)) {
        throw "The requested virtual switch does not exist: $SwitchName"
    }
    Set-VMNetworkAdapter -VMName $VMName -SwitchName $SwitchName
}

Write-Host "Created Generation 2 VM '$VMName' at $VMRoot." -ForegroundColor Green
