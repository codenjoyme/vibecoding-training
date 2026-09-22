#requires -RunAsAdministrator
#requires -Modules Hyper-V
[CmdletBinding()]
param(
    [string]$VMName = "WinDev-VSCode",
    [string]$SwitchName = "Real-Internet",
    [string]$NetAdapterName = "WiFi"
)

Get-NetAdapter -Name $NetAdapterName -ErrorAction Stop | Out-Null

if (-not (Get-VMSwitch -Name $SwitchName -ErrorAction SilentlyContinue)) {
    New-VMSwitch -Name $SwitchName -NetAdapterName $NetAdapterName -AllowManagementOS $true | Out-Null
}

Set-VMNetworkAdapter -VMName $VMName -SwitchName $SwitchName
Write-Host "Connected '$VMName' to external switch '$SwitchName' using '$NetAdapterName'." -ForegroundColor Green
