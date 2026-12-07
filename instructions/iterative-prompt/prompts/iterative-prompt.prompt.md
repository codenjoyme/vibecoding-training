---
agent: iterative-prompt
description: Dispatch one helm-log UPD or record exact chat input, implement its sections, write RESULT and atomic commits, then stop.
---

Dispatch through the selected identity's `lifecycle begin` using the supplied or already active helm-log. If none is known, ask for its location; never choose the newest file. Follow [the pattern](../SKILL.md) and [IDE runtime](../contract/runtime-ide.md) from the returned profile: finish only this UPD and end with the compact receipt. No `go`, polling or continuation prompt.

An installed .github shortcut resolves these references through the agent's actual skill discovery (explicit directory, or the existing .dark-factory/bricks, source-root, or instructions layout), not relative to .github/prompts. Do not invent a skill directory or choose among ambiguous installations; `{{BASE}}` means the root containing all Bricks.