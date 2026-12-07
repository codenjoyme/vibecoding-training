# Generated skill and IDE identity

[The assembly config](../assembly/config.yaml) selects the canonical fragments for the full and thin forms of the skill and IDE identity. `main` is intentionally empty. Edit those fragments and the [runtime contracts](runtime-ide.md), not the generated entrypoints. The [historical separate-tools workflow](legacy-dispatch.md) is not part of these profiles and does not replace current dispatch.

| Launcher | Result |
|---|---|
| [build-full.ps1](../assembly/build-full.ps1) | Write native Markdown entrypoints to `SKILL.md` and `agent/iterative-prompt.agent.md`, embedding their full contracts. |
| [build-thin.ps1](../assembly/build-thin.ps1) | Regenerate the same files using the same front matter and the short [skill](thin-skill.md) and [agent](thin-agent.md) templates. |

Run either script using `pwsh -File` from any working directory. The builds and cold runtime assembly require Python and PyYAML for the bundled [assemble subskill](../scripts/assemble/SKILL.md). The scripts update source entrypoints, not IDE copies. The repository keeps the thin form; either form can be installed and selected.

Both builds call the assembler directly in `raw` mode to preserve native front matter. The full build also rebases relative links to the destination directory. The thin agent starts lifecycle directly; the thin skill also advertises read-only `skill` assembly in framed Markdown for authoring and review. Resolve links in those blocks against their `resolved_path`. The same config defines two JSON runtime profiles (`ide` and `cli`) that lifecycle assembles internally from canonical fragments. Neither runtime profile reads a generated entrypoint.
