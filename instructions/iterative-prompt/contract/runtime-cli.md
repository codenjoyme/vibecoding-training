---
name: iterative-prompt-runtime-cli
description: Optional CLI-consumer protocol for watching and processing one ready helm-log request.
version: 3.1.0
---

# CLI subscription runtime

Follow the [common lifecycle](dispatch.md#normal-dispatch-begin-and-finish) and the [watch capability](../scripts/watch/SKILL.md) when using a watcher. This document defines the optional protocol for a CLI consumer; iterative-prompt does not launch Copilot, choose its model, materialize an agent identity, or provide an internal CLI loop.

The consumer owns its CLI process, authentication, agent instructions, workspace, continuation policy, and stop/restart behavior. It may call the watch CLI synchronously with an explicit helm-log; the watcher returns once with the selected ready occurrence's `upd` and canonical `upd_line`. A newer draft does not hide earlier ready work. The watcher never executes a request or starts another model process.

After readiness, run `lifecycle begin --cli --helm-log LOG --upd-id UPDn --upd-line LINE` with the returned occurrence; add `--init` if the profile is not retained. Consume its request and hooks, then use one `lifecycle finish` as in the common lifecycle. While executing, follow the [amendment checkpoints](amendments.md#active-request-amendments); already dispatched clarifications need no new go. Whether to wait for another request is the consumer's policy.

Watcher exit 2 means the file is missing; create it through prompt-write only when expected. Exit 3 is the explicit runtime bound, 4 the consecutive-error limit, and 130 interruption. Retry consciously. Placeholder, blocked, empty, and completed requests do not wake automatically. A consumer must serialize writers and commits per repository; multiple writers to one helm-log or concurrent Git-index operations are unsupported.

The Brick does not launch a CLI agent, set its model, materialize a consumer identity, maintain a session log, or automatically restart a process. A caller that needs a long-running CLI agent owns its launcher and environment-specific identity/integration instructions.