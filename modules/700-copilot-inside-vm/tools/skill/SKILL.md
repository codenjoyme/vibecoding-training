---
name: setup-copilot-inside-hyperv-vm
description: Reproduce a Windows 11 Pro Hyper-V development VM with GitHub Copilot and an encrypted host VHDX shared through VMConnect.
version: 1.0.0
---

# Set up GitHub Copilot inside a Hyper-V VM

This skill reconstructs the working setup recorded in `../../../../requests/bp/work/700-copilot-inside-vm/setup/`: a Generation 2 Windows 11 Pro guest, Hyper-V on the host, an external network switch, VS Code with GitHub Copilot, a custom VS Code data directory, and a BitLocker-protected VHDX exposed to the guest through VMConnect Enhanced Session Mode.

Run steps marked **Host** in an elevated PowerShell on the physical Windows machine and steps marked **Guest** in the Windows 11 VM. Replace example paths and account-specific values before running commands. Never put BitLocker passwords, GitHub device codes, recovery keys, or access tokens in a script or in this document.

## Observed chronology

All files had the same filesystem `CreationTime` (`2026-09-22 01:38:19`) because they were copied into this workspace together. The table therefore uses `LastWriteTime` to reconstruct the approximate order of the original session.

| Order | Artifact | Last modified |
| ---: | --- | --- |
| 1 | [setup/vm-run.ps1](../../../../requests/bp/work/700-copilot-inside-vm/setup/vm-run.ps1) | 2026-09-21 21:40:08 |
| 2 | [setup/vm-setup.ps1](../../../../requests/bp/work/700-copilot-inside-vm/setup/vm-setup.ps1) | 2026-09-21 21:54:55 |
| 3 | [setup/enable-tpm/vm-enable-tpm(not-works).ps1](../../../../requests/bp/work/700-copilot-inside-vm/setup/enable-tpm/vm-enable-tpm%28not-works%29.ps1) | 2026-09-21 21:55:56 |
| 4 | [setup/enable-tpm/1.png](../../screenshots/enable-tpm/1.png) | 2026-09-21 21:59:53 |
| 5 | [setup/enable-tpm/2.png](../../screenshots/enable-tpm/2.png) | 2026-09-21 22:00:51 |
| 6 | [setup/vm-snapshot.ps1](../../../../requests/bp/work/700-copilot-inside-vm/setup/vm-snapshot.ps1) | 2026-09-21 22:05:25 |
| 7 | [setup/setup-windows/setup-wifi.png](../../screenshots/setup-windows/setup-wifi.png) | 2026-09-21 22:14:58 |
| 8 | [setup/setup-windows/setup-wifi.txt](../../../../requests/bp/work/700-copilot-inside-vm/setup/setup-windows/setup-wifi.txt) | 2026-09-21 22:34:43 |
| 9 | [setup/setup-vscode/1.png](../../screenshots/setup-vscode/1.png) | 2026-09-21 23:31:12 |
| 10 | [setup/setup-vscode/2.png](../../screenshots/setup-vscode/2.png) | 2026-09-21 23:31:54 |
| 11 | [setup/setup-vscode/3.png](../../screenshots/setup-vscode/3.png) | 2026-09-21 23:32:24 |
| 12 | [setup/setup-vscode/4.png](../../screenshots/setup-vscode/4.png) | 2026-09-21 23:32:33 |
| 13 | [setup/setup-vscode/5.png](../../screenshots/setup-vscode/5.png) | 2026-09-21 23:34:01 |
| 14 | [setup/setup-vscode/6.png](../../screenshots/setup-vscode/6.png) | 2026-09-21 23:35:05 |
| 15 | [setup/setup-vscode/7.png](../../screenshots/setup-vscode/7.png) | 2026-09-21 23:35:10 |
| 16 | [setup/setup-vscode/8.png](../../screenshots/setup-vscode/8.png) | 2026-09-21 23:36:05 |
| 17 | [setup/setup-vscode/9.png](../../screenshots/setup-vscode/9.png) | 2026-09-21 23:36:14 |
| 18 | [setup/setup-vscode/10.png](../../screenshots/setup-vscode/10.png) | 2026-09-21 23:36:21 |
| 19 | [setup/setup-vscode/setup-vscode.txt](../../../../requests/bp/work/700-copilot-inside-vm/setup/setup-vscode/setup-vscode.txt) | 2026-09-21 23:48:23 |
| 20 | [setup/hyperv-setup.ps1](../../../../requests/bp/work/700-copilot-inside-vm/setup/hyperv-setup.ps1) | 2026-09-21 23:50:26 |
| 21 | [setup/setup-windows/setup-windows.txt](../../../../requests/bp/work/700-copilot-inside-vm/setup/setup-windows/setup-windows.txt) | 2026-09-22 00:23:14 |
| 22 | [setup/setup-workspace-share/1.png](../../screenshots/setup-workspace-share/1.png) | 2026-09-22 01:04:43 |
| 23 | [setup/setup-workspace-share/2.png](../../screenshots/setup-workspace-share/2.png) | 2026-09-22 01:07:34 |
| 24 | [setup/setup-workspace-share/3.png](../../screenshots/setup-workspace-share/3.png) | 2026-09-22 01:08:12 |
| 25 | [setup/setup-workspace-share/4.png](../../screenshots/setup-workspace-share/4.png) | 2026-09-22 01:10:00 |
| 26 | [setup/setup-workspace-share/setup-share-folder.ps1](../../../../requests/bp/work/700-copilot-inside-vm/setup/setup-workspace-share/setup-share-folder.ps1) | 2026-09-22 01:12:15 |
| 27 | [setup/setup-workspace-share/5.png](../../screenshots/setup-workspace-share/5.png) | 2026-09-22 01:24:26 |
| 28 | [setup/setup-workspace-share/6.png](../../screenshots/setup-workspace-share/6.png) | 2026-09-22 01:26:19 |
| 29 | [setup/setup-workspace-share/7.png](../../screenshots/setup-workspace-share/7.png) | 2026-09-22 01:27:01 |
| 30 | [setup/setup-workspace-share/setup-git-for-vhd.txt](../../../../requests/bp/work/700-copilot-inside-vm/setup/setup-workspace-share/setup-git-for-vhd.txt) | 2026-09-22 01:30:31 |
| 31 | [setup/setup-workspace-share/0_3.png](../../screenshots/setup-workspace-share/0_3.png) | 2026-09-22 09:34:49 |
| 32 | [setup/setup-workspace-share/0_1.png](../../screenshots/setup-workspace-share/0_1.png) | 2026-09-22 09:35:33 |
| 33 | [setup/setup-workspace-share/0_2.png](../../screenshots/setup-workspace-share/0_2.png) | 2026-09-22 09:36:33 |
| 34 | [setup/setup-workspace-share/0_4.png](../../screenshots/setup-workspace-share/0_4.png) | 2026-09-22 09:37:19 |
| 35 | [setup/setup-vscode/11.png](../../screenshots/setup-vscode/11.png) | 2026-09-22 10:09:08 |
| 36 | [setup/setup-vscode/12.png](../../screenshots/setup-vscode/12.png) | 2026-09-22 10:09:50 |
| 37 | [setup/setup-vscode/13.png](../../screenshots/setup-vscode/13.png) | 2026-09-22 10:10:31 |

