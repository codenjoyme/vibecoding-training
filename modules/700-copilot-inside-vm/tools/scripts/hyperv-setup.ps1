#requires -RunAsAdministrator
[CmdletBinding()]
param()

Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All -NoRestart
Write-Host "Hyper-V is enabled. Restart Windows if the feature requests it." -ForegroundColor Green
