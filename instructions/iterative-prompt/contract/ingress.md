## Deterministic ingress

With a selected helm-log, the operator can write an ordinary chat task instead of `UPDn`; the writer records a new request verbatim. To make the intended context explicit, the operator can add a direction in any language, for example:

- "Let's do this in the context of the same UPD, as a new RESULT."
- "Let's create a new UPD in this helm-log."
- "Let's switch to the existing helm-log at `<path>` and add a new UPD there."
- "Let's create a new helm-log file at `<path>` and add a new UPD request there."

Treat these as directions to the agent, not special CLI phrases. Resolve the explicitly requested log and whether to continue an occurrence or create new work before choosing the canonical lifecycle/writer operation; preserve the operator's wording. Continuing the same UPD preserves earlier RESULTs and adds a new one; a new UPD in the same log does not change the active log. Switch or initialize a log only when explicitly requested, using the supplied path; clarify a missing or ambiguous target rather than silently selecting or creating one. These examples do not change the writer's deterministic reference-routing rules.

For chat input, `begin --helm-log "<absolute-log>" --message-file "<exact-UTF8-message-file>"` (or `--message` for a safely passed short argument) invokes writer routing inside the lifecycle operation; the agent does not select a target by intuition. Retain hash, upd-id and upd-line from the output. `ingress.process=false` means no task execution; report the placeholder/decision in the log, finish the lifecycle and stop.

For an already identified occurrence, start with `--upd-id UPDn --upd-line LINE`. One numeric reference selects it; substantive text supplements it; multiple references choose one unfinished referenced block in source order, or create new work when all referenced work is completed. Different reference spellings share one token recognizer. Ambiguity needs an explicit heading line. Without text/reference, writer next selects one nonempty pending/in-progress request; CLI adds --cli to require go.

Routing and ingress are deterministic payload features, not IDE event hooks: the agent still has to invoke the entry point. Arbitrary text containing unfenced structural headings or an unclosed fence is rejected rather than silently escaped. Record this blocker and request a safely fenced example. Two writers on the same file and concurrent Git-index operations remain unsupported.
