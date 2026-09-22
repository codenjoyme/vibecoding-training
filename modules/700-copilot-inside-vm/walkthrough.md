# Windows 11 Pro Hyper-V VM with GitHub Copilot - Hands-on Walkthrough

In this module, you will reproduce a Windows 11 Pro development VM on a Windows host, authenticate GitHub Copilot, and share a BitLocker-protected host workspace through VMConnect. The workflow is Windows-only: use `c:/workspaces/` for Windows examples, or `~/workspaces/` when translating the workspace idea to macOS/Linux with another hypervisor.

Before using the redirected share as a live workspace, read [UNC workspace notes](./tools/UNC-WORKSPACE-NOTES.md). The shared VHDX is useful for copying and backup, while a local guest path is the recommended active workspace.

## Prerequisites

See [module overview](about.md) for full prerequisites list.

## What We'll Install/Build

- **Hyper-V host configuration** - Enables the Windows hypervisor and creates a Generation 2 VM with Secure Boot, dynamic memory, and a virtual TPM.
- **Windows 11 Pro guest** - Provides an isolated operating system where VS Code, Git, Python, Node.js, and Copilot run.
- **External virtual switch** - Gives the guest network access during and after Windows setup.
- **VS Code and GitHub Copilot** - Creates the AI-assisted development environment, including the optional Copilot CLI device flow.
- **Encrypted shared VHDX** - Stores the repository on a host-managed BitLocker volume and redirects it into the guest as `\\tsclient\X`.
- **VMConnect checkpoint** - Captures a recoverable state after verification.

The recorded setup uses approximately 60 GB for the guest disk and 5 GB for the shared expandable VHDX. A prepared host takes 45-60 minutes; Windows downloads, updates, and authentication can take longer.

## Part 1: Prepare the Hyper-V Host

### What We'll Do

Enable Hyper-V, choose stable host paths under `C:\workspaces\`, and prepare an elevated PowerShell session. Host commands change virtualization and storage configuration, so they must not be run inside the guest.

1. Confirm that the Windows 11 Pro ISO exists, for example `C:\workspaces\Virtual\iso\Win11_25H2_English_x64_v2.iso`.

1. Open PowerShell as Administrator and allow scripts only in the current process:

   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
   ```

1. Run the payload script from the repository root:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\hyperv-setup.ps1
   ```

1. Restart Windows if the optional-feature command requests it, then reopen an elevated PowerShell session.

### What Happened

Hyper-V is enabled without changing the machine-wide execution policy. The process-scoped policy disappears when the terminal closes, while the Hyper-V feature remains available after reboot.

## Part 2: Create the Generation 2 VM and Virtual TPM

### What We'll Do

Create the guest disk, configure CPU and dynamic memory, attach the ISO, enable Microsoft Secure Boot, and add a local key protector before enabling the virtual TPM. Windows 11 requires the Generation 2 and security settings used here.

1. Create the VM with the recorded defaults:

   ```powershell
   $iso = "C:\workspaces\Virtual\iso\Win11_25H2_English_x64_v2.iso"
   .\modules\700-copilot-inside-vm\tools\scripts\vm-setup.ps1 -ISOPath $iso -VMRoot "C:\workspaces\Virtual\windows-vscode-copilot"
   ```

1. If an external switch already exists, pass it to the same command:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\vm-setup.ps1 -ISOPath $iso -VMRoot "C:\workspaces\Virtual\windows-vscode-copilot" -SwitchName "Real-Internet"
   ```

1. Open Hyper-V Manager and verify that `WinDev-VSCode` is Generation 2, powered off, and configured with Secure Boot. The recorded VM view is shown below.

   ![Generation 2 VM overview](./tools/img/01-vm-generation-2-settings.png)

