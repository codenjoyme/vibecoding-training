# Windows 11 Pro Hyper-V VM with GitHub Copilot

**Duration:** 45-60 minutes for a prepared host; a first installation may take 90 minutes or more

**Skill:** Build and verify a Windows 11 Pro Hyper-V development VM with GitHub Copilot and a BitLocker-protected shared workspace

**👉 [Start hands-on walkthrough](walkthrough.md)**

## Topics

- Enable Hyper-V and create a Generation 2 Windows 11 Pro virtual machine
- Configure Secure Boot, virtual TPM, dynamic memory, an external network switch, and VM checkpoints
- Install guest tooling, VS Code, GitHub Copilot, and the optional GitHub Copilot CLI device flow
- Create a BitLocker-protected host VHDX and expose it to the guest through VMConnect Enhanced Session Mode
- Clone a Git repository on the redirected UNC workspace and verify the complete setup

## Learning Outcome

You can independently reproduce the recorded Windows development VM setup, explain the Host/Guest boundary, authenticate GitHub Copilot without storing credentials in scripts, and verify a repository on the encrypted redirected workspace.

## Prerequisites

### Required Modules

- [010 — Installing VSCode + GitHub Copilot](../010-installing-vscode-github-copilot/about.md)
- [060 — Version Control with Git](../060-version-control-git/about.md)
- [110 — Development Environment Setup](../110-development-environment-setup/about.md) *(optional, recommended)*

### Required Skills & Tools

- Windows 11 Pro host with hardware virtualization and Hyper-V support
- Administrator access on the host and a Windows 11 Pro ISO
- At least 70 GB of available host storage for the guest disk and shared VHDX
- GitHub account with an active GitHub Copilot subscription or organization license
- BitLocker-capable Windows edition and permission to create an encrypted data volume
- Basic PowerShell, VMConnect, Git, and browser authentication knowledge
- A physical network adapter that can be attached to an external Hyper-V switch

## Resources

- [Install Hyper-V on Windows](https://learn.microsoft.com/windows-server/virtualization/hyper-v/get-started/install-hyper-v)
- [Windows 11 on Hyper-V](https://learn.microsoft.com/windows-server/virtualization/hyper-v/get-started/create-a-virtual-machine)
- [GitHub Copilot CLI installation](https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli)
- [GitHub device activation](https://github.com/login/device)
- [BitLocker management](https://learn.microsoft.com/windows-server/administration/windows-commands/manage-bde)

## When to Use

Use this module when you need a disposable, isolated Windows development environment while keeping a project workspace on a host-managed encrypted VHDX. It is especially useful when the host and guest must share the same repository without exposing the host operating system itself to guest tooling.

This module is Windows-only. macOS/Linux learners can use `~/workspaces/` or another hypervisor for an equivalent setup, but the Hyper-V, VMConnect, BitLocker, and PowerShell commands here do not apply outside Windows.
