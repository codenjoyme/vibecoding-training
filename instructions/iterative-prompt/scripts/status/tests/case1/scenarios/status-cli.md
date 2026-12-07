# Status — direct CLI contracts

Every lifecycle mutation below invokes `status/scripts/tool.py`; inline Python only normalizes volatile output, creates fixtures, and probes API-only environment-file resolution.

## Namespace imports and configuration resolution

The status module imports through an implicit namespace package and leaves the process environment unchanged.

> `PYTHONPATH=/workspace/iterative-prompt/scripts python -c 'import os; before=dict(os.environ); import status.scripts.tool as status; print("namespace-import:", status.__name__); print("environment-unchanged:", before == dict(os.environ))'`
```
namespace-import: status.scripts.tool
environment-unchanged: True
```

The API-only `.env` resolver stops at the first file, strips paired quotes, respects process values, and resolves relative status directories from the launch workspace.

> `PYTHONPATH=/workspace/iterative-prompt/scripts python -c 'import json; from pathlib import Path; import status.scripts.tool as s; root=Path("/tmp/status-settings-fixture"); skill=root/"skill"; script=skill/"scripts/status/tool.py"; script.parent.mkdir(parents=True,exist_ok=True); script.touch(); (skill/".env").write_text("ITERATIVE_PROMPT_AUTOCOMMIT="+chr(39)+"false"+chr(39)+chr(10)+"ITERATIVE_PROMPT_TRACE=false"+chr(10)+"ITERATIVE_PROMPT_STATUS_DIR=local"+chr(10)); (root/".env").write_text("ITERATIVE_PROMPT_AUTOCOMMIT=true"+chr(10)+"ITERATIVE_PROMPT_TRACE=true"+chr(10)+"ITERATIVE_PROMPT_STATUS_DIR=parent"+chr(10)); s.__file__=str(script); settings=s.resolve_settings(root,environ={}); override=s.resolve_settings(root,environ={"ITERATIVE_PROMPT_AUTOCOMMIT":"yes"}); directory=s.resolve_status_dir(root,environ={}); (skill/".env").write_text("OTHER=value"+chr(10)); stopped=s.resolve_settings(root,environ={}); fallback=s.resolve_status_dir(root,environ={}); print("file-settings=",json.dumps(settings,sort_keys=True)); print("process-override=",json.dumps(override,sort_keys=True)); print("relative-dir=",directory.relative_to(root).as_posix()); print("first-file-stops=",json.dumps(stopped,sort_keys=True)); print("fallback-dir=",fallback.relative_to(root).as_posix())'`
```
file-settings= {"ITERATIVE_PROMPT_AUTOCOMMIT": false, "ITERATIVE_PROMPT_TRACE": false}
process-override= {"ITERATIVE_PROMPT_AUTOCOMMIT": true, "ITERATIVE_PROMPT_TRACE": false}
relative-dir= local
first-file-stops= {"ITERATIVE_PROMPT_AUTOCOMMIT": true, "ITERATIVE_PROMPT_TRACE": true}
fallback-dir= .telemetry/iterative_prompt
```

The public current-status CLI validates process boolean spellings and uses the supplied launch workspace.

> `mkdir -p /tmp/status-cli-settings && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=invalid ITERATIVE_PROMPT_TRACE=off ITERATIVE_PROMPT_STATUS_DIR=local python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-settings | python -c "import json,sys; d=json.load(sys.stdin); d['hash']='<current-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))"`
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

## Nested Git and status migration

Start discovers nested repositories from the selected helm-log location, inner first, with paths aligned to the commit list.

