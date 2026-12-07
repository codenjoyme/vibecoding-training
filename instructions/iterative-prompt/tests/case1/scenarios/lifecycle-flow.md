# Iterative-prompt — complete lifecycle integration

This scenario runs real chat ingress through status, canonical reading, writer-owned RESULT insertion, finish tracking, and normalized journal output.

## 1. Create an isolated helm-log

> `rm -rf /tmp/iterative-prompt-full-flow /tmp/iterative-prompt-full-flow-start.json /tmp/iterative-prompt-full-flow-finish.json && mkdir -p /tmp/iterative-prompt-full-flow && printf '## UPD1\n\nComplete lifecycle request.\n' > /tmp/iterative-prompt-full-flow/main.prompt.md && git -C /tmp/iterative-prompt-full-flow init -q && git -C /tmp/iterative-prompt-full-flow add main.prompt.md && GIT_AUTHOR_DATE='2025-01-01T00:00:00Z' GIT_COMMITTER_DATE='2025-01-01T00:00:00Z' git -C /tmp/iterative-prompt-full-flow -c user.name=Snapshot -c user.email=snapshot@example.invalid commit -qm 'snapshot base'`
```
```

## 2. Route chat ingress, start status, and read the selected request

> `DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/iterative-prompt-full-flow/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/iterative-prompt-full-flow --start --helm-log /tmp/iterative-prompt-full-flow/main.prompt.md --message 'New task through chat ingress.' > /tmp/iterative-prompt-full-flow-start.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/iterative-prompt-full-flow-start.json').read_text()); d['hash']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/iterative-prompt-full-flow/main.prompt.md --upd 2 --upd-line 5 --content`
```
{
  "status": "start",
  "upd-id": "UPD2",
  "helm-name": "main",
  "autocommit": true,
  "trace": true,
  "hash": "<start-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [
      "a7d3320"
    ],
    "paths": [
      "/tmp/iterative-prompt-full-flow"
    ]
  },
  "started_from": null,
  "helm-log": "/tmp/iterative-prompt-full-flow/main.prompt.md",
  "upd-line": 5,
  "result-lines": null,
  "ingress": {
    "action": "create",
    "upd": 2,
    "upd_line": 5,
    "process": true,
    "revision": "c5e2e5b340f547546b7b0a8735be4758ee38408413cde7807ab552bfdf2040ba",
    "references": []
  },
  "hooks": []
}
## UPD2

New task through chat ingress.
```

## 3. Insert RESULT with the shared writer

> `printf 'Complete lifecycle result.' | python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/iterative-prompt-full-flow/main.prompt.md --upd 2`
```
{
  "action": "result",
  "upd": 2,
  "upd_line": 5,
  "revision": "cc809db96b66ee985696e422eeb687a506abf1e1705d7521dd0f734b305fe0cc"
}
```

## 4. Finish, verify cumulative tracking, and read the final block

> `start_hash=$(python -c "import json; print(json.load(open('/tmp/iterative-prompt-full-flow-start.json'))['hash'])") && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/iterative-prompt-full-flow/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/iterative-prompt-full-flow --finish --started-from "$start_hash" > /tmp/iterative-prompt-full-flow-finish.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/iterative-prompt-full-flow-finish.json').read_text()); d['hash']='<finish-hash>'; d['started_from']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && sed -E 's/\(tracked: [^)]*\)/(tracked: <start-hash> : <finish-hash>)/g' /tmp/iterative-prompt-full-flow/main.prompt.md && python -c "import json,pathlib; rows=[json.loads(line) for line in pathlib.Path('/tmp/iterative-prompt-full-flow/status/status.jsonl').read_text().splitlines()]; [(row.update(hash='<start-hash>' if row['status']=='start' else '<finish-hash>',timestamp='<utc-timestamp>'), row.update(started_from='<start-hash>') if row['status']=='finish' else None) for row in rows]; print(json.dumps(rows,ensure_ascii=False,indent=2))" && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/iterative-prompt-full-flow/main.prompt.md --last 1 --preview 0`
```
{
  "status": "finish",
  "upd-id": "UPD2",
  "helm-name": "main",
  "autocommit": true,
  "trace": true,
  "hash": "<finish-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [
      "a7d3320"
    ],
    "paths": [
      "/tmp/iterative-prompt-full-flow"
    ]
  },
  "started_from": "<start-hash>",
  "helm-log": "/tmp/iterative-prompt-full-flow/main.prompt.md",
  "upd-line": 5,
  "result-lines": [
    9
  ],
  "hooks": []
}
## UPD1

Complete lifecycle request.

## UPD2 (tracked: <start-hash> : <finish-hash>)

New task through chat ingress.

### RESULT (UPD2) [complete]

Complete lifecycle result.

[
  {
    "status": "start",
    "upd-id": "UPD2",
    "helm-name": "main",
    "autocommit": true,
    "trace": true,
    "hash": "<start-hash>",
    "timestamp": "<utc-timestamp>",
    "git": {
      "last_commits": [
        "a7d3320"
      ],
      "paths": [
        "/tmp/iterative-prompt-full-flow"
      ]
    },
    "started_from": null,
    "helm-log": "/tmp/iterative-prompt-full-flow/main.prompt.md",
    "upd-line": 5,
    "result-lines": null,
    "ingress": {
      "action": "create",
      "upd": 2,
      "upd_line": 5,
      "process": true,
      "revision": "c5e2e5b340f547546b7b0a8735be4758ee38408413cde7807ab552bfdf2040ba",
      "references": []
    },
    "hooks": []
  },
  {
    "status": "finish",
    "upd-id": "UPD2",
    "helm-name": "main",
    "autocommit": true,
    "trace": true,
    "hash": "<finish-hash>",
    "timestamp": "<utc-timestamp>",
    "git": {
      "last_commits": [
        "a7d3320"
      ],
      "paths": [
        "/tmp/iterative-prompt-full-flow"
      ]
    },
    "started_from": "<start-hash>",
    "helm-log": "/tmp/iterative-prompt-full-flow/main.prompt.md",
    "upd-line": 5,
    "result-lines": [
      9
    ],
    "hooks": []
  }
]
File: /tmp/iterative-prompt-full-flow/main.prompt.md (2 total UPD blocks, showing 1)
UPD blocks:
  - UPD2 (lines 5-12) [done] —
    + RESULT (lines 9-12)
```

The calling agent's final operation commits both the helm-log and lifecycle journal; the temporary repository is clean afterward.

> `git -C /tmp/iterative-prompt-full-flow add main.prompt.md status/status.jsonl && GIT_AUTHOR_DATE='2025-01-02T00:00:00Z' GIT_COMMITTER_DATE='2025-01-02T00:00:00Z' git -C /tmp/iterative-prompt-full-flow -c user.name=Snapshot -c user.email=snapshot@example.invalid commit -qm 'snapshot completed lifecycle' && echo 'commit=complete' && git -C /tmp/iterative-prompt-full-flow diff-tree --no-commit-id --name-only -r HEAD && test -z "$(git -C /tmp/iterative-prompt-full-flow status --porcelain)" && echo 'working-tree=clean'`
```
commit=complete
main.prompt.md
status/status.jsonl
working-tree=clean
```