1. With the VM powered off, enable the virtual TPM:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\vm-enable-tpm.ps1 -VMName "WinDev-VSCode"
   ```

1. If the command reports a security configuration problem, open VM Settings, select **Security**, enable **Trusted Platform Module**, and keep Secure Boot enabled with the **Microsoft Windows** template.

   ![Hyper-V security and TPM settings](./tools/img/02-vm-security-tpm-settings.png)

### What Happened

The VM has a local key protector and a virtual TPM. The key-protector-first order fixes the failed original attempt that called `Enable-VMTPM` before creating the protector.

## Part 3: Configure Networking and Install Windows 11 Pro

### What We'll Do

Attach the VM to an external switch, start the installer, and complete Windows OOBE. The external switch is created on the host; the Windows installation and OOBE choices happen in the guest.

1. On the host, inspect physical adapter names:

   ```powershell
   Get-NetAdapter | Select-Object Name, Status, InterfaceDescription
   ```

1. Create or reuse the external switch and attach the VM. Replace `WiFi` with the adapter name from the previous command:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\setup-wifi.ps1 -VMName "WinDev-VSCode" -SwitchName "Real-Internet" -NetAdapterName "WiFi"
   ```

1. Start the VM and open VMConnect:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\vm-run.ps1 -VMName "WinDev-VSCode"
   ```

1. In the Windows installer, select Windows 11 Pro and complete the disk and account screens.

1. If OOBE blocks on the network screen, open the installer's command prompt, run the bypass command below, and let Windows restart:

   ```text
   OOBE\BYPASSNRO
   ```

1. After the restart, choose **I don't have internet** and continue with the limited setup path. The recorded network screen is shown below.

   ![Windows OOBE network screen](./tools/img/03-windows-oobe-network.png)

### What Happened

The guest has Windows 11 Pro installed and can reach the host network through the external switch. The OOBE bypass is a manual recovery branch because installer UI state and account selection cannot be safely automated from the host.

## Part 4: Configure the Guest Toolchain

### What We'll Do

Set the guest execution policy for the current user, install Node.js and Python, and record their paths. The tool installers are intentionally manual because the captured evidence does not pin versions or installer locations.

1. In the guest, open PowerShell and run:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\setup-windows.ps1
   ```

1. Install Node.js and Python from approved sources. Enable the Python installer's long-path option when it is offered.

1. Configure the user environment variables using the actual installation directories:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\setup-tool-paths.ps1 -NodeHome "C:\workspaces\tools\nodejs" -PythonHome "C:\workspaces\tools\Python"
   ```

1. Open a new guest terminal and verify:

   ```powershell
   $env:NODE_HOME
   $env:PYTHON_HOME
   node --version
   python --version
   ```

### What Happened

PowerShell scripts can run for the guest user, and the installed tool locations are available to new terminals through `NODE_HOME`, `PYTHON_HOME`, and the user `Path` variable.

## Part 5: Install VS Code and Authenticate Copilot

### What We'll Do

Install VS Code and the GitHub Copilot extension, launch VS Code with the captured custom profile directories, and complete the browser device flow. Authentication stays manual so no account token or one-time code enters the repository.

1. In the guest, install VS Code and the **GitHub Copilot Chat** extension through their official installers and the Extensions view.

1. Launch VS Code with the custom guest profile directories:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\setup-vscode.ps1 -CodePath "C:\workspaces\tools\VSCode-win32-x64-1.138.0\Code.exe" -UserDataDir "C:\workspaces\tools\vscode-settings\data" -ExtensionsDir "C:\workspaces\tools\vscode-settings\extensions"
   ```

1. In the Copilot sign-in dialog, choose **Continue with GitHub**. If the URL-handler flow does not complete, use the device-code option and open `https://github.com/login/device` in a browser.

1. Select the intended GitHub account, enter the one-time code shown by VS Code, review permissions, and authorize **Visual-Studio-Code**. Never write the one-time code or token into a file.

