# Guarded finish — acknowledged request content is a precondition

The guard is optional for legacy API callers, but required by the active agent workflow. A stale request must not become a successful finish just because its RESULT already exists. No test claims that file checks lock editors or Git.

## Trace-disabled guard still requires and validates an exact occurrence

> `rm -rf /tmp/status-request-guard && mkdir -p /tmp/status-request-guard && printf '## UPD1\nFirst.\n## UPD1 ~SECOND~\nSecond.\n' > /tmp/status-request-guard/duplicates.prompt.md && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/status-request-guard/duplicates.prompt.md --upd 1 --upd-line 3 --hash-only > /tmp/status-request-guard/ack.hash && cp /tmp/status-request-guard/duplicates.prompt.md /tmp/status-request-guard/unchanged.prompt.md && expected=$(cat /tmp/status-request-guard/ack.hash) && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_TRACE=false python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-request-guard --finish --started-from no-persisted-start --helm-log /tmp/status-request-guard/duplicates.prompt.md --upd-id UPD1 --upd-line 3 --request-hash "$expected" > /tmp/status-request-guard/disabled.json && python -c 'import json; from pathlib import Path; d=json.loads(Path("/tmp/status-request-guard/disabled.json").read_text()); print({"status":d["status"],"trace":d["trace"],"helm-log":d["helm-log"],"upd-id":d["upd-id"]})' && cmp -s /tmp/status-request-guard/duplicates.prompt.md /tmp/status-request-guard/unchanged.prompt.md && echo 'trace-disabled-source=unchanged'`
```
{'status': 'finish', 'trace': False, 'helm-log': None, 'upd-id': None}
trace-disabled-source=unchanged
```

Malformed/stale values, missing target context, duplicates and an explicitly wrong heading all fail without writing a journal or tracking. The guard is rejected on non-finish operations.

> `expected=$(cat /tmp/status-request-guard/ack.hash); export DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_TRACE=false ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-request-guard/no-journal; python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-request-guard --finish --started-from absent --request-hash "$expected" 2>&1; printf 'context-exit=%s\n' "$?"; for options in '--request-hash bad --upd-line 3' '--request-hash 0000000000000000000000000000000000000000000000000000000000000000 --upd-line 3' "--request-hash $expected" "--request-hash $expected --upd-line 2"; do python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-request-guard --finish --started-from absent --helm-log /tmp/status-request-guard/duplicates.prompt.md --upd-id UPD1 $options 2>&1; printf 'exit=%s\n' "$?"; done; python /workspace/iterative-prompt/scripts/status/scripts/tool.py --request-hash "$expected" 2>&1 | grep 'error:'; printf 'operation-exit=%s\n' "${PIPESTATUS[0]}"; cmp -s /tmp/status-request-guard/duplicates.prompt.md /tmp/status-request-guard/unchanged.prompt.md && test ! -e /tmp/status-request-guard/no-journal/status.jsonl && echo 'all-rejections=non-mutating'`
```
status: guarded finish with trace disabled requires --helm-log and --upd-id
context-exit=2
status: request-hash must be a 64-character lowercase SHA256 digest
exit=2
status: request changed; reload the selected UPD through index and process amendments before finishing
exit=2
status: UPD1: expected one canonical target, found 2; use --upd-line
exit=2
status: UPD1: expected one canonical target, found 0; use --upd-line
exit=2
tool.py: error: --request-hash is only valid with --finish
operation-exit=2
all-rejections=non-mutating
```

## Traced finish restores the target and supports explicit relocation

> `printf '## UPD7\n\nRelocated request.\n' > /tmp/status-request-guard/source.prompt.md && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-request-guard/journal python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-request-guard --start --helm-log /tmp/status-request-guard/source.prompt.md --upd-id UPD7 > /tmp/status-request-guard/start.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/status-request-guard/source.prompt.md --upd 7 --hash-only > /tmp/status-request-guard/relocated.hash && mv /tmp/status-request-guard/source.prompt.md /tmp/status-request-guard/relocated.prompt.md && python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/status-request-guard/relocated.prompt.md --upd 7 --text 'Relocation checked.' > /tmp/status-request-guard/write.json && start=$(python -c 'import json; print(json.load(open("/tmp/status-request-guard/start.json"))["hash"])') && expected=$(cat /tmp/status-request-guard/relocated.hash) && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-request-guard/journal python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-request-guard --finish --started-from "$start" --helm-log /tmp/status-request-guard/relocated.prompt.md --upd-line 1 --request-hash "$expected" > /tmp/status-request-guard/finish.json && python -c 'import json; from pathlib import Path; p=Path("/tmp/status-request-guard"); s=json.loads((p/"start.json").read_text()); f=json.loads((p/"finish.json").read_text()); print({"status":f["status"],"upd-id":f["upd-id"],"upd-line":f["upd-line"],"result-lines":f["result-lines"],"paired":s["hash"]==f["started_from"],"relocated":f["helm-log"]==str(p/"relocated.prompt.md")})'`
```
{'status': 'finish', 'upd-id': 'UPD7', 'upd-line': 1, 'result-lines': [5], 'paired': True, 'relocated': True}
```

