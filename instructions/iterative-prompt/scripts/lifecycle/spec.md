# Lifecycle facade

```yaml-contract
type: feature-spec
id: iterative-prompt/lifecycle-facade
feature: Opt-in cold bootstrap and primary two-call iterative-prompt dispatch
status: accepted
version: 2
```

The facade composes the existing readers, writer and status operations. It neither owns work execution nor changes the legacy commands, conversation capture, watcher, hook registration, or Git authorization.

| Requirement | Verification |
|---|---|
| LF1: Cold begin reads the ordered channel profile from a manifest and returns complete texts and hashes. Warm begin is quiet by default; conditional begin returns unchanged markers for retained digests and complete texts for other entries. Every begin registers the selected UPD and returns its processed-input candidate. | [Cold and warm starts](tests/case1/scenarios/lifecycle.md#cold-and-warm-starts), [Profile and digest changes](tests/case1/scenarios/lifecycle.md#profile-and-digest-changes) |
| LF2: Finish rejects stale input, wrong start, and an occupied index before appending RESULT. Preserve prior outcomes and avoid duplicate finish. | [Guarded completion](tests/case1/scenarios/lifecycle.md#guarded-completion) |
| LF3: Commit the exact selected files, log and eligible journal locally when enabled; otherwise finish without staging. | [Scoped Git and non-traced mode](tests/case1/scenarios/lifecycle.md#scoped-git-and-non-traced-mode) |
| LF4: With autocommit enabled, reject changes outside the selected helm-log occurrence without writing a RESULT. Classify raw EOL-only and text changes in explicit helm-logs with a read-only command. Allow configured checkout conversion only when the outside content stages unchanged. | [Native scope tests](tests/test_helm_log_scope.py) |

The [sub-skill](SKILL.md) owns the parameter and output contract. The facade is not a transaction, watcher, automatic hook or proof of context retention. Savings in a live IDE depend on the caller and provider; this change does not claim measured credit savings.
