# Status target identity — duplicates, annotations, and fenced examples

Without an occurrence selector, a duplicated number is rejected before status persistence or helm-log mutation. Fenced examples do not participate in the canonical target list.

> `rm -rf /tmp/iterative-prompt-targeting && mkdir -p /tmp/iterative-prompt-targeting && cp /workspace/iterative-prompt/scripts/status/tests/case1/fixtures/status-targeting.prompt.md /tmp/iterative-prompt-targeting/main.prompt.md && cp /tmp/iterative-prompt-targeting/main.prompt.md /tmp/iterative-prompt-targeting/unchanged.md && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/iterative-prompt-targeting/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/iterative-prompt-targeting --start --helm-log /tmp/iterative-prompt-targeting/main.prompt.md --upd-id UPD37 2>&1; printf 'exit=%s\n' "$?"; cmp -s /tmp/iterative-prompt-targeting/main.prompt.md /tmp/iterative-prompt-targeting/unchanged.md && test ! -e /tmp/iterative-prompt-targeting/status/status.jsonl && echo 'No lifecycle side effects'`
```
status: ambiguous UPD37; use --upd-line from prompt-index
exit=2
No lifecycle side effects
```

The positive 1-based coordinate selects the actual annotated UPD rather than the old occurrence or the fenced example.

> `DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/iterative-prompt-targeting/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/iterative-prompt-targeting --start --helm-log /tmp/iterative-prompt-targeting/main.prompt.md --upd-id UPD37 --upd-line 16 > /tmp/iterative-prompt-targeting/start.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/iterative-prompt-targeting/start.json').read_text()); d['hash']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))"`
```
{
  "status": "start",
  "upd-id": "UPD37",
  "helm-name": "iterative-prompt-targeting_main",
  "autocommit": true,
  "trace": true,
  "hash": "<start-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": null,
  "helm-log": "/tmp/iterative-prompt-targeting/main.prompt.md",
  "upd-line": 16,
  "result-lines": null,
  "hooks": []
}
```

A stale or non-heading finish selector fails without altering either persisted start or helm-log.

> `cp /tmp/iterative-prompt-targeting/status/status.jsonl /tmp/iterative-prompt-targeting/start-only.jsonl && start_hash=$(python -c "import json; print(json.load(open('/tmp/iterative-prompt-targeting/start.json'))['hash'])") && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/iterative-prompt-targeting/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/iterative-prompt-targeting --finish --started-from "$start_hash" --upd-line 17 2>&1; printf 'exit=%s\n' "$?"; cmp -s /tmp/iterative-prompt-targeting/main.prompt.md /tmp/iterative-prompt-targeting/unchanged.md && cmp -s /tmp/iterative-prompt-targeting/status/status.jsonl /tmp/iterative-prompt-targeting/start-only.jsonl && echo 'No finish side effects'`
```
status: UPD37 is not a canonical heading at line 17
exit=2
No finish side effects
```

Ordinary finish recovers the recorded occurrence selector, preserves the historical block and annotation, and reports only the current RESULT coordinate before the future UPD.

> `start_hash=$(python -c "import json; print(json.load(open('/tmp/iterative-prompt-targeting/start.json'))['hash'])") && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/iterative-prompt-targeting/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/iterative-prompt-targeting --finish --started-from "$start_hash" > /tmp/iterative-prompt-targeting/finish.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/iterative-prompt-targeting/finish.json').read_text()); d['hash']='<finish-hash>'; d['started_from']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && sed -E 's/\(tracked: [^)]*\)/(tracked: <start-hash> : <finish-hash>)/g' /tmp/iterative-prompt-targeting/main.prompt.md`
```
{
  "status": "finish",
  "upd-id": "UPD37",
  "helm-name": "iterative-prompt-targeting_main",
  "autocommit": true,
  "trace": true,
  "hash": "<finish-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": "<start-hash>",
  "helm-log": "/tmp/iterative-prompt-targeting/main.prompt.md",
  "upd-line": 16,
  "result-lines": [
    20
  ],
  "hooks": []
}
# Lifecycle targeting fixture

'''markdown
## UPD37
### RESULT (UPD37)
'''

## UPD37 ~ARCHIVE~

Historical request.

### RESULT (UPD37)

Historical result.

## UPD37 ~DARK_FACTORY~ (tracked: <start-hash> : <finish-hash>)

Current audit request.

### RESULT (**NI5**)

Current audit result.

## UPD38

Future request.
```

## UPD37 ~ARCHIVE~

Historical request.

### RESULT (UPD37)

Historical result.

## UPD37 ~DARK_FACTORY~ (tracked: <start-hash> : <finish-hash>)

Current audit request.

### RESULT (**NI5**)

Current audit result.

## UPD38

Future request.
```