> `rm -rf /tmp/status-cli-git && mkdir -p /tmp/status-cli-git/project && git -C /tmp/status-cli-git/project init -q && printf 'outer\n' > /tmp/status-cli-git/project/outer.txt && git -C /tmp/status-cli-git/project add outer.txt && GIT_AUTHOR_DATE='2025-01-01T00:00:00Z' GIT_COMMITTER_DATE='2025-01-01T00:00:00Z' git -C /tmp/status-cli-git/project -c user.name=Snapshot -c user.email=snapshot@example.invalid commit -qm 'outer fixture' && mkdir -p /tmp/status-cli-git/project/nested/work && git -C /tmp/status-cli-git/project/nested init -q && printf 'inner\n' > /tmp/status-cli-git/project/nested/inner.txt && git -C /tmp/status-cli-git/project/nested add inner.txt && GIT_AUTHOR_DATE='2025-01-02T00:00:00Z' GIT_COMMITTER_DATE='2025-01-02T00:00:00Z' git -C /tmp/status-cli-git/project/nested -c user.name=Snapshot -c user.email=snapshot@example.invalid commit -qm 'inner fixture' && printf '## UPD9\nNested repository status.\n' > /tmp/status-cli-git/project/nested/work/main.prompt.md && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-git/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-git/project/nested --start --helm-log /tmp/status-cli-git/project/nested/work/main.prompt.md --upd-id UPD9 | python -c "import json,sys; d=json.load(sys.stdin); d['hash']='<start-hash>'; d['timestamp']='<utc-timestamp>'; d['git']['last_commits']=['<git-head>' if value else '' for value in d['git']['last_commits']]; print(json.dumps(d,ensure_ascii=False,indent=2))"`
```
{
  "status": "start",
  "upd-id": "UPD9",
  "helm-name": "main",
  "autocommit": true,
  "trace": true,
  "hash": "<start-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [
      "<git-head>",
      "<git-head>"
    ],
    "paths": [
      "/tmp/status-cli-git/project/nested",
      "/tmp/status-cli-git/project"
    ]
  },
  "started_from": null,
  "helm-log": "/tmp/status-cli-git/project/nested/work/main.prompt.md",
  "upd-line": 1,
  "result-lines": null,
  "hooks": []
}
```

Migration ignores malformed/non-object lines, preserves historical hash/timestamp values, canonicalizes field order, and restores a strict-subset finish Git snapshot from its paired start.

> `mkdir -p /tmp/status-cli-migration && printf '{"status":"start","hash":"start-old","timestamp":"start-time","helm-log":"/tmp/status-cli-migration/main.prompt.md","ingress":{"action":"create","process":true},"git":{"paths":["/tmp/status-cli-migration/nested","/tmp/status-cli-migration"],"last_commits":["inner","outer"]}}\n{"status":"finish","hash":"finish-old","started_from":"start-old","timestamp":"finish-time","helm-log":"/tmp/status-cli-migration/main.prompt.md","git":{"paths":["/tmp/status-cli-migration"],"last_commits":["outer"]}}\nnot-json\n[]\n' > /tmp/status-cli-migration/status.jsonl && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-migration python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-migration --migrate && python -c 'import json; from pathlib import Path; rows=[json.loads(line) for line in Path("/tmp/status-cli-migration/status.jsonl").read_text().splitlines()]; print("records=",len(rows)); print("preserved=",rows[0]["hash"],rows[0]["timestamp"],rows[1]["hash"],rows[1]["timestamp"]); print("strict-subset-restored=",rows[1]["git"]==rows[0]["git"]); print("ingress-preserved=",rows[0]["ingress"]); print("canonical-fields=",list(rows[0])[:3],rows[0]["helm-name"])'`
```
{
  "status": "migrate",
  "upd-id": null,
  "helm-name": null,
  "records": 2
}
records= 2
preserved= start-old start-time finish-old finish-time
strict-subset-restored= True
ingress-preserved= {'action': 'create', 'process': True}
canonical-fields= ['status', 'upd-id', 'helm-name'] status-cli-migration_main
```

## Relocation, multiple RESULTs, and explicit legacy correction

Finish can follow a relocated log, report every RESULT coordinate before the next UPD, and preserve tracking pairs across repeated lifecycle cycles.

