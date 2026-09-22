#requires -RunAsAdministrator
[CmdletBinding()]
param(
    [ValidatePattern("^[A-Za-z]$")]
    [string]$DriveLetter = "X",
    [switch]$EnableAutoUnlock
)

$mountPoint = "{0}:" -f $DriveLetter
$volume = Get-BitLockerVolume -MountPoint $mountPoint -ErrorAction Stop
if ($volume.VolumeStatus -eq "FullyEncrypted") {
    Write-Host "$mountPoint is already encrypted." -ForegroundColor Yellow
}
else {
    $password = Read-Host "Enter the BitLocker password for $mountPoint" -AsSecureString
    Enable-BitLocker -MountPoint $mountPoint -PasswordProtector -Password $password -EncryptionMethod XtsAes256 -UsedSpaceOnly -SkipHardwareTest
}

if ($EnableAutoUnlock) {
    Enable-BitLockerAutoUnlock -MountPoint $mountPoint
    Write-Host "Automatic unlock was enabled on this host. Keep the password stored separately." -ForegroundColor Yellow
}

Get-BitLockerVolume -MountPoint $mountPoint | Select-Object MountPoint, VolumeStatus, EncryptionPercentage, ProtectionStatus