## Script map

The scripts below are the reproducible form of the original `.ps1` files and the commands that were originally stored in `.txt` files.

- [hyperv-setup.ps1](./scripts/hyperv-setup.ps1) enables the Hyper-V optional feature on the host.
- [vm-setup.ps1](./scripts/vm-setup.ps1) creates and configures the Generation 2 Windows VM.
- [vm-enable-tpm.ps1](./scripts/vm-enable-tpm.ps1) creates a local key protector and enables the virtual TPM.
- [setup-wifi.ps1](./scripts/setup-wifi.ps1) creates or reuses an external switch and connects the VM.
- [vm-run.ps1](./scripts/vm-run.ps1) starts the VM and opens VMConnect.
- [vm-snapshot.ps1](./scripts/vm-snapshot.ps1) creates a named checkpoint from a stable VM state.
- [setup-windows.ps1](./scripts/setup-windows.ps1) applies the guest execution policy, optional Explorer compatibility setting, and edition check.
- [setup-tool-paths.ps1](./scripts/setup-tool-paths.ps1) records the installed Node.js and Python locations in user environment variables and PATH.
- [setup-vscode.ps1](./scripts/setup-vscode.ps1) launches VS Code with the custom user-data and extensions directories.
- [setup-share-folder.ps1](./scripts/setup-share-folder.ps1) creates and mounts the expandable NTFS VHDX.
- [enable-share-bitlocker.ps1](./scripts/enable-share-bitlocker.ps1) encrypts the mounted share and optionally enables host auto-unlock without storing the password.
- [setup-git-for-vhd.ps1](./scripts/setup-git-for-vhd.ps1) applies the UNC-share Git setting and clones the course repository.
- [get-setup-inventory.ps1](./scripts/get-setup-inventory.ps1) regenerates a timestamped Markdown inventory when the evidence folder changes.

