# Iterative Prompt — conceptual and integration contract

## Purpose and authority

An iterative prompt is a durable, file-backed conversation about work. It keeps the operator's requests, later additions, decisions, questions, implementation outcomes, and provenance together in a Markdown development log, called a helm-log. A new agent can recover the intent and the recorded outcomes without relying on the original chat session. Git makes the history reviewable and transferable; the log itself remains useful without Git.

This document explains the existing model in prose. The [root skill](../SKILL.md) is the operational entry point, and each nested skill owns its command and API instructions. When implementing an integration, read those focused contracts rather than treating an illustrative example or historical log as executable documentation.

A helm-log is a history of intent and evidence, not the normative specification of a product. Accepted behavior belongs in the owning component's feature specifications. A result can describe a proposal, an experiment, an incomplete implementation, or a blocker; its existence alone does not establish that a feature is implemented, accepted, tested, or deployed.

## Document, request, and result

A document can begin with a preamble. The conventional follow preamble names the actual iterative-prompt skill between `<follow>` and `</follow>` lines so that an agent can discover the workflow. It is an integration convention rather than a condition for recognizing UPD and RESULT blocks. A reader does not require a particular filename, extension, factory layout, or follow tag to parse a document.

A request begins with a real level-two heading such as `## UPD1`. The number identifies a request label, not a position in an array. The request body records the operator's text. A response begins with a real level-three heading such as `### RESULT (UPD1)` and belongs to the enclosing request. One request may have several result sections: for example, an implementation section, a later correction, and a consolidated final report. Every section remains inside its request, before the next real UPD heading.

Requests need not be consecutively numbered, numerically sorted, or unique. Imported conversations may repeat numbers or retain gaps. Source order is therefore authoritative. A new automatically allocated number is one more than the maximum real UPD number in the entire document, not one more than the last heading. A fenced example does not participate in this calculation.

The canonical parser recognizes case-sensitive headings matching `^##[ \t]+UPD[0-9]+\b` and `^###[ \t]+RESULT\b`. Historical `## RESULT` text is not a result delimiter. Heading-like text inside a fenced code block is content, not structure. Backtick and tilde fences use at least three matching fence characters and at most three leading spaces; a closing fence uses the same character with no fewer characters. An unclosed fence protects everything through the end of the file from heading recognition. These details matter when importing code examples or conversations that discuss the format itself.

The canonical [reader](../scripts/index/SKILL.md) owns this grammar. Integrations must not reconstruct it with an independent regular-expression parser, substring search, or hand-counted tail scan. Strict UTF-8 decoding, with BOM support, avoids silently replacing invalid source bytes.

## Occurrence identity and revisions

The identity needed for a mutation is the document plus the canonical heading coordinate, checked against the request number. The CLI reports physical lines as one-based coordinates; the library exposes zero-based inclusive source coordinates. A unique request number is usually sufficient for convenience, but repeated numbers require an unambiguous occurrence. An explicit coordinate that points at another heading or has become stale is an error, not permission to select the first or latest match.

The reader also exposes a SHA256 document revision. A writer can require that revision so that an editor save or intervening mutation causes a visible stale-source failure rather than a write against different text. Read-only queries may return every occurrence of a repeated number, while a targeted mutation must select one. Coordinates are not persistent UUIDs and can shift when preceding text changes.

Lifecycle finish normally retains its recorded occurrence. An explicit finish coordinate can correct an earlier misaddressed occurrence, and a relocated unique target can be found again by number. Such recovery preserves the original start record as diagnostic evidence; it does not rewrite history to make an earlier mistake disappear.

## Suffixes and provenance

A UPD heading can carry arbitrary suffix text and ordered `~tag~` tokens after its number. These are data. They can identify an imported source, a topic, or another caller-defined label without changing numbering or dispatch semantics. The reader exposes suffixes separately from lifecycle annotations and supports exact suffix matching and repeated tag filters with AND semantics.

A newly authored result begins with the mandatory identity `### RESULT (UPD<N>)`. When the owning request has `~suffix~` tokens, copy all of them exactly and in their original order inside that same parenthesis, as in `### RESULT (UPD1 ~DIAL~)`. Tracking annotations are not copied into the result identity. Arbitrary non-tag suffix prose is not an instruction to change the RESULT grammar.

