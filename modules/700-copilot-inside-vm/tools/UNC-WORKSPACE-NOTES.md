# UNC Workspace Notes

## Recommendation

A BitLocker-protected VHDX redirected from a Hyper-V host through VMConnect is useful as a controlled transfer area between the host and guest. It is not a good default location for an active VS Code and agent workspace. File operations travel through VMConnect and `\\tsclient`, editor saves can be delayed or locked, and the same path can be observed through different Windows filesystem layers.

Keep the active repository on a local NTFS path inside the guest, such as `C:\workspaces\vibecoding-training`. Mount the shared VHDX when you need to copy a repository, export an artifact, or move a backup between host and guest. This local-workspace arrangement was materially faster and more predictable than developing directly on the redirected share.

## What We Observed

- An editor patch could report success while a PowerShell read through the UNC path still returned the previous file contents.
- The editor view and the physical file could temporarily disagree about whether a new `UPD` block existed.
- `git status` and `git diff` were the final authority for what the repository actually contained, not the editor's buffered view.
- `Resolve-Path` could return a provider-qualified value such as `Microsoft.PowerShell.Core\\FileSystem::\\tsclient\\X\\...`, while `Get-ChildItem` returned a normal UNC path; calculating relative paths from those two strings caused substring errors.
- A file operation on the share could be slow enough that a follow-up command observed the old state immediately after a save.
- Git could reject the UNC repository as a dubious or unsafe directory until the command was run with an explicit `safe.directory` value.
- Long one-line PowerShell diagnostics were easy to confuse with stale output from a reused terminal, so short assertions were more trustworthy.

## Recovery Procedure

Use this procedure when an agent, editor, and terminal disagree about a redirected workspace.

1. Stop editing the same file from multiple processes. Close the active editor tab or wait for its save to finish.
2. Check the repository state from the terminal:

   ```powershell
   git -c safe.directory=//tsclient/X/vibecoding-training status --short --branch
   git -c safe.directory=//tsclient/X/vibecoding-training diff -- work/file.md
   ```

3. Read the physical bytes through the exact path used by Git:

   ```powershell
   $path = "\\tsclient\X\vibecoding-training\work\file.md"
   $bytes = [IO.File]::ReadAllBytes($path)
   $text = [Text.Encoding]::UTF8.GetString($bytes)
   $text.Contains("expected marker")
   ```

4. Compare the normal UNC path with the extended UNC path when the provider layer is suspect:

   ```powershell
   [IO.File]::ReadAllBytes("\\?\UNC\tsclient\X\vibecoding-training\work\file.md")
   ```

5. Normalize paths with `Resolve-Path.ProviderPath` before doing string-length or substring calculations. Do not calculate a relative path from a provider-qualified path.
6. If the editor reports a successful edit but the physical bytes are unchanged, retry through the extended UNC path or copy the repository to the guest's local `C:` drive and continue there.
7. After a confirmed physical edit, stage only the intended files and inspect the cached diff:

   ```powershell
   git -c safe.directory=//tsclient/X/vibecoding-training add -f work/file.md
   git -c safe.directory=//tsclient/X/vibecoding-training diff --cached --check
   git -c safe.directory=//tsclient/X/vibecoding-training diff --cached --name-status
   ```

## Design Boundary

The redirected VHDX remains useful for transport and backup. Treating it as the live workspace adds latency and another filesystem boundary to every save, search, Git operation, and agent tool call. A local guest workspace plus explicit copy or synchronization points gives the agent one coherent filesystem view and makes failures easier to diagnose.