> `rm -rf /tmp/status-cli-relocation && mkdir -p /tmp/status-cli-relocation/work && printf '## UPD7\nWork.\n## UPD8\nFuture.\n' > /tmp/status-cli-relocation/work/main.prompt.md && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-relocation/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-relocation --start --helm-log /tmp/status-cli-relocation/work/main.prompt.md --upd-id UPD7 > /tmp/status-cli-relocation/start1.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/status-cli-relocation/start1.json').read_text()); d['hash']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && mv /tmp/status-cli-relocation/work/main.prompt.md /tmp/status-cli-relocation/work/relocated.prompt.md && printf 'First section.' | python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/status-cli-relocation/work/relocated.prompt.md --upd 7 --state in-progress && printf 'Second section.' | python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/status-cli-relocation/work/relocated.prompt.md --upd 7 --state complete && start_hash=$(python -c "import json; print(json.load(open('/tmp/status-cli-relocation/start1.json'))['hash'])") && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-relocation/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-relocation --finish --started-from "$start_hash" --helm-log /tmp/status-cli-relocation/work/relocated.prompt.md > /tmp/status-cli-relocation/finish1.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/status-cli-relocation/finish1.json').read_text()); d['hash']='<finish-hash>'; d['started_from']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))"`
```
{
  "status": "start",
  "upd-id": "UPD7",
  "helm-name": "status-cli-relocation_main",
  "autocommit": true,
  "trace": true,
  "hash": "<start-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": null,
  "helm-log": "/tmp/status-cli-relocation/work/main.prompt.md",
  "upd-line": 1,
  "result-lines": null,
  "hooks": []
}
{
  "action": "result",
  "upd": 7,
  "upd_line": 1,
  "revision": "2ef1e9b2072c109a5433574cfe65998f81a4621463427257d05b010e9f71d447"
}
{
  "action": "result",
  "upd": 7,
  "upd_line": 1,
  "revision": "a93d810c98ab5afb0e69c269a36f58c1e0106af22572ec9ec496a09690cc3e8c"
}
{
  "status": "finish",
  "upd-id": "UPD7",
  "helm-name": "status-cli-relocation_relocated",
  "autocommit": true,
  "trace": true,
  "hash": "<finish-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": "<start-hash>",
  "helm-log": "/tmp/status-cli-relocation/work/relocated.prompt.md",
  "upd-line": 1,
  "result-lines": [
    4,
    8
  ],
  "hooks": []
}
```

A second lifecycle appends a new pair without replacing the original tracking pair or losing the earlier RESULT coordinates.

> `DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-relocation/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-relocation --start --helm-log /tmp/status-cli-relocation/work/relocated.prompt.md --upd-id UPD7 > /tmp/status-cli-relocation/start2.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/status-cli-relocation/start2.json').read_text()); d['hash']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && printf 'Third section.' | python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/status-cli-relocation/work/relocated.prompt.md --upd 7 --state complete > /tmp/status-cli-relocation/third.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/status-cli-relocation/third.json').read_text()); d['revision']='<revision>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && start_hash=$(python -c "import json; print(json.load(open('/tmp/status-cli-relocation/start2.json'))['hash'])") && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-relocation/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-relocation --finish --started-from "$start_hash" > /tmp/status-cli-relocation/finish2.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/status-cli-relocation/finish2.json').read_text()); d['hash']='<finish-hash>'; d['started_from']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2)); text=pathlib.Path('/tmp/status-cli-relocation/work/relocated.prompt.md').read_text(); print('tracking-pairs=',text.splitlines()[0].count('(tracked:'))" && sed -E 's/\(tracked: [^)]*\)/(tracked: <start-hash> : <finish-hash>)/g' /tmp/status-cli-relocation/work/relocated.prompt.md`
```
{
  "status": "start",
  "upd-id": "UPD7",
  "helm-name": "status-cli-relocation_relocated",
  "autocommit": true,
  "trace": true,
  "hash": "<start-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": null,
  "helm-log": "/tmp/status-cli-relocation/work/relocated.prompt.md",
  "upd-line": 1,
  "result-lines": null,
  "hooks": []
}
{
  "action": "result",
  "upd": 7,
  "upd_line": 1,
  "revision": "<revision>"
}
{
  "status": "finish",
  "upd-id": "UPD7",
  "helm-name": "status-cli-relocation_relocated",
  "autocommit": true,
  "trace": true,
  "hash": "<finish-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": "<start-hash>",
  "helm-log": "/tmp/status-cli-relocation/work/relocated.prompt.md",
  "upd-line": 1,
  "result-lines": [
    4,
    8,
    12
  ],
  "hooks": []
}
tracking-pairs= 2
## UPD7 (tracked: <start-hash> : <finish-hash>), (tracked: <start-hash> : <finish-hash>)
Work.

### RESULT (UPD7) [in-progress]

First section.

### RESULT (UPD7) [complete]

Second section.

### RESULT (UPD7) [complete]

Third section.

## UPD8
Future.
```

An explicit finish coordinate can correct a legacy start aimed at the first duplicate without rewriting that start record.

