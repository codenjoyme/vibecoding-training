# Active-request flow — detect, process, recheck, finish and commit

This scenario composes the real public CLIs without an agent, a background watcher or an IDE hook. The initial request hash represents content the caller has read and processed. A newly arrived clarification prevents finish until it has been reloaded and included in the final report.

## Start and read one selected request

> `rm -rf /tmp/active-request-flow && mkdir -p /tmp/active-request-flow && printf '## UPD1\n\nImplement the original requirement.\n\n## UPD2\n\nQueued draft, not dispatched.\n' > /tmp/active-request-flow/main.prompt.md && git -C /tmp/active-request-flow init -q && git -C /tmp/active-request-flow add main.prompt.md && GIT_AUTHOR_DATE='2025-01-01T00:00:00Z' GIT_COMMITTER_DATE='2025-01-01T00:00:00Z' git -C /tmp/active-request-flow -c user.name=Snapshot -c user.email=snapshot@example.invalid commit -qm 'snapshot base' && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/active-request-flow/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/active-request-flow --start --helm-log /tmp/active-request-flow/main.prompt.md --upd-id UPD1 --upd-line 1 > /tmp/active-request-flow/start.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/active-request-flow/main.prompt.md --upd 1 --upd-line 1 --json --content --no-results > /tmp/active-request-flow/processed.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/active-request-flow/main.prompt.md --upd 1 --upd-line 1 --hash-only`
```
ea8c65af0958968f8a843b3c1a0929470cbd221a9feae1f4f3d7ff8db3772cbe
```

## An interruption supplies an active-target supplement without an UPD reference

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py supplement /tmp/active-request-flow/main.prompt.md --upd 1 --upd-line 1 --text 'Also handle cancellation.' && cp /tmp/active-request-flow/main.prompt.md /tmp/active-request-flow/before-refusal.prompt.md && cp /tmp/active-request-flow/status/status.jsonl /tmp/active-request-flow/before-refusal.jsonl`
```
{
  "action": "supplement",
  "upd": 1,
  "upd_line": 1,
  "revision": "c44383efd01501d31bb9cf60e1f5e41ad39f41a90d5a36aad2015ec8f568413b"
}
```

A final gate cannot use the old processed hash. Its refusal changes neither the request nor the journal, and no commit is made.

> `start=$(python -c 'import json; print(json.load(open("/tmp/active-request-flow/start.json"))["hash"])'); expected=$(python -c 'import json; print(json.load(open("/tmp/active-request-flow/processed.json"))["blocks"][0]["request_hash"])'); DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/active-request-flow/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/active-request-flow --finish --started-from "$start" --request-hash "$expected" 2>&1; printf 'stale-finish-exit=%s\n' "$?"; cmp -s /tmp/active-request-flow/main.prompt.md /tmp/active-request-flow/before-refusal.prompt.md && cmp -s /tmp/active-request-flow/status/status.jsonl /tmp/active-request-flow/before-refusal.jsonl && echo 'stale-finish=non-mutating'; test "$(git -C /tmp/active-request-flow rev-list --count HEAD)" = 1 && echo 'commit=not-attempted'`
```
status: request changed; reload the selected UPD through index and process amendments before finishing
stale-finish-exit=2
stale-finish=non-mutating
commit=not-attempted
```

## Reload, include the clarification, and recheck before RESULT

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/active-request-flow/main.prompt.md --upd 1 --upd-line 1 --content --no-results && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/active-request-flow/main.prompt.md --upd 1 --upd-line 1 --json --content --no-results > /tmp/active-request-flow/reprocessed.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/active-request-flow/main.prompt.md --upd 1 --upd-line 1 --hash-only > /tmp/active-request-flow/final-check.hash && python -c 'import json; from pathlib import Path; p=Path("/tmp/active-request-flow"); old=json.loads((p/"processed.json").read_text())["blocks"][0]; new=json.loads((p/"reprocessed.json").read_text())["blocks"][0]; print("amendment-detected=",old["request_hash"]!=new["request_hash"]); print("processed-request-stable=",new["request_hash"]==(p/"final-check.hash").read_text().strip())' && python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/active-request-flow/main.prompt.md --upd 1 --upd-line 1 --text 'Original requirement and cancellation handling completed and reviewed.' > /tmp/active-request-flow/write.json && python /workspace/iterative-prompt/scripts/write/scripts/tool.py replace /tmp/active-request-flow/main.prompt.md --upd 1 --upd-line 1 --old '### RESULT (UPD1) [complete]' --new '### RESULT (UPD1)' > /tmp/active-request-flow/write.json`
```
## UPD1

Implement the original requirement.

...Also handle cancellation.

amendment-detected= True
processed-request-stable= True
```

## Guarded finish accepts only the processed request; queued work stays untouched

> `start=$(python -c 'import json; print(json.load(open("/tmp/active-request-flow/start.json"))["hash"])') && expected=$(cat /tmp/active-request-flow/final-check.hash) && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/active-request-flow/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/active-request-flow --finish --started-from "$start" --request-hash "$expected" > /tmp/active-request-flow/finish.json && python -c 'import json; from pathlib import Path; p=Path("/tmp/active-request-flow"); s=json.loads((p/"start.json").read_text()); f=json.loads((p/"finish.json").read_text()); print({"status":f["status"],"upd-id":f["upd-id"],"upd-line":f["upd-line"],"result-lines":f["result-lines"],"paired":f["started_from"]==s["hash"]})' && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/active-request-flow/main.prompt.md --upd 2 --content && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/active-request-flow/main.prompt.md --upd 1 --hash-only > /tmp/active-request-flow/after-finish.hash && cmp -s /tmp/active-request-flow/final-check.hash /tmp/active-request-flow/after-finish.hash && echo 'RESULT-and-tracking=request-hash-unchanged'`
```
{'status': 'finish', 'upd-id': 'UPD1', 'upd-line': 1, 'result-lines': [7], 'paired': True}
## UPD2

Queued draft, not dispatched.
RESULT-and-tracking=request-hash-unchanged
```

The probes above observe test artifacts; an actual agent performs no more work after successful finish, only stage/commit. Its commit contains the request, RESULT, tracking and journal together.

> `git -C /tmp/active-request-flow add main.prompt.md status/status.jsonl && GIT_AUTHOR_DATE='2025-01-02T00:00:00Z' GIT_COMMITTER_DATE='2025-01-02T00:00:00Z' git -C /tmp/active-request-flow -c user.name=Snapshot -c user.email=snapshot@example.invalid commit -qm '[main_UPD1] Implement original requirement and cancellation handling' && git -C /tmp/active-request-flow diff-tree --no-commit-id --name-only -r HEAD && test -z "$(git -C /tmp/active-request-flow status --porcelain --untracked-files=no)" && echo 'tracked-working-tree=clean'`
```
main.prompt.md
status/status.jsonl
tracked-working-tree=clean
```
