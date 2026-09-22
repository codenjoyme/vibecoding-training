#requires -RunAsAdministrator
#requires -Modules Hyper-V
[CmdletBinding()]
param(
    [string]$VMName = "WinDev-VSCode",
    [string]$UserComment
)

if ([string]::IsNullOrWhiteSpace($UserComment)) {
    $UserComment = Read-Host "Enter a short checkpoint description"
}
if ([string]::IsNullOrWhiteSpace($UserComment)) {
    throw "A checkpoint description is required."
}

$snapshotName = "{0}_{1}" -f ($UserComment -replace "\s+", "_"), (Get-Date -Format "yyyy-MM-dd")
$vm = Get-VM -Name $VMName -ErrorAction Stop
$wasRunning = $vm.State -ne "Off"

if ($wasRunning) {
    Write-Host "Powering off '$VMName' before creating the checkpoint..." -ForegroundColor Cyan
    Stop-VM -Name $VMName -TurnOff -Force
}

Checkpoint-VM -Name $VMName -SnapshotName $snapshotName
Write-Host "Created checkpoint '$snapshotName'." -ForegroundColor Green

if ($wasRunning) {
    Start-VM -Name $VMName
}