## 0. Prepare the host

- **Host:** Keep the Windows 11 Pro ISO available and note its full path, for example `C:\workspaces\Virtual\iso\Win11_25H2_English_x64_v2.iso`.
- **Host:** Open PowerShell as Administrator because Hyper-V, virtual switches, VHDX creation, BitLocker, and VM security settings require elevation.
- **Host:** Allow scripts only in the current PowerShell process while bootstrapping the host:

```powershell
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
```

This matches the original host command and disappears when the terminal closes; it does not weaken the machine-wide policy.

## 1. Enable Hyper-V

- **Host:** Run the helper:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\hyperv-setup.ps1
```

- **Host:** Restart Windows if the optional-feature command requests it.

The script wraps the original `Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All` command and uses `-NoRestart` so the reboot remains explicit.

## 2. Create the Windows 11 VM

- **Host:** Choose a VM root and run the script with the real ISO path:

```powershell
$iso = "C:\workspaces\Virtual\iso\Win11_25H2_English_x64_v2.iso"
.\modules\700-copilot-inside-vm\tools\skill\scripts\vm-setup.ps1 -ISOPath $iso -VMRoot "C:\workspaces\Virtual\windows-vscode-copilot"
```

- **Host:** If the external switch already exists, pass it during creation or attach it later:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\vm-setup.ps1 -ISOPath $iso -VMRoot "C:\workspaces\Virtual\windows-vscode-copilot" -SwitchName "Real-Internet"
```

The helper creates the 60 GB VHDX, Generation 2 VM, four virtual processors, dynamic memory from 2 GB to 6 GB with a 4 GB startup value, the DVD drive, and Microsoft Secure Boot. Generation 2 and Secure Boot are the prerequisites for the Windows 11 installation path and for the virtual TPM configuration in the next step.

- **Host:** Verify in Hyper-V Manager that `WinDev-VSCode` is Generation 2 and powered off. The original VM overview is [shown here](../../screenshots/enable-tpm/1.png).

## 3. Enable the virtual TPM

- **Host:** With the VM powered off, run:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\vm-enable-tpm.ps1 -VMName "WinDev-VSCode"
```

The important ordering is to create a local key protector before calling `Enable-VMTPM`. The original file is named [vm-enable-tpm(not-works).ps1](../../../../requests/bp/work/700-copilot-inside-vm/setup/enable-tpm/vm-enable-tpm%28not-works%29.ps1); use the corrected helper in this skill because it checks and creates the key protector first.

- **Host:** If the cmdlet path fails, open VM Settings, select **Security**, enable **Trusted Platform Module**, keep **Secure Boot** enabled with the **Microsoft Windows** template, and apply the change. The recorded security page is [enable-tpm/2.png](../../screenshots/enable-tpm/2.png).

## 4. Give the VM network access

- **Host:** First inspect the exact physical adapter name because it varies by machine:

```powershell
Get-NetAdapter | Select-Object Name, Status, InterfaceDescription
```

- **Host:** Create or reuse an external switch bound to that adapter:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\setup-wifi.ps1 -VMName "WinDev-VSCode" -SwitchName "Real-Internet" -NetAdapterName "WiFi"
```