> `rm -rf /tmp/status-cli-legacy && mkdir -p /tmp/status-cli-legacy && printf '## UPD37 ~ARCHIVE~\nHistorical.\n### RESULT\nOld.\n## UPD37 ~CURRENT~\nCurrent.\n### RESULT\nCurrent result.\n' > /tmp/status-cli-legacy/main.prompt.md && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-legacy/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-legacy --start --helm-log /tmp/status-cli-legacy/main.prompt.md --upd-id UPD37 --upd-line 1 > /tmp/status-cli-legacy/start.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/status-cli-legacy/start.json').read_text()); d['hash']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && start_hash=$(python -c "import json; print(json.load(open('/tmp/status-cli-legacy/start.json'))['hash'])") && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-legacy/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-legacy --finish --started-from "$start_hash" --upd-line 5 > /tmp/status-cli-legacy/finish.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/status-cli-legacy/finish.json').read_text()); d['hash']='<finish-hash>'; d['started_from']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && sed -E 's/\(tracked: [^)]*\)/(tracked: <start-hash> : <finish-hash>)/g' /tmp/status-cli-legacy/main.prompt.md`
```
{
  "status": "start",
  "upd-id": "UPD37",
  "helm-name": "status-cli-legacy_main",
  "autocommit": true,
  "trace": true,
  "hash": "<start-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": null,
  "helm-log": "/tmp/status-cli-legacy/main.prompt.md",
  "upd-line": 1,
  "result-lines": null,
  "hooks": []
}
{
  "status": "finish",
  "upd-id": "UPD37",
  "helm-name": "status-cli-legacy_main",
  "autocommit": true,
  "trace": true,
  "hash": "<finish-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": "<start-hash>",
  "helm-log": "/tmp/status-cli-legacy/main.prompt.md",
  "upd-line": 5,
  "result-lines": [
    7
  ],
  "hooks": []
}
## UPD37 ~ARCHIVE~
Historical.
### RESULT
Old.
## UPD37 ~CURRENT~ (tracked: <start-hash> : <finish-hash>)
Current.
### RESULT
Current result.
```

## Trace-disable and hooks

Trace-disabled start/finish remains visible in stdout but writes neither status JSONL nor heading tracking.

> `rm -rf /tmp/status-cli-trace-off && mkdir -p /tmp/status-cli-trace-off && printf '## UPD1\nTrace-off request.\n' > /tmp/status-cli-trace-off/main.prompt.md && cp /tmp/status-cli-trace-off/main.prompt.md /tmp/status-cli-trace-off/original.md && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=false ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-trace-off/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-trace-off --start --helm-log /tmp/status-cli-trace-off/main.prompt.md --upd-id UPD1 > /tmp/status-cli-trace-off/start.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/status-cli-trace-off/start.json').read_text()); d['hash']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && start_hash=$(python -c "import json; print(json.load(open('/tmp/status-cli-trace-off/start.json'))['hash'])") && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=false ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-trace-off/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-trace-off --finish --started-from "$start_hash" > /tmp/status-cli-trace-off/finish.json && python -c "import json,pathlib; d=json.loads(pathlib.Path('/tmp/status-cli-trace-off/finish.json').read_text()); d['hash']='<finish-hash>'; d['started_from']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2))" && cmp -s /tmp/status-cli-trace-off/main.prompt.md /tmp/status-cli-trace-off/original.md && test ! -e /tmp/status-cli-trace-off/status/status.jsonl && echo 'side-effects=none'`
```
{
  "status": "start",
  "upd-id": "UPD1",
  "helm-name": "status-cli-trace-off_main",
  "autocommit": true,
  "trace": false,
  "hash": "<start-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": null,
  "helm-log": "/tmp/status-cli-trace-off/main.prompt.md",
  "upd-line": 1,
  "result-lines": null,
  "hooks": []
}
{
  "status": "finish",
  "upd-id": null,
  "helm-name": null,
  "autocommit": true,
  "trace": false,
  "hash": "<finish-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": "<start-hash>",
  "helm-log": null,
  "upd-line": null,
  "result-lines": null,
  "hooks": []
}
side-effects=none
```

The real hook CLI flow captures registration paths and correlations, then recalculates RESULT coordinates after the finish hook inserts request text.

