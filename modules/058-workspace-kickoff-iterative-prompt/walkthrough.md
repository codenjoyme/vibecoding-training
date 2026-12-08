# Workspace Kickoff with Iterative Prompt - Hands-on Walkthrough

You're about to learn a technique for starting any AI-assisted investigation: dump all your materials into a folder, then write a single `main.prompt.md` file — your `development log` — that tells the AI what's there and what you want. This file lives alongside the materials and becomes a permanent artifact — your breadcrumb trail for future reference. As the work evolves, you add `## UPD[N]` blocks instead of starting new chats. You will also see how the current skill tracks each UPD and drives the same log from either an IDE or the Copilot CLI.

## Prerequisites

See [module overview](about.md) for full prerequisites list.

## What We'll Build

You'll create a small research workspace with sample materials and a `development log` named `main.prompt.md`. You'll dispatch requests from the IDE, extend the log with new `## UPD` blocks, and see how the CLI watcher finds a ready update in the same file. You can optionally dispatch that update from Copilot CLI.

| Component | Purpose |
|---|---|
| Research folder | Holds all the raw materials (code, transcripts, notes) |
| `main.prompt.md` | The `development log` — describes the materials and what you want done |
| `<follow>` block | Identifies the iterative prompt skill for a reader starting from the file |
| `iterative-prompt` agent | Applies the IDE workflow consistently across turns, without repeating the `<follow>` instruction in chat |
| `## UPD[N]` blocks | Incremental updates that grow the `development log` over time |
| **IDE runtime** | Dispatch one UPD explicitly through the Iterative Prompt agent |
| **CLI runtime** | Optional watcher that tells a caller which UPD is ready |
| **Lifecycle tracking** | `lifecycle begin` and `finish`, with optional journal records and tracking annotations |
| **Runtime settings** | `.env.example` switches for autocommit, trace output, and status-log location |

---

## Part 1: Understand the Problem This Solves

### Why not just type in the chat?

When you start a chat session, your prompt disappears into history. A week later, when you (or a teammate) open the same folder and wonder "how did this analysis start?" — the chat is gone or buried.

A `.prompt.md` file saved in the folder:
- Stays with the project in version control
- Can be run again at any time
- Shows future readers exactly what question kicked off the work
- Can be shared, reviewed, or improved like any other file
- Grows with `## UPD[N]` blocks without losing the original context

### When does this technique apply?

- You cloned a repository you've never seen and need to understand it quickly
- Someone shared meeting transcript files and you want to extract decisions
- You have scattered notes and chat excerpts and want to synthesize them
- You want to write a document, proposal, or summary from raw inputs

---

## Part 2: Set Up a Research Folder

### What we'll do

Create a small folder that simulates a real research scenario: a mix of materials you want AI to analyze.

### Steps

1. Create the practice folder for this module:
   - Windows: `c:/workspace/hello-genai/work/058-task/`
   - macOS/Linux: `~/workspace/hello-genai/work/058-task/`

   > This follows the course convention: all module exercises go into `work/[module-number]-task/`. The `work/` folder is gitignored, so it's safe to experiment here.

2. Open the course repository in your IDE. Keep it as the workspace root so Copilot can discover the repository's agent and skill. Open `work/058-task/` in the file tree.

3. Add some raw materials to the folder. For this exercise, create or copy in at least two of the following kinds of files:
   - A short `.md` file with notes or ideas
   - A `.txt` file with a short meeting transcript (you can paste a few lines of a real or invented meeting)
   - A short code file from any project you're familiar with

   > These are your raw inputs. In a real scenario you might clone a repo here, copy chat excerpts, paste transcript text, or download documents.

4. Confirm you see your materials under `work/058-task/` in the IDE file tree.

### What just happened

You simulated the "landing zone" — a folder where all the raw inputs live. The `work/058-task/` folder acts as your research workspace for this exercise. The AI will be able to read everything in this folder when you run your kickoff prompt.

---

## Part 3: Write the Kickoff Prompt File

### What we'll do

Create `main.prompt.md` — your `development log` — at the root of the research folder. This file does three things:
1. Links to the iterative prompt skill via a `<follow>` block
2. Tells the AI what materials are in the folder and what you want done
3. Provides a starting point that can grow with `## UPD` blocks

### Steps

1. Create a file named `main.prompt.md` at the root of your `work/058-task/` folder.

