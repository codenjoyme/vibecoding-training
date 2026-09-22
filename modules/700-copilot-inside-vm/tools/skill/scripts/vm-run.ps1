#requires -RunAsAdministrator
#requires -Modules Hyper-V
[CmdletBinding()]
param(
    [string]$VMName = "WinDev-VSCode"
)

Start-VM -Name $VMName -ErrorAction Stop
Start-Process -FilePath "vmconnect.exe" -ArgumentList @("localhost", $VMName)
