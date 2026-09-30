## ⚠️ CRITICAL: Load This File Fully

- **This instruction file MUST be read from first to last line — NEVER partially.** It contains module structure standards, naming conventions, quality checks, and integration steps. Skipping sections causes inconsistent modules.
- **The same applies to any `walkthrough.md` file** — always read the entire file before working with it.

## Motivation

- When user asks to create new training module, gather all necessary information before implementation.
- Ensure consistency across all modules in structure and format.
- Maintain proper numbering and linking system.
- Each module is self-contained with clear learning outcomes.

## Module Structure

- All modules located in `./modules/[number]-[name]/` directory.
- Each module contains two required files:
  + `about.md` - Module description, topics, outcomes, prerequisites
  + `walkthrough.md` - Step-by-step hands-on instructions to practice the skill
- Optional `tools/` directory for module-specific resources:
  + Scripts (Python, PowerShell, etc.) referenced in walkthrough
  + AI instruction files for automation tasks
  + Configuration files or templates
  + Any artifacts that learners create or use during practice

### Image-rich module assets

- When screenshots are actively used by `tools/SKILL.md` and `walkthrough.md`, keep the module assets in the reference layout: `tools/SKILL.md`, `tools/scripts/`, and a flat `tools/img/` directory.
- Give each image a meaningful, ordered name such as `01-vm-generation-2-settings.png`; do not keep opaque names such as `1.png` in nested screenshot folders.
- Reference images from `tools/SKILL.md` as `./img/name.png` and from `walkthrough.md` as `./tools/img/name.png`.
- Keep the images beside the module payload, remove duplicate `screenshots/` trees after migration, and update every Markdown reference in the same change.
- Module folder name format: `[number]-[descriptive-name-with-dashes]`.
- Numbering uses increments of 10: 010, 020, 030, 040, etc.
- This allows inserting modules between existing ones using 015, 025, 035, etc.
- Folder names in alphabetical order match desired learning sequence.

## Creating New Module

- Ask user these key questions:
  + What specific skill will this module teach?
  + Where should it be placed in learning sequence (after which module)?
  + What are the main topics to cover (3-5 bullet points)?
  + What are the prerequisites? Specifically:
    * Which module IDs must be completed first? (these become `### Required Modules` links)
    * What tools/accounts/knowledge are needed? (these become `### Required Skills & Tools`)
  + What practical outcome should learner achieve?
  + What are the concrete hands-on steps to practice this skill?
- Determine module number based on placement (use existing number + 5 if between modules).
- Create descriptive folder name that reflects skill being taught.
- Generate `about.md` with standardized Prerequisites format (see Prerequisites Section Format below).
- Generate `walkthrough.md` with prerequisites reference to about.md (not duplicated).

## about.md File Structure

- Title: `# [Module Name]`
- Duration: `**Duration:** 5-7 minutes`
- Skill: `**Skill:** [One-sentence actionable skill description]`
- Link to walkthrough: `**👉 [Start hands-on walkthrough](walkthrough.md)**` (placed after Skill section)
- Topics section with bullet list of main topics covered
- Learning Outcome section with clear result statement
- **Prerequisites section** — standardized, machine-parseable (see below)
- Optional: When to Use section for practical application guidance
- Optional: Resources section with links to tools/documentation

## Prerequisites Section Format (Standardized)

The `## Prerequisites` in `about.md` is the **single source of truth** for module dependencies. Format must be machine-parseable for dependency graph extraction.

**Required structure:**

- **`### Required Modules`** — each dependency as `- [{3-digit ID} — {Title}](../folder-name/about.md)`
  + Optional deps get ` *(optional, recommended)*` suffix.
  + Entry-point modules: `None — this is an entry-point module.` (optionally add track name).
- **`### Required Skills & Tools`** — bullet list of tools, accounts, knowledge (advisory, no links needed).

**Example:**

```markdown
## Prerequisites

### Required Modules

- [100 — Model Context Protocol (MCP)](../100-mcp-model-context-protocol/about.md)
- [060 — Version Control with Git](../060-version-control-git/about.md) *(optional, recommended)*

### Required Skills & Tools

- Active GitHub account with authentication token
- Current workspace connected to Git
```