> `python -c 'import json; from pathlib import Path; root=Path("/tmp/status-cli-hooks"); import shutil; shutil.rmtree(root,ignore_errors=True); (root/".dark-factory/config/hooks/iterative-prompt").mkdir(parents=True); (root/"main.prompt.md").write_text("## UPD1\n\nRequest marker.\n",encoding="utf-8"); hook="""import json,sys\nfrom pathlib import Path\ne=json.load(sys.stdin)\nPath(\"envelope-\"+e[\"phase\"]+\".json\").write_text(json.dumps(e,ensure_ascii=False))\nif e[\"phase\"] == \"finish\":\n p=Path(e[\"payload\"][\"helm-log\"])\n p.write_text(p.read_text(encoding=\"utf-8\").replace(\"Request marker.\", \"Request marker.\\n### Hook side effect\"), encoding=\"utf-8\")\nprint(e[\"phase\"] + \" \" + e[\"schema\"])\n"""; (root/"hook.py").write_text(hook,encoding="utf-8"); config={"version":1,"brick":"iterative-prompt","hooks":[{"id":"snapshot","path":"hook.py","phases":["start","finish"]}]}; (root/".dark-factory/config/hooks/iterative-prompt/config.json").write_text(json.dumps(config),encoding="utf-8")' && DARK_FACTORY_HOOKS=true ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-hooks/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-hooks --start --helm-log /tmp/status-cli-hooks/main.prompt.md --upd-id UPD1 > /tmp/status-cli-hooks/start.json && python -c "import json,pathlib; t=pathlib.Path('/tmp/status-cli-hooks/start.json').read_text(); d,n=json.JSONDecoder().raw_decode(t); d['hash']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2)); print('hook-stdout=',t[n:].strip().splitlines()[-1])"`
```
{
  "status": "start",
  "upd-id": "UPD1",
  "helm-name": "status-cli-hooks_main",
  "autocommit": true,
  "trace": true,
  "hash": "<start-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": null,
  "helm-log": "/tmp/status-cli-hooks/main.prompt.md",
  "upd-line": 1,
  "result-lines": null,
  "hooks": [
    "/tmp/status-cli-hooks/hook.py"
  ]
}
hook-stdout= start iterative-prompt/start@1
```

> `printf 'Original result.' | python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/status-cli-hooks/main.prompt.md --upd 1 && start_hash=$(python -c "import json,pathlib; t=pathlib.Path('/tmp/status-cli-hooks/start.json').read_text(); print(json.JSONDecoder().raw_decode(t)[0]['hash'])") && DARK_FACTORY_HOOKS=true ITERATIVE_PROMPT_AUTOCOMMIT=true ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-cli-hooks/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-cli-hooks --finish --started-from "$start_hash" > /tmp/status-cli-hooks/finish.json && python -c "import json,pathlib; t=pathlib.Path('/tmp/status-cli-hooks/finish.json').read_text(); d,n=json.JSONDecoder().raw_decode(t); d['hash']='<finish-hash>'; d['started_from']='<start-hash>'; d['timestamp']='<utc-timestamp>'; print(json.dumps(d,ensure_ascii=False,indent=2)); print('hook-stdout=',t[n:].strip().splitlines()[-1]); a=json.loads(pathlib.Path('/tmp/status-cli-hooks/envelope-start.json').read_text()); b=json.loads(pathlib.Path('/tmp/status-cli-hooks/envelope-finish.json').read_text()); start=json.JSONDecoder().raw_decode(pathlib.Path('/tmp/status-cli-hooks/start.json').read_text())[0]; print('hook-correlation=',[a['correlation_id']==start['hash'],a['causation_id'] is None,b['correlation_id']==start['hash'],b['causation_id']==start['hash']])" && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/status-cli-hooks/main.prompt.md --full | sed -E 's/\(tracked: [^)]*\)/(tracked: <start-hash> : <finish-hash>)/g'`
```
{
  "action": "result",
  "upd": 1,
  "upd_line": 1,
  "revision": "00036b7902834eecbfa057bce555c2a5e78d92bd55c0e207441d69a04d9d2e34"
}
{
  "status": "finish",
  "upd-id": "UPD1",
  "helm-name": "status-cli-hooks_main",
  "autocommit": true,
  "trace": true,
  "hash": "<finish-hash>",
  "timestamp": "<utc-timestamp>",
  "git": {
    "last_commits": [],
    "paths": []
  },
  "started_from": "<start-hash>",
  "helm-log": "/tmp/status-cli-hooks/main.prompt.md",
  "upd-line": 1,
  "result-lines": [
    6
  ],
  "hooks": [
    "/tmp/status-cli-hooks/hook.py"
  ]
}
hook-stdout= finish iterative-prompt/finish@1
hook-correlation= [True, True, True, True]
## UPD1 (tracked: <start-hash> : <finish-hash>)

Request marker.
### Hook side effect

### RESULT (UPD1) [complete]

Original result.
```