The helper deliberately creates the switch before attaching the VM. The original notes attempted `Set-VMNetworkAdapter` before `New-VMSwitch`; the corrected order avoids a missing-switch error while preserving the intended external network behavior.

- **Host:** The manual equivalent is:

```powershell
New-VMSwitch -Name "Real-Internet" -NetAdapterName "WiFi" -AllowManagementOS $true
Set-VMNetworkAdapter -VMName "WinDev-VSCode" -SwitchName "Real-Internet"
```

- **Host:** If the switch already exists, omit `New-VMSwitch` and run only the `Set-VMNetworkAdapter` command or the helper.

- **Guest:** During Windows OOBE, the network page may still show no adapter even when the host switch is correct. The recorded page is [setup-windows/setup-wifi.png](../../screenshots/setup-windows/setup-wifi.png).

## 5. Install Windows 11 Pro

- **Host:** Start the VM and open its console:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\vm-run.ps1 -VMName "WinDev-VSCode"
```

- **Guest:** Complete the Windows installer from the attached ISO and select Windows 11 Pro.
- **Guest:** If OOBE blocks on the network page, press `Shift+F10`, type the following in the command prompt, and allow the VM to restart:

```text
OOBE\BYPASSNRO
```

- **Guest:** After the restart, choose **I don't have internet** and continue with the limited setup path. This is a manual OOBE action because the installer UI, reboot, and account choices cannot be made reliably by a host PowerShell script.

## 6. Apply the initial guest setup

- **Guest:** Open PowerShell and run:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\setup-windows.ps1
```

The script performs the original guest commands: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force`, the optional legacy Explorer context-menu registry value, and `Get-ComputerInfo | Select-Object OsName, OsEdition`. The policy is scoped to the current guest user and is separate from the temporary host policy.

- **Guest:** If you prefer the individual commands, run:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
reg add "HKCU\Software\Classes\CLSID\{86ca1aa0-34aa-4e8b-a509-50c905bae2a2}\InprocServer32" /f /ve
Get-ComputerInfo | Select-Object OsName, OsEdition
```

- **Guest:** Install Node.js into a known directory using the official installer or an approved internal package source. Install Python and enable the installer's long-path option when it is offered. The evidence did not contain installer files or a fixed version, so these two installation steps remain manual.
- **Guest:** After both tools are installed, configure their user environment variables:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\setup-tool-paths.ps1 -NodeHome "C:\workspaces\tools\nodejs" -PythonHome "C:\workspaces\tools\Python"
```

- **Guest:** Open a new terminal and verify:

```powershell
$env:NODE_HOME
$env:PYTHON_HOME
node --version
python --version
```

## 7. Optional: install and authenticate Copilot CLI

- **Guest:** Start the CLI once so its installer can run interactively:

```powershell
copilot
```

- **Guest:** If it asks to install GitHub Copilot CLI, answer `y`.
- **Guest:** Enter `/login`, choose `GitHub.com`, then choose **Sign in with a device code**.
- **Guest:** Complete the browser authorization using your own account and the one-time code shown by the CLI. Never copy that code into this skill or into a repository.
- **Guest:** Compare the CLI device flow with the redacted visual checkpoints: the terminal displays a one-time code and device URL, GitHub requests additional permissions, and the CLI finally reports a successful sign-in. Do not reuse a code from an image.

	- [setup-vscode/11.png](../../screenshots/setup-vscode/11.png) shows the Copilot CLI device code and browser URL.
	- [setup-vscode/12.png](../../screenshots/setup-vscode/12.png) shows GitHub's additional-permissions review.
	- [setup-vscode/13.png](../../screenshots/setup-vscode/13.png) shows the successful CLI sign-in confirmation.

This is intentionally manual because it authenticates a personal account and may require organization approval.

## 8. Install and sign in to VS Code and GitHub Copilot

- **Guest:** Download and install VS Code manually if it is not already installed. Install or update the **GitHub Copilot Chat** extension from the Extensions view.
- **Guest:** Launch VS Code with the custom profile paths from the original notes:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\setup-vscode.ps1 -CodePath "C:\workspaces\tools\VSCode-win32-x64-1.138.0\Code.exe" -UserDataDir "C:\workspaces\tools\vscode-settings\data" -ExtensionsDir "C:\workspaces\tools\vscode-settings\extensions"
```

