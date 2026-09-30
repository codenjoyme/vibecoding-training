#requires -RunAsAdministrator
#requires -Modules Hyper-V
[CmdletBinding()]
param(
    [string]$VMName = "WinDev-VSCode"
)

$vm = Get-VM -Name $VMName -ErrorAction Stop
if ($vm.State -ne "Off") {
    Stop-VM -Name $VMName -TurnOff -Force
}

$security = Get-VMSecurity -VMName $VMName
if (-not $security.KeyProtector) {
    $keyProtector = New-VMKeyProtector -LocalOnly
    Set-VMKeyProtector -VMName $VMName -KeyProtector $keyProtector.KeyProtector
}

$security = Get-VMSecurity -VMName $VMName
if (-not $security.TpmEnabled) {
    Enable-VMTPM -VMName $VMName
}

Write-Host "Virtual TPM is enabled for '$VMName'." -ForegroundColor Green
