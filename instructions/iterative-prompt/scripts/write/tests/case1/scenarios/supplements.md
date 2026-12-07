# Active supplements — an ellipsis marker without rewriting operator text

The public supplement and routed-supplement paths share the same insertion. An explicit active target lets an interruption without an UPD reference stay in that request; ordinary no-reference routing still creates a new task.

## Preserve RESULT history, queued bytes and BOM/CRLF

> `rm -rf /tmp/prompt-supplements && mkdir -p /tmp/prompt-supplements && printf '\357\273\277## UPD3 ~SOURCE~\r\n\r\nOriginal request.\r\n\r\n### RESULT (UPD3 ~SOURCE~)\r\n\r\nOriginal outcome stays verbatim.\r\n\r\n## UPD4\r\n\r\nQueued request stays verbatim.\r\n' > /tmp/prompt-supplements/main.prompt.md && cp /tmp/prompt-supplements/main.prompt.md /tmp/prompt-supplements/original.prompt.md && printf '\n  Новое уточнение с [literal link](same file.md).\nSecond literal line.\n' | python /workspace/iterative-prompt/scripts/write/scripts/tool.py supplement /tmp/prompt-supplements/main.prompt.md --upd 3 --upd-line 1`
```
{
  "action": "supplement",
  "upd": 3,
  "upd_line": 1,
  "revision": "3ef7e98b0686b4bcba6d28f44ef7ed8c47e5c8d3025120968b11eacf0de3be8d"
}
```

The inserted marker is before the first non-whitespace character; it does not strip the original indentation, newlines or links. Repeated additions with existing ASCII or Unicode ellipses are not double-prefixed.

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py supplement /tmp/prompt-supplements/main.prompt.md --upd 3 --text '...Already marked.' && python /workspace/iterative-prompt/scripts/write/scripts/tool.py supplement /tmp/prompt-supplements/main.prompt.md --upd 3 --text '…Already marked in Unicode.' && python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-supplements/main.prompt.md --text $'UPD3\nA routed clarification.' && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/prompt-supplements/main.prompt.md --upd 3 --upd-line 1 --content`
```
{
  "action": "supplement",
  "upd": 3,
  "upd_line": 1,
  "revision": "288c96127da4a5de3fd5ef43dede03a2c7981d67ec692f2fe3caa2eb8b64fb86"
}
{
  "action": "supplement",
  "upd": 3,
  "upd_line": 1,
  "revision": "b4814d8c409f0b40662326f7a25e6e1f2d5dbf68e30486599dd50843addf3376"
}
{
  "action": "supplement",
  "upd": 3,
  "upd_line": 1,
  "process": true,
  "revision": "e8dc404386913d498457fa5da481d21ea4c01adef52b43fd42bce1161c2de886",
  "references": [
    3
  ]
}
## UPD3 ~SOURCE~

Original request.


  ...Новое уточнение с [literal link](same file.md).
Second literal line.

...Already marked.

…Already marked in Unicode.

...UPD3
A routed clarification.

### RESULT (UPD3 ~SOURCE~)

Original outcome stays verbatim.

```

> `python -c 'from pathlib import Path; p=Path("/tmp/prompt-supplements"); before=(p/"original.prompt.md").read_bytes(); after=(p/"main.prompt.md").read_bytes(); print("BOM=",after.startswith(b"\xef\xbb\xbf")); print("CRLF-only=",b"\n" not in after.replace(b"\r\n",b"")); print("queued-bytes=",before[before.index(b"## UPD4"):]==after[after.index(b"## UPD4"):]); result=b"### RESULT (UPD3 ~SOURCE~)"; print("prior-RESULT-bytes=",before[before.index(result):]==after[after.index(result):]); print("leading-input-preserved=",b"\r\n  ..." in after); print("no-double-prefix=",b"......Already" not in after and "...…".encode() not in after)'`
```
BOM= True
CRLF-only= True
queued-bytes= True
prior-RESULT-bytes= True
leading-input-preserved= True
no-double-prefix= True
```

## Selection and new requests remain verbatim

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-supplements/main.prompt.md --text 'UPD3' && python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-supplements/main.prompt.md --text 'A separate new task.' && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/prompt-supplements/main.prompt.md --last 1 --content`
```
{
  "action": "select",
  "upd": 3,
  "upd_line": 1,
  "process": true,
  "revision": "e8dc404386913d498457fa5da481d21ea4c01adef52b43fd42bce1161c2de886",
  "references": [
    3
  ]
}
{
  "action": "create",
  "upd": 5,
  "upd_line": 24,
  "process": true,
  "revision": "9d7c762742183091f0ebc7fc9e322f62c8d7e87a30331ede0592087216b8aa10",
  "references": []
}
## UPD5

A separate new task.

```

## Reject before mutation

> `cp /tmp/prompt-supplements/main.prompt.md /tmp/prompt-supplements/before-errors.prompt.md; python /workspace/iterative-prompt/scripts/write/scripts/tool.py supplement /tmp/prompt-supplements/main.prompt.md --upd 3 --text 'Not applied.' --revision stale 2>&1; printf 'stale-exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/write/scripts/tool.py supplement /tmp/prompt-supplements/main.prompt.md --upd 3 --text $'## UPD999\nInjected.' 2>&1; printf 'structural-exit=%s\n' "$?"; cmp -s /tmp/prompt-supplements/main.prompt.md /tmp/prompt-supplements/before-errors.prompt.md && echo 'failed-supplements=non-mutating'`
```
prompt-write: stale revision; reload prompt-index before writing
stale-exit=2
prompt-write: payload contains structural UPD/RESULT headings; fence examples first
structural-exit=2
failed-supplements=non-mutating
```

The imported Editor API uses the same marker rule, not a second implementation.

> `PYTHONPATH=/workspace/iterative-prompt/scripts python -c 'from write.scripts.tool import Editor; from index.scripts.tool import Document; p="/tmp/prompt-supplements/main.prompt.md"; Editor.read(p).supplement(3,"API clarification.",line=1); print("API-marker=", "...API clarification." in Document.read(p).select(3,1).body)'`
```
API-marker= True
```

A supplement starting with a balanced fence must stay fenced. Isolate the added marker in its own paragraph instead of exposing the example UPD/RESULT as real structure.

> `printf '\140\140\140markdown\n## UPD999\n### RESULT (UPD999)\n\140\140\140\n' | python /workspace/iterative-prompt/scripts/write/scripts/tool.py supplement /tmp/prompt-supplements/main.prompt.md --upd 3 --upd-line 1 && PYTHONPATH=/workspace/iterative-prompt/scripts python -c 'from index.scripts.tool import Document; d=Document.read("/tmp/prompt-supplements/main.prompt.md"); b=d.select(3,1); print("real-UPDs=",[x.number for x in d.blocks]); print("prior-RESULT-count=",len(b.results)); print("isolated-marker=","...\r\n\r\n"+chr(96)*3+"markdown" in b.request); print("fenced-example-preserved=","## UPD999" in b.body)'`
```
{
  "action": "supplement",
  "upd": 3,
  "upd_line": 1,
  "revision": "33a4a84537e2b64ecc050ec801c22e014152916f2df7a235fb36257481aeb793"
}
real-UPDs= [3, 4, 5]
prior-RESULT-count= 1
isolated-marker= True
fenced-example-preserved= True
```