1. Use the following visual checkpoints to compare the flow without copying any redacted value:

   ![Copilot sign-in dialog](./tools/img/04-vscode-github-sign-in.png)
   ![Alternative URL-handler prompt](./tools/img/05-vscode-url-handler-prompt.png)
   ![Device-code alternative prompt](./tools/img/06-vscode-device-code-option.png)
   ![VS Code one-time code prompt](./tools/img/07-vscode-device-code-dialog.png)
   ![Browser authorization handoff](./tools/img/08-vscode-browser-handoff.png)
   ![GitHub account selection](./tools/img/09-vscode-github-account-selection.png)
   ![GitHub device-code page](./tools/img/10-vscode-device-code-page.png)
   ![GitHub device code entered](./tools/img/11-vscode-device-code-entered.png)
   ![GitHub permission review](./tools/img/12-vscode-permission-review.png)
   ![Successful VS Code device connection](./tools/img/13-vscode-sign-in-success.png)

### What Happened

VS Code has a custom user-data location and GitHub Copilot is authenticated through a browser-mediated device flow. The browser handles the secret-bearing part of the process, while the repository records only the sequence and visual checkpoints.

## Part 6: Optional GitHub Copilot CLI Authentication

### What We'll Do

Authenticate the optional Copilot CLI separately from the VS Code extension. The new screenshots show that the CLI displays a one-time code, GitHub requests additional permissions, and the terminal reports a successful sign-in.

1. In the guest, start the CLI:

   ```powershell
   copilot
   ```

1. If the CLI offers to install itself, approve the interactive installation, then enter `/login`.

1. Choose `GitHub.com`, choose **Sign in with a device code**, and follow the device URL displayed by the CLI. The code is intentionally redacted in the evidence and must never be copied into project files.

   ![Copilot CLI device code and browser URL](./tools/img/14-copilot-cli-device-code.png)

1. On the GitHub page, review the requesting application and the additional permissions. Authorize only when the account, device, and organization access are expected.

   ![Copilot CLI additional permissions](./tools/img/15-copilot-cli-permissions-review.png)

1. Return to the CLI and verify the signed-in confirmation before using it for work.

   ![Copilot CLI signed in successfully](./tools/img/16-copilot-cli-sign-in-success.png)

### What Happened

The Copilot CLI has its own authenticated session. A successful VS Code sign-in does not automatically prove that the CLI is authenticated, so the terminal confirmation is a separate verification point.

## Part 7: Create and Encrypt the Shared Workspace VHDX

### What We'll Do

Create a 5 GB expandable NTFS VHDX on the host, encrypt it with BitLocker, and keep the password out of scripts. This separates the shared project data from the guest operating-system disk.

1. On the host, create and mount the VHDX as `X:`:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\setup-share-folder.ps1 -VHDPath "C:\workspaces\Virtual\iso\projects_share.vhdx" -DriveLetter "X" -SizeMB 5000 -VolumeLabel "AI-Projects"
   ```

1. Enable BitLocker and enter the password interactively:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\enable-share-bitlocker.ps1 -DriveLetter "X" -EnableAutoUnlock
   ```

1. Store the recovery key in a separate secure location. Do not put the password or recovery key in Git.

1. If policy prevents the PowerShell cmdlet path, use the recorded BitLocker UI flow:

   ![BitLocker unlock method](./tools/img/22-bitlocker-unlock-method.png)
   ![BitLocker password and automatic unlock](./tools/img/23-bitlocker-password-auto-unlock.png)

### What Happened

The host owns an encrypted data volume labelled `AI-Projects`. Automatic unlock affects the host only; it does not expose the password to the guest.

## Part 8: Configure VMConnect Enhanced Session and Redirect the Drive

### What We'll Do

Enable Enhanced Session Mode, save VMConnect connection settings, select local resources, and redirect the encrypted host drive into the guest. The screenshots show the complete UI path that makes `\\tsclient\X` available.

1. On the host, open Hyper-V Settings and select **Enhanced Session Mode** under **User**. Enable **Use enhanced session mode** and apply the setting.

   ![Enable Hyper-V Enhanced Session Mode](./tools/img/19-hyperv-enhanced-session-mode.png)

1. Start VMConnect and open its connection options before connecting. On the display page, choose the guest display size.

   ![VMConnect display settings](./tools/img/17-vmconnect-display-settings.png)

