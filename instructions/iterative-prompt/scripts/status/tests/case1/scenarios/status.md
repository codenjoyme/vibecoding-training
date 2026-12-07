# Iterative-prompt status — public lifecycle and telemetry

The public start command records a lifecycle start with a stable, isolated status directory; inline snapshot formatting replaces only volatile timestamp and hash values.

The no-operation CLI reports current resolved settings without creating a journal record.

> `mkdir -p /tmp/iterative-prompt-status-current && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=false ITERATIVE_PROMPT_STATUS_DIR=/tmp/iterative-prompt-status-current/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/iterative-prompt-status-current | python -c "import json,sys; d=json.load(sys.stdin); d['hash']='<current-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))"`
```
{
  "status": null,
  "upd-id": null,
  "helm-name": null,
  "autocommit": true,
  "trace": false,
  "hash": "<current-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": null,
  "helm-log": null,
  "upd-line": null,
  "result-lines": null,
  "hooks": []
}
```

> `rm -rf /tmp/iterative-prompt-status && mkdir -p /tmp/iterative-prompt-status && cp /workspace/iterative-prompt/scripts/status/tests/case1/fixtures/status.prompt.md /tmp/iterative-prompt-status/main.prompt.md && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/iterative-prompt-status/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/iterative-prompt-status --start --helm-log /tmp/iterative-prompt-status/main.prompt.md --upd-id UPD1 > /tmp/iterative-prompt-status/start.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/iterative-prompt-status/start.json').read_text()); d['hash']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))"`
```
{
  "status": "start",
  "upd-id": "UPD1",
  "helm-name": "iterative-prompt-status_main",
  "autocommit": true,
  "trace": true,
  "hash": "<start-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": null,
  "helm-log": "/tmp/iterative-prompt-status/main.prompt.md",
  "upd-line": 1,
  "result-lines": null,
  "hooks": []
}
```

The agent writes its result through prompt-write, then status finish uses the recorded start hash, tracks the UPD heading, and reports the real RESULT coordinate.

> `printf 'Status lifecycle complete.' | python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/iterative-prompt-status/main.prompt.md --upd 1 && start_hash=$(python -c "import json; print(json.load(open('/tmp/iterative-prompt-status/start.json'))['hash'])") && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/iterative-prompt-status/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/iterative-prompt-status --finish --started-from "$start_hash" > /tmp/iterative-prompt-status/finish.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/iterative-prompt-status/finish.json').read_text()); d['hash']='<finish-hash>'; d['started_from']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && sed -E 's/\(tracked: [^)]*\)/(tracked: <start-hash> : <finish-hash>)/g' /tmp/iterative-prompt-status/main.prompt.md`
```
{
  "action": "result",
  "upd": 1,
  "upd_line": 1,
  "revision": "d3f42fa117366546f6e9fa42fc31608408e82d4769f0e84632d67b656505cf38"
}
{
  "status": "finish",
  "upd-id": "UPD1",
  "helm-name": "iterative-prompt-status_main",
  "autocommit": true,
  "trace": true,
  "hash": "<finish-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": "<start-hash>",
  "helm-log": "/tmp/iterative-prompt-status/main.prompt.md",
  "upd-line": 1,
  "result-lines": [
    5
  ],
  "hooks": []
}
## UPD1 (tracked: <start-hash> : <finish-hash>)

Status lifecycle snapshot request.

### RESULT (UPD1) [complete]

Status lifecycle complete.

```

The persisted JSONL telemetry contains the normalized start and finish records in lifecycle order.

> `python -c "import json,pathlib; rows=[json.loads(line) for line in pathlib.Path('/tmp/iterative-prompt-status/status/status.jsonl').read_text().splitlines()]; [(row.update(hash='<start-hash>' if row['status']=='start' else '<finish-hash>',timestamp='<utc-timestamp>'), row.update(started_from='<start-hash>') if row['status']=='finish' else None) for row in rows]; print(json.dumps(rows,ensure_ascii=False,indent=2))"`
```
[
  {
    "status": "start",
    "upd-id": "UPD1",
    "helm-name": "iterative-prompt-status_main",
    "autocommit": true,
    "trace": true,
    "hash": "<start-hash>",
    "timestamp": "<utc-timestamp>",
    "git": {
      "last_commits": [],
      "paths": []
    },
    "started_from": null,
    "helm-log": "/tmp/iterative-prompt-status/main.prompt.md",
    "upd-line": 1,
    "result-lines": null,
    "hooks": []
  },
  {
    "status": "finish",
    "upd-id": "UPD1",
    "helm-name": "iterative-prompt-status_main",
    "autocommit": true,
    "trace": true,
    "hash": "<finish-hash>",
    "timestamp": "<utc-timestamp>",
    "git": {
      "last_commits": [],
      "paths": []
    },
    "started_from": "<start-hash>",
    "helm-log": "/tmp/iterative-prompt-status/main.prompt.md",
    "upd-line": 1,
    "result-lines": [
      5
    ],
    "hooks": []
  }
]
```

The explicit migration CLI canonicalizes an old compact journal and reports its record count.

> `mkdir -p /tmp/iterative-prompt-status-migrate && printf '{"status":"start","hash":"old-start","helm-log":"/tmp/iterative-prompt-status-migrate/main.prompt.md","git":{"paths":[],"last_commits":[]}}\n{"status":"finish","hash":"old-finish","started_from":"old-start","timestamp":"old-time","helm-log":"/tmp/iterative-prompt-status-migrate/main.prompt.md","git":{"paths":[],"last_commits":[]}}\n' > /tmp/iterative-prompt-status-migrate/status.jsonl && ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/iterative-prompt-status-migrate python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/iterative-prompt-status-migrate --migrate && python -c "import json; rows=[json.loads(line) for line in open('/tmp/iterative-prompt-status-migrate/status.jsonl')]; print(json.dumps([[r['status'],r['hash'],r.get('timestamp'),r['helm-name']] for r in rows]))"`
```
{
  "status": "migrate",
  "upd-id": null,
  "helm-name": null,
  "records": 2
}
[["start", "old-start", null, "iterative-prompt-status-migrate_main"], ["finish", "old-finish", "old-time", "iterative-prompt-status-migrate_main"]]
```
