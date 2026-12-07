# Workspace Kickoff with Iterative Prompt

**Duration:** 5-7 minutes  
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
- Using `iterative-prompt/SKILL.md` to formalize the pattern across projects
- Using `lifecycle begin` and `finish` for UPD tracking and line coordinates
- Configuring autocommit and trace behavior through `.env.example`
- Handling multi-result updates and changes across multiple Git repositories

## Learning Outcome

Ability to kick off any AI-assisted research or exploration by creating a `development log` (`main.prompt.md`) that describes materials and goals — and then grow it with `## UPD[N]` blocks as the investigation evolves. The learner can dispatch a UPD from the IDE, detect a ready update from the terminal, and explain the shared lifecycle and optional tracking and commits.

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