1. Enable **Save my settings for this virtual machine** so the resource selections are retained for the next connection.

   ![Save VMConnect settings](./tools/img/18-vmconnect-save-settings.png)

1. Open **Local Resources** and review the redirected sound, printer, clipboard, and advanced resource controls. Select **Advanced** when you need to choose drives.

   ![VMConnect local resources](./tools/img/20-vmconnect-local-resources.png)

1. In the advanced local-resource list, select the host `AI-Projects (X:)` drive and connect to the VM.

   ![Select the host workspace drive](./tools/img/21-vmconnect-drive-selection.png)

1. In the guest, verify the redirected UNC path:

   ```powershell
   Test-Path "\\tsclient\X"
   Get-ChildItem "\\tsclient\X"
   ```

### What Happened

VMConnect redirects a host resource into the guest session; it does not attach the VHDX as a second physical disk. The host volume must be unlocked, Enhanced Session Mode must be available, and the drive must be selected for the current VMConnect connection.

## Part 9: Clone the Repository on the Redirected Workspace

### What We'll Do

Configure Git for the redirected UNC path, clone the course repository, and approve the trust prompts only after checking the repository origin and the redirected host.

1. In the guest, configure Git and clone the repository:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\setup-git-for-vhd.ps1 -RepositoryUrl "https://github.com/codenjoyme/vibecoding-training.git" -DestinationPath "\\tsclient\X\vibecoding-training"
   ```

1. When VS Code asks whether the `tsclient` host is allowed, choose **Allow** only for the intended redirected drive.

   ![Allow the redirected tsclient host](./tools/img/25-vscode-tsclient-allow.png)

1. When VS Code asks whether to trust the authors, choose **Trust Folder & Continue** only after confirming the repository and source.

   ![Trust the shared repository](./tools/img/26-vscode-folder-trust.png)

1. Open the repository and verify that the Copilot Chat view can read it.

   ![Repository open with Copilot Chat](./tools/img/27-shared-workspace-open.png)

### What Happened

The repository lives on the host-managed encrypted VHDX but is visible to the guest as a redirected UNC folder. Git's `windows.appendAtomically=false` setting is applied before the clone because redirected shares do not behave like a local NTFS path for every atomic-write operation.

## Part 10: Verify and Create a Checkpoint

### What We'll Do

Verify the VM, TPM, network, BitLocker volume, redirected repository, and developer tools before creating a clean restore point.

1. On the host, inspect the virtualization and encryption state:

   ```powershell
   Get-VM -Name "WinDev-VSCode" | Select-Object Name, State, Generation
   Get-VMSecurity -VMName "WinDev-VSCode" | Select-Object TpmEnabled, KeyProtector
   Get-VMNetworkAdapter -VMName "WinDev-VSCode" | Select-Object VMName, SwitchName, Status
   Get-BitLockerVolume -MountPoint "X:" | Select-Object MountPoint, VolumeStatus, ProtectionStatus
   ```

1. In the guest, inspect the share, repository, and tools:

   ```powershell
   Test-Path "\\tsclient\X\vibecoding-training"
   git -C "\\tsclient\X\vibecoding-training" status --short --branch
   node --version
   python --version
   ```

1. Create a named checkpoint from a stable VM state:

   ```powershell
   .\modules\700-copilot-inside-vm\tools\scripts\vm-snapshot.ps1 -VMName "WinDev-VSCode" -UserComment "Fresh_Install"
   ```

1. Keep the custom VS Code profile on the guest until VS Code is fully closed and a separate migration plan exists. Moving it to the shared VHDX is outside this module's verified path.

### What Happened

The setup has a verified recovery point, an encrypted shared workspace, and independent checks for the host and guest boundaries.

## Success Criteria

✅ Hyper-V is enabled on the host and `WinDev-VSCode` is a Generation 2 VM.

✅ Secure Boot and the virtual TPM are enabled, with a local key protector configured.

✅ Windows 11 Pro is installed and the guest can reach the external switch.

✅ Node.js, Python, VS Code, and GitHub Copilot are installed and verified in the guest.

✅ VS Code device authentication succeeds without storing a code or token in the repository.

✅ The optional Copilot CLI shows a successful authenticated session after its own device flow.

✅ The host VHDX is encrypted with BitLocker and visible in the guest as `\\tsclient\X` through Enhanced Session Mode.

✅ The repository is cloned on the redirected workspace and trusted deliberately in VS Code.

✅ A named Hyper-V checkpoint exists after verification.

## Understanding Check

1. **Why must the VM be Generation 2 with Secure Boot before enabling the virtual TPM?**

   Expected answer: Windows 11's supported security model requires Generation 2 firmware and Secure Boot, and the virtual TPM is configured through the Generation 2 security settings.

1. **Why is a local key protector created before `Enable-VMTPM`?**

   Expected answer: The key protector supplies the VM security material needed by the virtual TPM; enabling the TPM first can fail with a missing-protector error.

1. **What is the difference between the host VHDX and `\\tsclient\X` in the guest?**

   Expected answer: The VHDX is a host-owned encrypted data volume, while `\\tsclient\X` is a VMConnect session redirection of that host resource into the guest, not a physical disk attached to the guest.

1. **Why are device codes, BitLocker passwords, and recovery keys excluded from scripts?**

   Expected answer: They are authentication or encryption secrets; recording them in scripts or Git would make them recoverable by anyone with repository access.

1. **Why is `windows.appendAtomically=false` applied before cloning to the redirected share?**

   Expected answer: The redirected UNC path does not guarantee the same atomic rename behavior as a local NTFS path, so Git is configured to avoid incompatible atomic append operations.

1. **Why is VS Code's custom user-data directory still kept in the guest?**

   Expected answer: The captured setup verifies that location, while moving a live editor profile to the redirected VHDX introduces a separate migration and locking problem that has not been verified.

1. **Why do VS Code and Copilot CLI each need their own authentication verification?**

   Expected answer: They are separate clients with separate device flows and sessions; success in one client does not prove that the other client has a valid session.

## Troubleshooting

### Hyper-V or TPM errors

Confirm that the VM is powered off, Generation 2, and using the Microsoft Windows Secure Boot template. Run `vm-enable-tpm.ps1` so the local key protector is created before the TPM is enabled.

### Windows OOBE has no network

Confirm the physical adapter name with `Get-NetAdapter`, create the external switch, and attach the VM. If OOBE still blocks, use the installer command prompt and run `OOBE\BYPASSNRO`, then choose **I don't have internet** after the restart.

### PowerShell refuses a script

Use an elevated host terminal for Hyper-V, network, VHDX, and BitLocker operations. Use `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force` only in the guest when the current-user policy is the problem.

### The shared drive is missing in the guest

Unlock `X:` on the host, confirm Enhanced Session Mode is enabled in Hyper-V Settings, reconnect with VMConnect, and select the drive under **Local Resources** and **Advanced**.

### VS Code rejects `\\tsclient\X`

Allow the intended `tsclient` host, trust the folder only after checking the repository origin, and avoid opening the same working tree for simultaneous writes from host and guest.

### Git operations fail on the redirected path

Run `git config --global windows.appendAtomically false` in the guest before clone or commit operations. Check that the host VHDX is mounted and that the guest path is really `\\tsclient\X`.

### Copilot authentication does not complete

Use the device URL shown by the current client, enter the one-time code only in GitHub's device page, review the requesting application and permissions, and wait for the terminal or VS Code confirmation. Do not reuse a code from an older screenshot.

## When to Use

Use this setup when you need a disposable Windows AI-development environment, a clean rollback point, and a shared project workspace that is encrypted and controlled by the host.

## Next Steps

Continue with [Module 900 — Course Feedback & Completion](../900-course-feedback-and-completion/about.md) after applying the setup in a real project, or return to [Module 110 — Development Environment Setup](../110-development-environment-setup/about.md) if you still need the general Node.js and Docker toolchain.