**Parsing regex:** `^\- \[(\d{3}) — (.+?)\]\((.+?)\)` extracts ID, name, and path from each `### Required Modules` link.

## walkthrough.md File Structure

- Title: `# [Module Name] - Hands-on Walkthrough`
- Brief introduction paragraph explaining what you'll accomplish
- Prerequisites: **Do NOT duplicate prerequisites in walkthrough.md**. Instead, use a single reference line:
  ```markdown
  ## Prerequisites

  See [module overview](about.md) for full prerequisites list.
  ```
- **"What We'll Install/Build" section** - Explain components before installation
  + List each component with brief description
  + Explain why it's needed
  + Include size/time estimates where relevant
- Numbered steps using `1.` format for auto-numbering (Markdown will auto-renumber)
- Section headings use `## Part N: Title` format (e.g. `## Part 1: Setup`, `## Part 2: Configuration`) — **always `Part`, never `Step`**
- Each step should be clear, actionable, and verifiable
- **Before complex actions** - Section explaining what will happen and why
- **After complex actions** - Section explaining what just happened
- Include specific paths, commands, URLs where applicable
- Add screenshots references where helpful: `![description](./screenshots/step-X.png)`
- Include verification steps: "You should see...", "Verify that..."
- **Success Criteria section** - Checklist with ✅ of what should be accomplished
- **Understanding Check section** - Questions to verify comprehension
  + 5-7 questions covering key concepts
  + Include expected answers or key points to cover
  + Questions should test understanding, not just memory
- **Troubleshooting section** - Common problems and solutions
- Optional: When to Use section for practical guidance
- **Next Steps section** - Brief pointer to what comes next in the training
- Keep language simple and direct
- Use cross-platform paths when specifying directories:
  + Windows: `c:/workspace/hello-genai/`
  + macOS/Linux: `~/workspace/hello-genai/`
  + Always mention both versions: `c:/workspace/hello-genai/` (Windows) or `~/workspace/hello-genai/` (macOS/Linux)
  + Never assume single OS - training audience uses different platforms
- **Do not include keyboard shortcuts or hotkeys** - refer to menu items or generic descriptions instead
- Use `./workspace/hello-genai/` as the default test workspace path for consistency across modules
- Always mention alternative paths for different OS when giving directory examples
- When mentioning AI models, recommend **Claude Sonnet 4.5** as the best choice
- When setting up AI assistants, mention enabling **Agent Mode** where applicable

## Integration Steps

- After creating module folder and about.md file:
  + Update `./training-plan.md` Module Sequence list
  + Insert new module link in correct position (all items use `1.` for auto-numbering)
  + Format: `1. [Module Name](modules/[number]-[name]/about.md) - Brief description`
  + No need to renumber other items - Markdown auto-numbers from `1.` markers
- Verify alphabetical folder order matches training-plan.md sequence.
- Check that module number fits numbering scheme (has space for future insertions).

## Naming Conventions

- Module folder names should be clear and descriptive.
- Use dashes to separate words in folder names.
- Start with verb or key concept that describes the skill.
- Examples: `050-effective-prompting-without-arguing`, `105-mcp-github-integration-issues`
- Keep names concise but meaningful - they appear in file paths.

## Quality Checks

- Ensure Duration is realistic (5-7 minutes).
- Skill statement should be actionable and specific.
- Topics should be concrete, not abstract.
- Learning Outcome should be measurable/verifiable.
- **Prerequisites must follow standardized format** — `### Required Modules` with markdown links + `### Required Skills & Tools`. No free-form text.
- **walkthrough.md must NOT contain its own prerequisites list** — only a reference: `See [module overview](about.md) for full prerequisites list.`
- Prerequisites should reference actual prior modules when applicable.
- Check that module fits logically in learning sequence.
- Verify Success Criteria section includes all key accomplishments with ✅ checkboxes.
- **Verify Understanding Check section has 5-7 questions with answers.**
- **Ensure complex actions have "What we'll do" sections before and "What happened" sections after.**
- Ensure Troubleshooting covers common issues from real usage.
- Confirm Next Steps section guides learner to the following module.
- Double-check paths use `./workspace/hello-genai/` for consistency.
- Verify no keyboard shortcuts are mentioned (use menu names instead).