2. Write the following structure (adapt the content to match your actual materials):

```markdown
<follow>
iterative-prompt/SKILL.md
</follow>

## UPD1

# Research Kickoff

## What's in this folder

This folder contains:
- [describe file 1, e.g. "notes.md — my braindump on the project"]
- [describe file 2, e.g. "transcript-2024-11-15.txt — meeting with the team"]
- [any other materials]

## What I want

[Write your raw goal here — don't over-polish it.
Example: "I want to understand what decisions were made in these meetings
and what's still unresolved. Also flag anything that looks like a risk."]

## Action items

1. Read all files in this folder and understand their content.
2. [Your second action, e.g. "Extract all open questions and decisions"]
3. Save the result as `output.md` in the same folder as this prompt.
```

3. Save the file.

### What just happened

The `development log` captures your intent in your own words and sits beside the materials. The `<follow>` block identifies the skill; in the IDE, you dispatch the UPD explicitly, without `go`.

---

## Part 4: Run the Kickoff Prompt from the IDE (IDE runtime)

### What we'll do

Use the **IDE runtime** to process one UPD without copying the whole file into chat. See the [IDE runtime contract](../../instructions/iterative-prompt/contract/runtime-ide.md) for details.

### Steps

1. Open `work/058-task/main.prompt.md` and select the `## UPD1` heading.
2. Keep this coaching chat open for the walkthrough. Start a **separate IDE chat session** for the exercise and select `iterative-prompt` there. The course checkout includes the VS Code agent. If your IDE does not show it, use the setup instructions in [Part 8](#part-8-choose-or-configure-the-iterative-prompt-agent), then return here. The learner dispatches the update in that session; the coach does not delegate it to a subagent.
3. In that session, send `Run UPD1 in work/058-task/main.prompt.md. Keep autocommit disabled throughout this exercise; do not stage or commit.` If needed, apply the process setting in Part 6 before sending this first request.
4. Watch the agent work. It stops after the selected UPD and reports a receipt. There is no IDE watcher, popup, or automatic next-UPD dispatch.

5. After it finishes, check that `output.md` (or whatever you named the result file) was created in the same folder.

6. The agent should write a `### RESULT` block under your `## UPD1` — this is the changelog of what was done.

### What just happened

`lifecycle begin` returns the selected request, its hash, and any prior results for that UPD. The agent does the work; `lifecycle finish` records the RESULT and, when tracing is enabled, closes the journal record. Autocommit is off for this exercise, so the output and log stay in the working tree.

---

## Part 5: Save It as a Breadcrumb Trail

### Why this matters

Chat sessions can be closed, lost, or buried. But the `development log` (`main.prompt.md`):
- Stays in the folder alongside the outputs
- Can be committed with the related work in a tracked project (this exercise stays under ignored `work/`)
- Shows anyone who opens the folder later where the analysis started
- Can be re-run at any time to reproduce the initial exploration
- Contains both the request (`## UPD`) and the result (`### RESULT`) — a complete record

### Good practices

- The default name is `main.prompt.md`, but you can use any name that fits: `phase1.prompt.md`, `aggregate.prompt.md`, `research-kickoff.prompt.md` — whatever describes the purpose
- **Check for secrets before committing.** The `development log` is a text file that goes into version control. Before `git add`, scan it for accidentally pasted API keys, tokens, or credentials. Use [`instructions/handle-secrets-in-ai-workflows.agent.md`](../../instructions/handle-secrets-in-ai-workflows.agent.md) to run a safety check
- You can reference files and images located next to the `development log` — in most IDEs, copy-pasting a file into a markdown document creates a relative link automatically
- **Commit the `development log` together with the changes it produced.** This gives readers a historical connection: what was asked, in what context, what changes it led to, and how the agent reported back
- You can share a `development log` from one workspace with an agent running in another workspace — just give it the file path or paste a link. This way, two agents in different projects can coordinate through shared logs

---

## Part 6: Grow the Prompt with UPD Blocks

### Why this matters

A kickoff prompt is rarely final. As your investigation evolves, you think of new angles, clarifications, or follow-up instructions. Instead of opening a new chat and re-explaining context from scratch, you add a new `## UPD[N]` block at the bottom of the same file.

### How it works

Each `## UPD[N]` block is a self-contained update. The log preserves earlier requests, but the agent processes the selected UPD and reads older entries only when it needs them. The lifecycle is `begin` → work and verification → `finish`. With autocommit enabled and the Git scope clean, `finish` commits the RESULT and its related work together.

In the IDE, send the UPD number to dispatch it. A final standalone `go` is for optional CLI watching, not for IDE dispatch.

### Steps

1. Reopen `main.prompt.md` from the earlier exercise.

2. At the bottom of the file, add a new section:

```markdown
## UPD2

Also extract any action items assigned to specific people.
Add them to output.md under a separate heading `## Action Items`.
```

3. Save the file.

4. Select `## UPD2` and send `UPD2` in your dedicated `iterative-prompt` session. If you started a new chat, specify the log path and review-only mode again.

5. Confirm that the agent added the action items to `output.md` and recorded a new RESULT without rewriting UPD1.

### What just happened

The `development log` is now a living document. It holds your original intent, the AI's results, and your refinements — all in version control, all in one place. Future readers (including your future self) can reconstruct the full story of the investigation by reading one file.

### Using the bundled Iterative Prompt skill

The course ships the skill under `instructions/iterative-prompt/`; it does not require a `.dark-factory` installation. Cold startup and entrypoint generation require Python 3.10+ and PyYAML (`python -m pip install "PyYAML>=6,<7"` if it is missing).

See the [settings contract](../../instructions/iterative-prompt/contract/settings.md) and the [local settings example](../../instructions/iterative-prompt/.env.example). The example enables autocommit; for review-only work, set `ITERATIVE_PROMPT_AUTOCOMMIT=false` in the process running lifecycle, or in the skill's local `.env` if there is no process override. Do not overwrite an existing `.env` or commit it.

The skill keeps the pattern and runtime mechanics separate, with a few operational files:

| File | What it covers |
|------|----------------|
| [Skill entrypoint](../../instructions/iterative-prompt/SKILL.md) | How to enter the workflow or load its full authoring context |
| [IDE runtime](../../instructions/iterative-prompt/contract/runtime-ide.md) | One explicit dispatch per turn; receipts and conversation pauses |
| [CLI runtime](../../instructions/iterative-prompt/contract/runtime-cli.md) | One-shot readiness and the caller's responsibilities |
| [Lifecycle](../../instructions/iterative-prompt/scripts/lifecycle/SKILL.md) | `begin`, guarded `finish`, and optional tracking and commits |

---

## Part 7: Run the Same Development Log from the Copilot CLI (CLI runtime)

### Why this matters

The same `development log` you just used in the IDE can be driven from a plain terminal — no VS Code, no Copilot Chat. This is the **CLI runtime**. It's useful when:

- You want to run the agent on a server, in WSL, in Docker, or over SSH where no IDE is available
- You want to run multiple agents in parallel — one CLI process per `development log` in different terminal windows
- You want a transparent, scriptable workflow you can wrap in CI/CD or shell automation
- You want to see exactly what the agent is doing live in the terminal stream

The skill now supplies a one-shot watcher, not a Copilot launcher. A CLI consumer owns its agent session, authentication, and whether to wait for another request.

### What we'll do

Use the watcher to locate the next ready update, then dispatch that exact occurrence to a CLI agent.

### Steps

1. Set up and sign in to [GitHub Copilot CLI](../../instructions/github-copilot-cli-installation.agent.md) if you want to complete the agent portion. The Python watcher itself needs no Copilot account.
2. From the course root, run the watcher. Do not have two agents writing to the same log.

   ```text
   python ./instructions/iterative-prompt/scripts/watch/scripts/tool.py --max-runtime 120 work/058-task/main.prompt.md
   ```

3. While it waits, append this update in the editor and save:

   ```markdown
   ## UPD3

   Add a short Risks section to output.md. Distinguish reported risks from your own inferences.

   go
   ```

4. The watcher prints the ready `upd` number and `upd_line`, then exits. It does not run the request or write to the log.
5. Start Copilot CLI from the course root with `copilot`. Give it the [CLI runtime contract](../../instructions/iterative-prompt/contract/runtime-cli.md), the log path, and the exact occurrence returned by the watcher. Ask it to run `lifecycle begin --init --cli`, do and verify the work, then run `lifecycle finish` with autocommit disabled. Check `output.md` and the resulting `### RESULT`.

### New operational features in the current skill

`begin` returns a request hash; `finish` rejects it if you changed the request after the agent read it. With tracing on, look for the JSONL records and `(tracked: start : finish)` annotation. Turning tracing off suppresses the journal and tracking annotation, not the RESULT. Turning autocommit off leaves the work and RESULT uncommitted.

For advanced work, `multi result` lets one UPD contain several independent sub-tasks with one RESULT and commit per sub-task, while multi-repo rules keep commits separate in each repository and require the compact chat receipt to list every touched repository.

### What just happened

The same log works in both runtimes. The IDE dispatches a selected UPD explicitly; a CLI consumer can use the watcher to find a ready UPD. Both process the selected request through the same lifecycle.

---

## Part 8: Choose or Configure the Iterative Prompt Agent

### What we'll do

Check that your IDE can select a dedicated `iterative-prompt` agent. The file's `<follow>` block points to the skill; selecting the agent is the more reliable alternative to relying on that block alone. It gives the session a consistent entry point for dispatch and completion. Keep the block in the example log so someone opening the file can still find the skill.

### Steps

1. In VS Code, confirm that the **agent picker** shows `iterative-prompt`. The course's [workspace agent](../../.github/agents/iterative-prompt.agent.md) is already installed for this checkout.

   ![Iterative Prompt agent in the VS Code agent picker](./tools/img/01-iterative-prompt-agent-picker.png)

2. If your platform does not have the agent, give your AI harness the [source agent definition](../../instructions/iterative-prompt/agent/iterative-prompt.agent.md) and ask it to create the equivalent using your platform's supported custom-agent format, location, and terminal tools. Use this prompt:

   ```text
   Create an iterative-prompt custom agent for this platform using the source
   agent definition at instructions/iterative-prompt/agent/iterative-prompt.agent.md.
   Preserve the local skill path, explicit UPD dispatch, selected-log chat capture,
   and lifecycle begin and finish. Use this platform's agent format and tools.
   Tell me where to select the new agent.
   ```

3. Reload the IDE or open a fresh session if required, then verify you can select the agent. If the platform has no custom-agent support, use an Agent Mode session and explicitly give it the local skill, IDE runtime, and selected log. This is a fallback, not evidence that a custom agent was installed.

### What just happened

You verified how to enter the same workflow on your platform. Installing or selecting the agent does not select a log on its own.

---

## Part 9: Dispatch from a Separate IDE Session

### What we'll do

Start a fresh working session while keeping the coaching chat separate. Use the same practice log to verify that the record survives the change of session.

### Steps

1. Wait for any IDE or CLI run on the practice log to finish. Only one agent should write to the log at a time.
2. Append a new, unused `## UPD` heading (for example, `## UPD4` after Part 7) to `work/058-task/main.prompt.md`. Give it a read-only task: `Read output.md and report the section headings. Do not edit the report.`
3. Start a new IDE chat, select `iterative-prompt`, and send the identifier with its log path (for example, `Run UPD4 in work/058-task/main.prompt.md. Keep autocommit disabled for this session; do not stage or commit.`). You can use just the UPD number on subsequent turns once that log is selected. No `go` is needed.
4. Verify that the receipt links to the intended UPD and its new RESULT. Bring the receipt back to the coaching chat rather than asking the coach to run the task for you.

### What just happened

The new session worked from the selected log, not from the old chat's memory. The receipt points to the outcome in the file.

---

## Part 10: Turn an Ordinary Chat Message into a New UPD

### What we'll do

Send a request in chat without typing a block by hand. The [ingress rules](../../instructions/iterative-prompt/contract/ingress.md) determine where that request goes.

### Steps

1. In the dedicated session with `work/058-task/main.prompt.md` already selected, send this exact message without an UPD reference:

   ```text
   Which question about booking reminders did the team leave open? Answer in the log without changing the report.
   ```

2. Refresh the log and compare the new request body with what you sent. Verify that a new `## UPD` was allocated, its body preserves the chat text, and its `### RESULT` contains the answer. Earlier blocks and the report should be unchanged.

### What just happened

Even a question becomes file-backed work when the session has an active log and is not paused. Ordinary unreferenced text creates a new request; an explicit supplement to a running UPD does not.

---

## Part 11: Amend an Active UPD Without Restarting It

### What we'll do

Change a request while it is in flight. The [amendment contract](../../instructions/iterative-prompt/contract/amendments.md) checks the selected request's hash at meaningful checkpoints and again at completion.

### Steps

1. Append a new UPD asking the agent to cross-check the report against both source files, then summarize any discrepancies in the RESULT without editing the report. Dispatch that block in your dedicated session.
2. While it is still running, save this at the end of the **request body**, before any RESULT or next UPD heading: `Also report who is responsible for preparing the sign-up instructions and when they are due.` You do not need another `go` or a second dispatch. Alternatively, if your IDE supports interrupting the active turn with a message, send: `This is a supplement to the current UPD, not a new task: also report who is responsible for preparing the sign-up instructions and when they are due.` Use one method for the exercise; if the host only queues chat messages, use the saved-file method.
3. Verify that the same UPD's RESULT includes the requested owner and deadline and that no extra UPD was created. If the agent finished before you saved the edit, leave the completed history alone and retry with a new practice UPD.

### What just happened

The agent can notice a saved change after a batch of work or a verification step. It reloads the request, handles the differences, and repeats affected checks. If a change has not yet been processed, `finish` rejects the stale hash before recording a RESULT; the agent must incorporate the amendment before completing. This is not continuous polling and does not reopen an already finished request.

---

## Part 12: Pause the Workflow, Then Capture and Resume

### What we'll do

Keep the session's working context for a discussion without immediately logging each message. Import that dialogue explicitly when the capture integration is available.

### Steps

1. Between UPDs in the dedicated session, send: `Pause the file-backed workflow. Let's talk in chat without logging this discussion yet.` Then ask how the library could measure unused bookings. Confirm the log does not gain a new UPD during the discussion.
2. When the discussion is over, review it for secrets or sensitive material, then send: `Capture the paused dialogue in the selected helm-log and resume the iterative-prompt workflow. Keep autocommit disabled.` With the optional upstream `run-telemetry` session-token-report available, the agent exports the pause request and ensuing dialogue up to but excluding the capture command, imports the exchanges once, and records the capture command separately.
3. If capture is unavailable in the course checkout or fails before import, expect an error and no automatic resumption. Do not retry blindly or assume the chat was copied. To continue without import, explicitly say `Resume the iterative-prompt workflow without capturing this conversation.`
4. Once resumed, send a new unreferenced practice question and verify it goes to the same log again. If capture succeeded, check that the dialogue appears once before that new work.

### What just happened

Pausing preserves the session and selected log without writing to it. Capturing is an explicit operation, not a default consequence of resuming. See the [IDE pause and capture contract](../../instructions/iterative-prompt/contract/runtime-ide.md#conversation-pause).

---

## Part 13: Target an Exact UPD When Numbers Repeat

### What we'll do

Use a heading coordinate when the log contains repeated UPD numbers, which can happen after importing history. Do not change the existing log just to manufacture a duplicate.

### Steps

1. In the editor, find the heading line for the unexecuted `UPD3` from Part 7, if you skipped its optional CLI execution. Otherwise append a new read-only practice request with an unused number. Use that heading as the target for this exercise.
2. In the dedicated session, send the log path, UPD number, and exact heading line, or link directly to the heading. For example, adapting the identifier and line to your file: `Run UPD3 at heading line 25 in work/058-task/main.prompt.md. Do not stage or commit.`
3. Compare the receipt's UPD and RESULT links with the editor. If you gave an ambiguous or stale target, locate the correct heading and provide its updated coordinates rather than telling the agent to guess.

### What just happened

The log path and heading line identify a specific occurrence. The number alone does not always do so. See the [format and identity contract](../../instructions/iterative-prompt/contract/log-format.md).

---

## Success Criteria

- ✅ Created `work/058-task/` with at least 2 sample materials
- ✅ Wrote a `main.prompt.md` with a `<follow>` block and a `## UPD1` containing your goal
- ✅ Ran the prompt from the IDE in Agent Mode (IDE runtime)
- ✅ Verified the AI completed the action items and wrote a `### RESULT`
- ✅ Confirmed the output file was saved in the same folder as the prompt
- ✅ Added a `## UPD2` block and saw the agent pick it up incrementally
- ✅ Saw the CLI watcher return the number and heading line for `## UPD3`
- ✅ If using Copilot CLI, dispatched that occurrence and checked its RESULT
- ✅ Explained `begin` → work and verification → `finish`
- ✅ Kept the exercise uncommitted and located the settings for optional tracing and autocommit
- ✅ Explained when to use multi-result mode and how multi-repository commits stay separate
- ✅ Selected the bundled agent or configured the platform equivalent (or identified the explicit fallback)
- ✅ Dispatched an exact UPD from a separate working session and checked its receipt
- ✅ Sent a chat question that became a new UPD with its own RESULT
- ✅ Amended an active UPD and verified the addition was handled in the same block
- ✅ Paused without logging, then resumed with capture if available or explicitly without it

---

## Understanding Check

1. **How would a teammate repeat your analysis on updated materials?**
   Key points: use the saved prompt alongside its source files; earlier UPDs and RESULTs preserve what was asked and done.
2. **How do `<follow>`, the dedicated agent, and the log path help a fresh IDE session pick up work?**
   Key points: `<follow>` identifies the skill; the selected agent applies the workflow on each turn; the path and, if needed, the heading line identify the exact UPD.
3. **When does an ordinary chat question become a new UPD?**
   Key points: the session has a selected log, is not paused, and the question does not reference or explicitly supplement an existing UPD.
4. **What happens if you save a correction after `begin` but before `finish`?**
   Key points: a checkpoint can catch the changed request; guarded `finish` rejects a stale hash. The agent handles the change and rechecks its work before recording the RESULT.
5. **What does the CLI watcher do with a final standalone `go` that the IDE does not need?**
   Key points: it reports the ready UPD number and heading line without invoking a model; the caller chooses whether to dispatch it and whether to wait again.
6. **How do you keep a discussion out of the log, then bring it back deliberately?**
   Key points: explicitly pause, review the dialogue for sensitive data, and request capture and resumption. If capture is unavailable, explicitly resume without import.
7. **How do tracing, autocommit, `multi result`, and multiple repositories affect completion?**
   Key points: tracing adds journal coordinates; autocommit controls scoped commits, not RESULT creation. `multi result` separates independent tasks; multi-repository completion keeps commits separate by repository.

---

## Troubleshooting

**The AI didn't read all my files**  
Make sure the course repository is the open workspace. Point the agent to `work/058-task/` if it did not locate the research materials.

**The agent didn't write a `### RESULT` block**  
Verify you selected the dedicated agent, gave it the correct log and UPD, and received a completion receipt. If you are using a generic Agent Mode session instead, point it explicitly to the local skill and IDE runtime. A `<follow>` block by itself is not an IDE dispatch.

**The output file was saved in the wrong location**  
Be specific in your action items: "Save as `output.md` in the same folder as this prompt file." The AI interprets relative paths from wherever it's currently working.

**The Iterative Prompt agent does not appear in VS Code**

Open the course repository rather than just the practice folder, and reload VS Code so Copilot can discover the workspace agent.

**The agent stopped after UPD1 and didn't pick up UPD2**  
Select the `## UPD2` heading and send `UPD2` to the agent. This is expected in the IDE.

**The agent reports that the UPD changed during work**

Keep the amendment in the request body. The agent should reload the selected request and recheck the affected work rather than recording a RESULT for the old hash.

**A paused discussion cannot be imported**

Capture requires the optional upstream integration. If it is unavailable, explicitly resume without capture or stay paused; do not assume missing dialogue has already been imported.

**(CLI runtime) `copilot: command not found`**  
Follow the [Copilot CLI setup guide](../../instructions/github-copilot-cli-installation.agent.md) and verify that `copilot --version` works.

**(CLI runtime) The watcher times out**

Check the log path and ensure the pending update ends with a standalone `go` outside a code block. Check the [watcher contract](../../instructions/iterative-prompt/scripts/watch/SKILL.md) for exit codes.

**Lifecycle writes tracking to an unexpected directory**

Check the [settings contract](../../instructions/iterative-prompt/contract/settings.md) for process overrides and `.env` resolution. Relative journal paths are relative to the launch workspace.

**The installed agent or prompt shortcut points to `.dark-factory/bricks`**
Reload the [workspace agent](../../.github/agents/iterative-prompt.agent.md) and use the local skill under `instructions/iterative-prompt/`. The course checkout does not require a `.dark-factory` directory.

---

## Next Steps

This technique pairs well with the IDE Workspace as Knowledge Base module — where you learn to set up an entire workspace folder as a persistent knowledge base for ongoing AI conversations, not just one-time kickoffs.
