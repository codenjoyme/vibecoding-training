# Workspace Kickoff with Iterative Prompt

**Duration:** 25-35 minutes

**Skill:** Start any AI-assisted investigation by creating a `development log` (`main.prompt.md`) that evolves with `## UPD[N]` blocks — a living document that stays in version control alongside your work

**👉 [Start hands-on walkthrough](walkthrough.md)**

## Topics

- Why a saved prompt file beats chat history as a starting point
- Setting up a research folder with gathered materials (source code, transcripts, notes, chat excerpts)
- Writing a kickoff prompt that converts raw thoughts into structured AI action items
- Two runtimes: explicit **IDE dispatch** and optional **CLI readiness watching**
- Dispatching a selected UPD from the IDE
- Running the same `development log` from a terminal without an IDE
- Leaving breadcrumbs for your future self and teammates
- Growing the prompt incrementally with `## UPD[N]` / `### RESULT` blocks
- Selecting the `iterative-prompt` agent or adapting its definition to another IDE
- Dispatching an exact UPD in a separate session and capturing chat tasks in the selected log
- Amending an active request without restarting it
- Pausing file-backed work, then importing the dialogue and resuming when capture is available
- Using `lifecycle begin` and `finish` for UPD tracking and line coordinates
- Configuring autocommit and trace behavior through `.env.example`
- Handling multi-result updates and changes across multiple Git repositories

## Learning Outcome

Create a `development log` (`main.prompt.md`) for an investigation and grow it with `## UPD[N]` blocks. Dispatch an exact UPD in a dedicated IDE session, turn a chat message into a new UPD, amend an active request, and pause and resume file-backed work. Detect a ready update from the terminal and explain how the shared lifecycle records results and optionally tracks or commits changes.

## Prerequisites

### Required Modules

- [040 — Agent Mode & AI Mechanics](../040-agent-mode-under-the-hood/about.md)
- [057 — Agent Memory Management](../057-agent-memory-management/about.md) *(optional, recommended)*

### Required Skills & Tools

- VS Code with GitHub Copilot (Agent Mode) OR Cursor IDE
- Python 3.10+ and PyYAML
- A folder with at least a few documents or files to analyze

## When to Use

- Starting research on an unfamiliar codebase you just cloned
- Analyzing a batch of meeting transcripts to extract decisions or action items
- Onboarding to a new project using existing documents and notes
- Any time you dump a pile of materials into a folder and want AI to make sense of them
- When you want to preserve the starting point of an investigation in version control
- When you have an ongoing task that evolves over multiple sessions and you want a single file to track all updates

## Resources

- [Bundled Iterative Prompt skill](../../instructions/iterative-prompt/SKILL.md)
- [IDE runtime](../../instructions/iterative-prompt/contract/runtime-ide.md) and [CLI subscription runtime](../../instructions/iterative-prompt/contract/runtime-cli.md)
- [Lifecycle commands](../../instructions/iterative-prompt/scripts/lifecycle/SKILL.md) and [settings example](../../instructions/iterative-prompt/.env.example)