## A real finish hook may change the request, but cannot acknowledge it

The hook is a test fixture invoking the canonical writer API. Side effects are deliberately not rolled back; the post-hook guard prevents a successful finish record and a caller must reread/reprocess before retrying.

> `python -c 'import json; from pathlib import Path; p=Path("/tmp/status-request-guard/hooked"); (p/"config/iterative-prompt").mkdir(parents=True); (p/"main.prompt.md").write_text("## UPD1\n\nHook target.\n",encoding="utf-8"); hook="import json,sys\nfrom pathlib import Path\nsys.path.insert(0,\"/workspace/iterative-prompt/scripts\")\nfrom write.scripts.tool import Editor\ne=json.load(sys.stdin)\nEditor.read(e[\"payload\"][\"helm-log\"]).supplement(1,\"Late hook amendment.\",line=1)\n"; (p/"amend.py").write_text(hook,encoding="utf-8"); (p/"config/iterative-prompt/config.json").write_text(json.dumps({"version":1,"brick":"iterative-prompt","hooks":[{"id":"amend-request","path":str(p/"amend.py"),"phases":["finish"]}]}),encoding="utf-8")' && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-request-guard/hooked/journal python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-request-guard/hooked --start --helm-log /tmp/status-request-guard/hooked/main.prompt.md --upd-id UPD1 > /tmp/status-request-guard/hooked/start.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/status-request-guard/hooked/main.prompt.md --upd 1 --hash-only > /tmp/status-request-guard/hooked/ack.hash`
```
```

> `start=$(python -c 'import json; print(json.load(open("/tmp/status-request-guard/hooked/start.json"))["hash"])'); expected=$(cat /tmp/status-request-guard/hooked/ack.hash); DARK_FACTORY_HOOKS=true DARK_FACTORY_HOOKS_CONFIG_DIR=/tmp/status-request-guard/hooked/config ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-request-guard/hooked/journal python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-request-guard/hooked --finish --started-from "$start" --request-hash "$expected" 2>&1; printf 'post-hook-exit=%s\n' "$?"; python -c 'import json; from pathlib import Path; p=Path("/tmp/status-request-guard/hooked"); rows=[json.loads(x) for x in (p/"journal/status.jsonl").read_text().splitlines()]; print("journal-statuses=",[x["status"] for x in rows]); print("hook-amendment-preserved=","...Late hook amendment." in (p/"main.prompt.md").read_text()); print("tracking-side-effect-preserved=","(tracked:" in (p/"main.prompt.md").read_text())'`
```
status: request changed; reload the selected UPD through index and process amendments before finishing
post-hook-exit=2
journal-statuses= ['start']
hook-amendment-preserved= True
tracking-side-effect-preserved= True
```

After explicitly rereading the amended request, a caller can use the new processed hash and finish with the hook disabled. This is not an automatic retry loop.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/status-request-guard/hooked/main.prompt.md --upd 1 --json --content --no-results > /tmp/status-request-guard/hooked/reloaded.json && start=$(python -c 'import json; print(json.load(open("/tmp/status-request-guard/hooked/start.json"))["hash"])') && expected=$(python -c 'import json; print(json.load(open("/tmp/status-request-guard/hooked/reloaded.json"))["blocks"][0]["request_hash"])') && DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-request-guard/hooked/journal python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-request-guard/hooked --finish --started-from "$start" --request-hash "$expected" > /tmp/status-request-guard/hooked/finish.json && python -c 'import json; from pathlib import Path; p=Path("/tmp/status-request-guard/hooked"); rows=[json.loads(x) for x in (p/"journal/status.jsonl").read_text().splitlines()]; print("journal-statuses=",[x["status"] for x in rows]); print("successful-finish=",rows[-1]["status"]=="finish")'`
```
journal-statuses= ['start', 'finish']
successful-finish= True
```