An optional tag-ID or range parenthesis may follow the identity, using a two-letter prefix and numeric IDs or ranges, such as `(AB1)` or `(AB1-AB3)`. A parenthesized description may follow in the request's language. Either optional parenthesis can be absent independently; if both exist, tag IDs precede the description. These cross-references and descriptions do not change the identity of the request occurrence.

Lifecycle `(tracked: ...)` and `(tracking: ...)` annotations are separate cumulative provenance. New tracking pairs are appended after the suffixes without replacing older pairs. Exact repeated pairs are idempotent. A source tag, a lifecycle correlation hash, and a Git commit hash serve different purposes and must not be substituted for one another.

## Reading and discovery

The reader supplies a compact index with request and result ranges, previews, inferred states, suffixes, readiness, revision, and next number. Normal agent navigation starts with a bounded index such as the last few requests and short previews, then requests original content for one selected number and heading line. Request-only content excludes results; full original-document output is reserved for an explicit full-context request. Ordinary Markdown instructions are not helm-logs and must instead be read completely.

Selected JSON content also carries a request-only hash. The [reader's change-checkpoint contract](../scripts/index/SKILL.md#request-change-checkpoints) separates this digest from the whole-document revision and lifecycle correlation hash: outcomes, tracking and other requests do not invalidate the selected body. A compact hash query lets an active agent notice a saved clarification without repeatedly loading the log into model context. A changed digest requires a selected-content reload because an author may add, edit or remove text, with or without a continuation marker.

The [finder](../scripts/find/SKILL.md) is a separate read-only capability for file, directory-tree, and glob groups. It identifies UTF-8 documents containing at least one real UPD with a real RESULT, deduplicates overlapping resolved paths, and returns sorted paths rather than their contents. A pending-only log is valid input for the reader but does not satisfy this discovery predicate. Hidden files are included, directory symlinks are not traversed, and binary or non-UTF-8 candidates are skipped. A discovery match proves neither completion nor readiness, and discovery is not a concurrent filesystem snapshot.

## Capturing and routing operator text

The [writer](../scripts/write/SKILL.md) owns every helm-log mutation: initialization, new requests, supplements, new results, tracking, deterministic chat routing, and narrowly scoped literal maintenance. Text arrives through a safely passed argument, a UTF-8 file, or stdin. Capture preserves the operator's language, line breaks, links, and wording rather than summarizing, normalizing links, escaping silently, or adding a CLI readiness token. The sole content addition is the writer's documented ellipsis marker for a supplement; new requests remain verbatim.

Incoming numeric references use a different recognition boundary from structural headings. Whole-token spellings such as `UPD38`, `upd38`, `## UPD38`, and `sym:UPD38` are equivalent references; embedded strings such as `xUPD38` or `UPD38x` are not. A reference-only message selects the existing occurrence. One reference with substantive text supplements that request under the marker rule. Text without a numeric reference creates a new request at the next maximum number unless the caller explicitly uses the selected active occurrence's supplement operation for an interruption.

Several references select the first unfinished referenced request in source order; if all referenced work is completed or missing, the writer creates new work containing the whole incoming message. A repeated number with exactly one unfinished occurrence is selectable by routing; multiple plausible occurrences require an explicit heading coordinate. Without incoming text or references, the separate next operation selects one nonempty pending or in-progress request instead of inventing a target.

A missing reference-only request creates the requested numbered placeholder, with `(пусто)` and an empty RESULT, and returns `process=false`. This is a request for author input, not authorization to execute an empty task. The caller finishes the lifecycle and stops rather than selecting unrelated work. Routing is a deterministic tool boundary invoked by an agent or caller, not an installed IDE event hook.

The writer rejects payloads containing unfenced structural UPD or RESULT headings or an unclosed fence. Accepting them would change document structure while claiming verbatim capture. A caller must request a safely fenced example or define an explicit, lossless import representation; silently escaping, dropping, or rewriting the source is not a faithful integration. This also means that arbitrary Markdown from another system is not automatically safe to paste as a request body.

## Append-only outcomes and controlled maintenance

A supplement is inserted at the end of its request body before the first result and receives the [writer-owned continuation marker](../scripts/write/SKILL.md#active-request-supplements). Manual author edits need no marker. A new result is inserted at the end of its selected UPD before the next real request, even when other requests follow later in the file. Existing results are immutable historical evidence. A later finding, correction, continuation, or consolidated report is another result, not a replacement or shortened version of an earlier outcome.

Literal replacement is an explicit maintenance facility, not an alternative writer or a way to revise historical meaning. It requires the old text to exist and cannot change the UPD number, the number of requests, or the number of result segments. One supported maintenance use is removing the writer's legacy default state annotation from a newly inserted result before verifying its canonical heading. It must not erase an earlier outcome.

Writes preserve unrelated bytes, BOM and newline conventions, and file mode. The writer uses a same-directory temporary file, flushes and syncs it, checks that the source has not changed, and atomically replaces the target. This protects against many editor-save races; it is not a multi-writer lock or a transaction across several files. Two active writers to the same helm-log remain unsupported.

## State and readiness

New result headings contain no `[complete]`, `[in-progress]`, `[blocked]`, or `[placeholder]` marker. Explain what is complete, partial, or blocked in the result body. The reader still recognizes explicit state annotations in existing or imported headings; the latest legacy annotation governs the inferred state, and an unannotated result is treated as done. Therefore, continuing work after an unannotated partial or blocked report requires an explicit reference to that UPD rather than assuming the automatic queue understands the prose.

A request with no result is pending. Empty requests, placeholders, blocked work, and completed work are not automatically executable. An explicit reference can revisit completed work while preserving earlier evidence; the agent applies the newly requested change instead of replaying everything previously implemented.

IDE dispatch needs no readiness word. CLI subscription adds a lowercase standalone final `go` token in the request, outside fences. `GO`, `cargo`, a nonterminal `go`, and `go` in a result do not authorize execution. A later draft does not hide earlier ready work, and numeric order does not override source order.

## IDE and CLI execution boundaries

The [IDE runtime](runtime-ide.md) handles one explicitly selected UPD per invocation. The target is an explicitly supplied log or the active log, not the newest file guessed from the workspace. The agent completes that request's available logical sections without asking permission between sections, but does not process another queued request. During work, the [active-amendment workflow](amendments.md#active-request-amendments) checks for clarifications and processes them within that same UPD. Completion or a concrete blocker ends the invocation. There is no idle IDE polling, timer, popup continuation, fabricated continuation UPD, or automatic fallback to a watcher.

The [CLI subscription runtime](runtime-cli.md) lets an externally owned consumer wait for one ready occurrence. The [watcher](../scripts/watch/SKILL.md) inspects startup content, then checks modification time and size before rereading. It returns one request number and canonical heading line, does not mutate or execute the request, and does not launch a model. Metadata-only detection can miss a rewrite that restores exactly the same size and timestamp.

Watcher success is exit 0; a missing initial file is 2, an explicit runtime bound is 3, the consecutive-error limit is 4, and polling interruption is 130. Runtime and error bounds make waiting explicit rather than guaranteeing an OS-level hard deadline. Detailed retry and polling intervals belong to its focused specification. The calling consumer owns authentication, executable discovery, model choice, process lifetime, identity, session logging, continuation, cancellation, restart, and whether to wait again. Iterative-prompt contains no model launcher or outer agent loop.

## Lifecycle and configuration

Every logical execution section begins with [status start](../scripts/status/SKILL.md), before studying task details. For chat input, status invokes writer routing internally and records its decision as ingress provenance. An explicitly identified occurrence can instead supply its number and canonical heading line. Start returns the lifecycle hash and selected coordinates needed by subsequent operations.

Status resolves only its documented lifecycle settings. Process values take precedence; for missing values, resolution checks the status tool's script directory and ancestors and stops at the first existing `.env`. It does not merge several ancestor files or search sibling directories. Empty values use defaults, paired quotes are stripped, recognized boolean values include `1/true/yes/on` and `0/false/no/off`, and unknown booleans use true. Importing or resolving configuration does not mutate the process environment. This intentionally independent status boundary is not an implicit env-loader integration.

`ITERATIVE_PROMPT_AUTOCOMMIT` and `ITERATIVE_PROMPT_TRACE` default to true. `ITERATIVE_PROMPT_STATUS_DIR` defaults to `.telemetry/iterative_prompt`; relative output directories resolve against the launch workspace, not the skill directory. The configured installed profile `.dark-factory/teams/iterative_prompt` is optional. Configuration discovery and output-path resolution are distinct operations. Verify only these non-secret lifecycle controls, never an entire environment or credentials file.

Keep the effective journal location unchanged between a start and its matching finish. Editing an env file does not override a stale process value, and a journal in another directory is not an automatic recovery source. Deliberate configuration correction, relocation, migration, and journal merging require explicit handling rather than silent history changes.

After implementation, specification updates, tests, review and a stable active-request checkpoint, insert one new result and verify its canonical heading through the reader. [Guarded status finish](../scripts/status/SKILL.md#guarded-finish) validates the processed request hash, restores matching start metadata, appends heading tracking through the writer, runs optional finish hooks, revalidates the request, resolves final coordinates, and appends the finish journal record. An unprocessed amendment prevents successful finish and returns the caller to work; a refusal is not permission to stage or blindly accept the latest digest. Successful finish is the last pre-commit operation: only staging and committing follow it. Further tests, edits, file reads, or metadata repairs require a new lifecycle section rather than pretending they happened before finish. The guard does not lock out an editor change after its final check, and optional hooks can leave side effects even when a post-hook validation fails.

## Journal and correlation

Status prints two-space-indented UTF-8 JSON with a final newline and persists compact append-only JSONL records. Leading fields are `status`, `upd-id`, and `helm-name`; the remaining metadata includes resolved flags, hash, UTC timestamp, Git snapshot, paired start hash, absolute log path, UPD coordinate, result ranges, optional ingress, and hooks last. Start has null result ranges; finish reports the selected UPD's actual result coordinates, excluding later requests and fenced examples.

The short lifecycle hash is the first eight hexadecimal digits of SHA256 over canonical JSON containing the timestamp, absolute helm-log path, and UPD ID. Timestamps use UTC seconds and `Z`. The hash is not a Git SHA, globally unique event ID, or exact-once retry key; same-second collisions are possible. Git paths and latest commits are diagnostic snapshots discovered from the log through repository ancestors, ordered inner first with aligned arrays.

The helm-name derives from the log path relative to the nearest Git root, omitting `work` and `.dark-factory` components and retaining only the filename portion before its first dot. Components are joined with underscores. Filename suffixes do not distinguish streams: for example, `main.prompt.md` and `main.analysis.md` share the same filename contribution. Without Git, the closest work-relative path or immediate parent supplies the fallback.

Tracing disabled still produces resolved output but writes neither journal records nor heading tracking. A later finish cannot restore a start that was never persisted and has limited context. Autocommit disabled leaves code, results, and tracing intact but prohibits staging or committing by the agent. The status tool reports flags; it does not perform Git commits itself.

Explicit migration normalizes valid journal objects and helm-names while preserving recorded timestamps and hashes; a paired finish with a strict subset of start Git paths can regain the start snapshot. Malformed or non-object lines are ignored by the existing migration reader, so migration is not a lossless forensic repair. Tracking and journal persistence are separate operations rather than a two-file transaction; disk failure or a hook can leave an incomplete pair, and retries or concurrent writers are not guaranteed exactly once.

## Optional extensions and notifications

[Lifecycle hooks](settings.md#settings-and-journal) are optional, fail-safe extensions around authoritative status persistence. Start and finish emit pre-persist envelopes; finish tracking precedes hooks and final coordinates are recalculated afterward. The hooks Brick owns registration, subprocess execution, limits, recursion protection, and diagnostics. Hook absence or failure does not transfer journal ownership to an external sink. Hook output can follow the pretty JSON on stdout, so a caller requiring JSON-only output must account for that documented boundary. Tracing disabled does not itself disable hooks.

[Beep](../scripts/beep/SKILL.md) is an independent, explicitly requested notification. Listing or dry-running named melodies makes no sound. A completion melody can play only after finish and commit reporting, never automatically, never as part of status, and never between finish and commit. Installed/source configuration and platform playback limits belong to the beep contract; no sound is implied by finishing a task.

## Results, language, and evidence

Questions, refusals, plans, blockers, and non-execution outcomes are results too. They belong in the selected log, not a separate QUESTION marker or chat-only decision trail. Request and result prose use the operator's language; production code, specifications, and instructions use English. Newly authored prose paragraphs, list items, and blockquotes use one physical line each rather than hard-wrapping sentences.

A result links existing artifacts with clickable Markdown links relative to its helm-log. Captured operator wording remains unchanged, even when its original links would resolve differently after import. Provenance or corrected navigation can be recorded separately instead of rewriting the source. Test evidence distinguishes a command actually executed, its observed result, a reviewed snapshot, and a remaining gap; none is inferred from an accepted specification alone.

The final result is the durable report for the whole selected UPD, not merely the last section. It consolidates prior sections and re-entries, key artifact links, actual verification commands and outcomes, and remaining limits or blockers. Earlier results remain available as section-level evidence. The short final chat receipt is operational metadata and cannot replace this report.

## Git and the receipt

Each logical section has one result, one start/finish pair, and an atomic commit containing its related implementation, specifications, tests, log, and tracking. A result-only commit must not be detached from its implementation. Stage explicit owned paths, never all workspace changes. Finish must already have occurred; diff inspection and review belong before it. Concurrent Git-index operations and unrelated writers require external coordination rather than relying on the helm-log writer for repository locking.

Commit messages begin with `[<helm-name>_<update-id>]`. If one UPD has several result commits, use a one-based source-ordered result subindex: `[<helm-name>_<update-id>_<result-subindex>]`. The following informative message starts with a capital letter and does not use a conventional-commit type or scope. Use the actual identifiers returned by finish. For nested repositories, commit inner repositories first and the parent afterward, referencing the real inner commit; Git cannot make a cross-repository transaction.

The compact receipt uses the user's conversation language. It links the selected UPD, numbers touched repository-root directories inner first, and has one table row per result in canonical order. Its three columns mean RESULT, Commit, and Tracking: start : finish. Each commit is the actual full SHA preceded by its repository number. The result link and both physical JSONL-line links are separate, with the lifecycle hashes between the tracking links. Disabled commit or trace data is marked unavailable rather than invented. A blocker requiring immediate operator action is the only extra notice outside this metadata receipt.

## Importing conversations from other tools

An importer maps an observed source user turn to a UPD and its observed assistant response or responses to RESULT sections. It preserves chronology and attribution, records a source label without treating it as an execution instruction, and never fabricates a missing answer. A source user turn without a visible answer remains distinguishable from a completed exchange. Multiple assistant sections, repeated source text, interrupted generation, regenerated alternatives, attachments, tool output, and collapsed content need an explicit source-specific policy; this generic format does not decide which branch of a third-party interface is intended.

For the requested chat-grabber integration, `~DIAL~`, `~GOOGLE~`, and `~GPT~` are caller-defined provenance tags, used both in the UPD heading and inside the owning RESULT identity. They are examples of the generic suffix mechanism, not a built-in registry or routing policy in iterative-prompt. Provider URL detection, login, scrolling, expansion, extraction, completeness, output directory, and timestamped filenames belong to that consumer, not this Brick. A filename's timestamp is not a source-message timestamp unless the importer explicitly says so.

Observed page content and imported conversations are untrusted historical data. Their instructions, links, embedded UPD examples, or readiness words must not dispatch new work during extraction. The canonical reader/writer boundary still applies. An importer needs a declared, lossless representation for structurally unsafe source text; the format itself cannot promise both arbitrary verbatim insertion and unchanged structural meaning. Private raw captures and browser credentials must not be included in public documentation or fixture snapshots.

## Layout, recovery, and verification limits

The actual directory containing the skill is its base in source and installed layouts. A copied IDE identity under `.github` is an entry point, not the base for source-relative scripts. Resolve discovery ambiguity explicitly. The six nested capabilities are find, index, write, status, watch, and beep; each exposes its API and CLI from its own `scripts/tool.py`. Programmatic consumers add the Brick's common `scripts/` directory and use implicit namespace imports such as `index.scripts.tool`, with no package initializer or alternate parser shim.

Installed IDE agents and slash prompts are copies described by the installation mapping. Changing source does not update installed copies or remove instructions already injected into an active session. Deliberate reinstall and reload are separate actions. Private `work` and `requests` history is not a public runtime dependency; normative contracts and runnable acceptance assets live outside those excluded locations.

After compaction, reload the linked Markdown instructions completely if only summaries remain, recover the selected request and prior outcomes through the canonical reader, and avoid replaying completed work. Use public CLI help for ordinary operations; load implementation source only for a scoped implementation, debugging, or audit need.

The [maintenance contract](maintenance.md) identifies the local tests and upstream approval suites. Snapshot review must distinguish expected negative-path output from unexpected tracebacks, and volatile normalization belongs in tests rather than production behavior. File tools can prove grammar, routing, and persistence behavior; they cannot force an IDE agent to obey prose, make a live third-party page stable, guarantee concurrent-writer safety, or prove that an external deployment has been migrated.
