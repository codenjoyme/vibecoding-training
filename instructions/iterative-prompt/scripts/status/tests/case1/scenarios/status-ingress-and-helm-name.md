# Status ingress provenance and helm-name normalization

A direct UPD start records its explicit target without `ingress`; `helm-name` uses the filename portion before the first dot and ignores every later suffix/extension.

> `rm -rf /tmp/status-ingress-name && mkdir -p /tmp/status-ingress-name/brick/work && printf '## UPD1\nExplicit target.\n## UPD2\nRouted target.\n' > /tmp/status-ingress-name/brick/work/main.prompt.md && printf '## UPD1\nExtension target.\n' > /tmp/status-ingress-name/brick/work/review.v2.prompt.md`
```
```

> `DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=false ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-ingress-name/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-ingress-name --start --helm-log /tmp/status-ingress-name/brick/work/main.prompt.md --upd-id UPD1 | python -c "import json,sys; d=json.load(sys.stdin); print(json.dumps({'status':d['status'],'upd-id':d['upd-id'],'helm-name':d['helm-name'],'ingress_present':'ingress' in d},sort_keys=True))"`
```
{"helm-name": "brick_main", "ingress_present": false, "status": "start", "upd-id": "UPD1"}
```

The rule is suffix-agnostic: it strips the first dot and everything after it, not one hard-coded extension.

> `DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=false ITERATIVE_PROMPT_TRACE=false ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-ingress-name/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-ingress-name --start --helm-log /tmp/status-ingress-name/brick/work/review.v2.prompt.md --upd-id UPD1 | python -c "import json,sys; d=json.load(sys.stdin); print(json.dumps({'status':d['status'],'upd-id':d['upd-id'],'helm-name':d['helm-name'],'trace':d['trace']},sort_keys=True))"`
```
{"helm-name": "brick_review", "status": "start", "trace": false, "upd-id": "UPD1"}
```

A start that receives chat text asks the writer to route it first; its optional `ingress` field preserves that decision and source revision.

> `DARK_FACTORY_HOOKS=false ITERATIVE_PROMPT_AUTOCOMMIT=false ITERATIVE_PROMPT_TRACE=true ITERATIVE_PROMPT_STATUS_DIR=/tmp/status-ingress-name/status python /workspace/iterative-prompt/scripts/status/scripts/tool.py --cwd /tmp/status-ingress-name --start --helm-log /tmp/status-ingress-name/brick/work/main.prompt.md --message UPD2 | python -c "import json,sys; d=json.load(sys.stdin); d['hash']='<hash>'; d['timestamp']='<utc-timestamp>'; d['ingress']['revision']='<revision>'; print(json.dumps({'status':d['status'],'upd-id':d['upd-id'],'helm-name':d['helm-name'],'ingress':d['ingress']},ensure_ascii=False,indent=2))"`
```
{
  "status": "start",
  "upd-id": "UPD2",
  "helm-name": "brick_main",
  "ingress": {
    "action": "select",
    "upd": 2,
    "upd_line": 3,
    "process": true,
    "revision": "<revision>",
    "references": [
      2
    ]
  }
}
```

Explicit initialization records an already chosen UPD; it does not invoke chat routing, so no routing-provenance object is present.