- **Guest:** In the Copilot sign-in dialog choose **Continue with GitHub**. If the URL handler path does not complete, choose the device-code alternative.
- **Guest:** Open `https://github.com/login/device` in a browser, select the intended account, enter the one-time code shown by VS Code, review the requested permissions, and choose **Authorize Visual-Studio-Code**.
- **Guest:** Return to VS Code and confirm that the Copilot Chat view loads. The complete observed sign-in sequence is indexed in [VS Code sign-in evidence](#vs-code-sign-in-evidence).

VS Code authentication and permission approval are manual by design. A script must not handle or persist the browser session, device code, or token.

## 9. Create and encrypt the shared VHDX on the host

- **Host:** Create the expandable 5 GB NTFS VHDX and mount it as `X:`:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\setup-share-folder.ps1 -VHDPath "C:\workspaces\Virtual\iso\projects_share.vhdx" -DriveLetter "X" -SizeMB 5000 -VolumeLabel "AI-Projects"
```

The script is the deterministic form of the original `diskpart` here-string: create the VHD, attach it, initialize GPT, create one partition, format NTFS, label it, and assign a drive letter. It uses a temporary script under `%TEMP%` and removes it in a `finally` block.

- **Host:** Encrypt the mounted volume. The password is requested as a `SecureString` and never written to disk:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\enable-share-bitlocker.ps1 -DriveLetter "X" -EnableAutoUnlock
```

- **Host:** Store the BitLocker recovery key in a separate secure location if Windows offers to create one. `-EnableAutoUnlock` means the host can unlock this data volume automatically after it has been provisioned; it does not expose the password to the guest.
- **Host:** The manual BitLocker flow recorded in [setup-workspace-share/2.png](../../screenshots/setup-workspace-share/2.png) and [setup-workspace-share/3.png](../../screenshots/setup-workspace-share/3.png) is the fallback when policy prevents the cmdlet path: select password unlock, enter the password twice, and enable automatic unlock for this host only.

## 10. Expose the host drive to the guest through VMConnect

- **Host:** Enable Enhanced Session Mode in Hyper-V Settings if it is disabled. This is required for VMConnect local-resource redirection.
- **Host:** In Hyper-V Settings, open **Enhanced Session Mode** under **User**, select **Use enhanced session mode**, and apply the setting. The recorded setting is [setup-workspace-share/0_3.png](../../screenshots/setup-workspace-share/0_3.png).
- **Host:** Start or reconnect to the VM with VMConnect. In the connection options, choose the display size and select **Save my settings for this virtual machine** so the resource choices persist. The recorded display and save settings are [setup-workspace-share/0_1.png](../../screenshots/setup-workspace-share/0_1.png) and [setup-workspace-share/0_2.png](../../screenshots/setup-workspace-share/0_2.png).
- **Host:** Open **Local Resources**, review clipboard and other local devices, select **Advanced**, expand **Drives**, and select `AI-Projects (X:)`. The recorded local-resource page is [setup-workspace-share/0_4.png](../../screenshots/setup-workspace-share/0_4.png); the drive selection is [setup-workspace-share/1.png](../../screenshots/setup-workspace-share/1.png).
- **Guest:** Confirm that the redirected resource is reachable as `\\tsclient\X`:

```powershell
Test-Path "\\tsclient\X"
Get-ChildItem "\\tsclient\X"
```

The guest sees a redirected UNC resource, not a second physical disk. The host VHDX must be unlocked before the resource can be read, and the resource is available only while the VMConnect session redirects it.

## 11. Clone the repository onto the shared drive

- **Guest:** Configure Git and clone to the redirected drive:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\setup-git-for-vhd.ps1 -RepositoryUrl "https://github.com/codenjoyme/vibecoding-training.git" -DestinationPath "\\tsclient\X\vibecoding-training"
```

The command `git config --global windows.appendAtomically false` is applied before cloning because the workspace is on a redirected UNC resource. The original clone operation is visible in [setup-workspace-share/4.png](../../screenshots/setup-workspace-share/4.png).

- **Guest:** When VS Code warns that host `tsclient` is not in the allowed hosts, choose **Allow** and permanently allow the host if this is the intended shared drive. The prompt is recorded in [setup-workspace-share/5.png](../../screenshots/setup-workspace-share/5.png).
- **Guest:** When VS Code asks whether you trust the authors of the files, choose **Trust Folder & Continue** only after confirming that the repository and host share are trusted. The prompt is recorded in [setup-workspace-share/6.png](../../screenshots/setup-workspace-share/6.png).
- **Guest:** Open the cloned folder and verify that Copilot Chat can read the project. The resulting workspace is [setup-workspace-share/7.png](../../screenshots/setup-workspace-share/7.png).

## 12. Verify the completed setup

- **Host:** Check the VM, security, and switch:

```powershell
Get-VM -Name "WinDev-VSCode" | Select-Object Name, State, Generation
Get-VMSecurity -VMName "WinDev-VSCode" | Select-Object TpmEnabled, KeyProtector
Get-VMNetworkAdapter -VMName "WinDev-VSCode" | Select-Object VMName, SwitchName, Status
Get-BitLockerVolume -MountPoint "X:" | Select-Object MountPoint, VolumeStatus, ProtectionStatus
```

- **Guest:** Check the redirected share, repository, and tools:

```powershell
Test-Path "\\tsclient\X\vibecoding-training"
git -C "\\tsclient\X\vibecoding-training" status --short --branch
node --version
python --version
```

- **Guest:** Start VS Code through [setup-vscode.ps1](./scripts/setup-vscode.ps1) whenever the custom profile directories are required. The custom profile is intentionally still on the guest in this captured setup; moving it to the shared VHDX is a later migration and should be done only with VS Code closed.

## 13. Create a clean checkpoint

- **Host:** After the guest is installed, authenticated, and verified, create a restore point:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\vm-snapshot.ps1 -VMName "WinDev-VSCode" -UserComment "Fresh_Install"
```

The helper powers off the VM before `Checkpoint-VM`, matching the original workflow so the checkpoint is created from a stable disk state, then starts the VM again if it was running.

## Troubleshooting

- **Windows says the PC must support TPM 2.0:** power off the VM, run [vm-enable-tpm.ps1](./scripts/vm-enable-tpm.ps1), and confirm that the VM is Generation 2 with Secure Boot enabled. The key protector must exist before the TPM can be enabled.
- **The guest has no network during OOBE:** confirm the host adapter name with `Get-NetAdapter`, create the external switch, attach the VM, and use `OOBE\BYPASSNRO` if OOBE still blocks installation.
- **PowerShell refuses a helper:** use an elevated terminal for host scripts, run the process-scoped host policy command, and use `RemoteSigned -Scope CurrentUser` only inside the guest.
- **The shared drive is missing:** unlock `X:` on the host, reconnect VMConnect with Enhanced Session Mode, and reselect the drive under local resources.
- **VS Code rejects `\\tsclient\X`:** allow the `tsclient` host and trust the folder only after checking the redirected path and repository origin.
- **Git behaves badly on the share:** run `git config --global windows.appendAtomically false` in the guest before clone or commit operations, and avoid concurrent writes from host and guest.
- **The custom VS Code profile is not found:** create the data and extension directories or pass the actual paths to [setup-vscode.ps1](./scripts/setup-vscode.ps1). Do not move a live profile while VS Code is running.

## VS Code sign-in evidence

The following screenshots were reviewed and are retained as visual checkpoints; they intentionally contain no copied authentication codes in this document.

- [setup-vscode/1.png](../../screenshots/setup-vscode/1.png) shows the GitHub Copilot sign-in dialog with the GitHub provider selected.
- [setup-vscode/2.png](../../screenshots/setup-vscode/2.png) shows the notification offering a different URL-handler authorization path.
- [setup-vscode/3.png](../../screenshots/setup-vscode/3.png) shows the device-code alternative notification.
- [setup-vscode/4.png](../../screenshots/setup-vscode/4.png) shows VS Code displaying a one-time code and the **Copy & Continue to Browser** action.
- [setup-vscode/5.png](../../screenshots/setup-vscode/5.png) shows the browser URL and one-time code notification.
- [setup-vscode/6.png](../../screenshots/setup-vscode/6.png) shows GitHub device activation with an account choice.
- [setup-vscode/7.png](../../screenshots/setup-vscode/7.png) shows the GitHub device-code input page before entering the code.
- [setup-vscode/8.png](../../screenshots/setup-vscode/8.png) shows the code entered on the GitHub device page.
- [setup-vscode/9.png](../../screenshots/setup-vscode/9.png) shows the permissions and organization access review before authorization.
- [setup-vscode/10.png](../../screenshots/setup-vscode/10.png) shows the successful device connection confirmation.
- [setup-vscode/11.png](../../screenshots/setup-vscode/11.png) shows the Copilot CLI one-time code and device URL.
- [setup-vscode/12.png](../../screenshots/setup-vscode/12.png) shows the additional permissions requested by Copilot CLI.
- [setup-vscode/13.png](../../screenshots/setup-vscode/13.png) shows the successful Copilot CLI sign-in.

## Workspace-share evidence

- [setup-workspace-share/0_1.png](../../screenshots/setup-workspace-share/0_1.png) shows VMConnect display settings before connecting.
- [setup-workspace-share/0_2.png](../../screenshots/setup-workspace-share/0_2.png) shows saved VMConnect connection settings.
- [setup-workspace-share/0_3.png](../../screenshots/setup-workspace-share/0_3.png) shows Hyper-V Enhanced Session Mode enabled.
- [setup-workspace-share/0_4.png](../../screenshots/setup-workspace-share/0_4.png) shows VMConnect local resources and the advanced-resource entry point.
- [setup-workspace-share/1.png](../../screenshots/setup-workspace-share/1.png) shows VMConnect local resources with the host `AI-Projects (X:)` drive selected.
- [setup-workspace-share/2.png](../../screenshots/setup-workspace-share/2.png) shows the BitLocker unlock-method page before choosing a password.
- [setup-workspace-share/3.png](../../screenshots/setup-workspace-share/3.png) shows the password entered and automatic host unlock selected.
- [setup-workspace-share/4.png](../../screenshots/setup-workspace-share/4.png) shows `git clone` running from the redirected `\\tsclient\X` path.
- [setup-workspace-share/5.png](../../screenshots/setup-workspace-share/5.png) shows VS Code asking whether to allow the `tsclient` host.
- [setup-workspace-share/6.png](../../screenshots/setup-workspace-share/6.png) shows VS Code asking whether to trust the authors of the shared folder.
- [setup-workspace-share/7.png](../../screenshots/setup-workspace-share/7.png) shows the final repository open in VS Code with Copilot Chat available.

## Regenerate the artifact inventory

Run this from the repository root whenever files are added to `setup/`:

```powershell
.\modules\700-copilot-inside-vm\tools\skill\scripts\get-setup-inventory.ps1
```

The generated [SETUP-INVENTORY.md](./SETUP-INVENTORY.md) is a local report and can be refreshed without changing the setup workflow.
