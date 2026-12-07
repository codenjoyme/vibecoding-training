# Request hashes — active amendments without whole-log reloads

The reader owns both the normal selected content and the request-only hash. A hash is not a document revision or a lifecycle identifier. These commands exercise the public CLI; inline Python supplies fixture encodings and probes the imported API only.

## Initial content and exact occurrence

> `rm -rf /tmp/request-hash && mkdir -p /tmp/request-hash && python -c 'from pathlib import Path; source=Path("/workspace/iterative-prompt/scripts/index/tests/case1/fixtures/amendments.prompt.md"); Path("/tmp/request-hash/main.prompt.md").write_bytes(source.read_text(encoding="utf-8").encode("utf-8"))' && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --json --content --no-results > /tmp/request-hash/loaded.json && python -c 'import json; from pathlib import Path; d=json.loads(Path("/tmp/request-hash/loaded.json").read_text()); print(json.dumps({"showing":d["showing"],"block":d["blocks"][0]},ensure_ascii=False,indent=2))'`
```
{
  "showing": 1,
  "block": {
    "upd": 2,
    "start_line": 5,
    "end_line": 18,
    "status": "done",
    "request_preview": "Ship café 🧭. Keep the original clause. '''markdown ## UPD999 ### RESULT (UPD999)...",
    "results": [],
    "heading": "## UPD2 ~SOURCE~ ~SECOND~ (tracked: old : done)",
    "suffix": "~SOURCE~ ~SECOND~",
    "tags": [
      "SOURCE",
      "SECOND"
    ],
    "tracking": [
      "(tracked: old : done)"
    ],
    "ready": false,
    "request_hash": "cb7ac11b59d0bdccde8569ab11eb790e72482f5dc9d067d84be553ee5f0afbb4",
    "content": "## UPD2 ~SOURCE~ ~SECOND~ (tracked: old : done)\n\nShip café 🧭.\nKeep the original clause.\n\n'''markdown\n## UPD999\n### RESULT (UPD999)\n'''\n\n"
  }
}
```

The compact hash-only result equals the digest attached to that same selected content, without printing the request or RESULT text.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --hash-only > /tmp/request-hash/baseline.hash && cat /tmp/request-hash/baseline.hash && python -c 'import json; from pathlib import Path; p=Path("/tmp/request-hash"); d=json.loads((p/"loaded.json").read_text()); print("content-hash-parity=",d["blocks"][0]["request_hash"]==(p/"baseline.hash").read_text().strip())'`
```
cb7ac11b59d0bdccde8569ab11eb790e72482f5dc9d067d84be553ee5f0afbb4
content-hash-parity= True
```

## RESULT, tracking, suffix and other-request changes do not invalidate this request

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --text 'Another outcome.' > /tmp/request-hash/write.json && python /workspace/iterative-prompt/scripts/write/scripts/tool.py track /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --start-hash new-start --finish-hash new-finish > /tmp/request-hash/write.json && python /workspace/iterative-prompt/scripts/write/scripts/tool.py replace /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --old '~SOURCE~' --new '~RENAMED~' > /tmp/request-hash/write.json && python /workspace/iterative-prompt/scripts/write/scripts/tool.py supplement /tmp/request-hash/main.prompt.md --upd 8 --text 'A queued task changed independently.' > /tmp/request-hash/write.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --hash-only > /tmp/request-hash/current.hash && cmp -s /tmp/request-hash/baseline.hash /tmp/request-hash/current.hash && echo 'selected-request-hash=unchanged' && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --json > /tmp/request-hash/after.json && python -c 'import json; from pathlib import Path; p=Path("/tmp/request-hash"); a=json.loads((p/"loaded.json").read_text()); b=json.loads((p/"after.json").read_text()); print("document-revision-changed=",a["revision"]!=b["revision"]); print("result-count=",len(b["blocks"][0]["results"]))'`
```
selected-request-hash=unchanged
document-revision-changed= True
result-count= 2
```

## Marked and unmarked additions, replacements and deletions change the hash

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py supplement /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --text 'Also verify Unicode.' > /tmp/request-hash/write.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --hash-only > /tmp/request-hash/marked.hash && if cmp -s /tmp/request-hash/baseline.hash /tmp/request-hash/marked.hash; then echo 'ERROR: marked addition ignored'; else echo 'marked-addition=detected'; fi && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --no-results --content`
```
marked-addition=detected
## UPD2 ~RENAMED~ ~SECOND~ (tracked: old : done), (tracked: new-start : new-finish)

Ship café 🧭.
Keep the original clause.

'''markdown
## UPD999
### RESULT (UPD999)
'''

...Also verify Unicode.
```

Literal maintenance simulates an author editing the existing request without an ellipsis. Detection must not depend on a marker, append-only offsets or the presence of go.

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py replace /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --old 'Keep the original clause.' --new $'Keep the original clause.\n\nUnmarked author addition.' > /tmp/request-hash/write.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --hash-only > /tmp/request-hash/unmarked.hash && if cmp -s /tmp/request-hash/marked.hash /tmp/request-hash/unmarked.hash; then echo 'ERROR: unmarked addition ignored'; else echo 'unmarked-addition=detected'; fi && python /workspace/iterative-prompt/scripts/write/scripts/tool.py replace /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --old 'original clause' --new 'revised clause' > /tmp/request-hash/write.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --hash-only > /tmp/request-hash/revised.hash && if cmp -s /tmp/request-hash/unmarked.hash /tmp/request-hash/revised.hash; then echo 'ERROR: replacement ignored'; else echo 'replacement=detected'; fi && python /workspace/iterative-prompt/scripts/write/scripts/tool.py replace /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --old 'Unmarked author addition.' --new '' > /tmp/request-hash/write.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --hash-only > /tmp/request-hash/deleted.hash && if cmp -s /tmp/request-hash/revised.hash /tmp/request-hash/deleted.hash; then echo 'ERROR: deletion ignored'; else echo 'deletion=detected'; fi`
```
unmarked-addition=detected
replacement=detected
deletion=detected
```

## Encoding, empty bodies and namespace API

BOM and LF/CRLF representation do not affect request semantics. Interior whitespace and fenced text do; only surrounding separator whitespace is ignored.

> `python -c 'from pathlib import Path; p=Path("/tmp/request-hash"); s=(p/"main.prompt.md").read_text(); (p/"crlf.prompt.md").write_bytes(b"\xef\xbb\xbf"+s.replace("\n","\r\n").encode()); (p/"cr.prompt.md").write_bytes(s.replace("\n","\r").encode()); (p/"padded.prompt.md").write_text("## UPD1\n \t\nHello.\n\n\t ",encoding="utf-8"); (p/"plain.prompt.md").write_text("## UPD1\nHello.",encoding="utf-8")' && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/crlf.prompt.md --upd 2 --upd-line 5 --hash-only > /tmp/request-hash/crlf.hash && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/cr.prompt.md --upd 2 --upd-line 5 --hash-only > /tmp/request-hash/cr.hash && cmp -s /tmp/request-hash/deleted.hash /tmp/request-hash/crlf.hash && cmp -s /tmp/request-hash/deleted.hash /tmp/request-hash/cr.hash && echo 'BOM-CRLF-CR-hashes=identical' && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/padded.prompt.md --upd 1 --hash-only > /tmp/request-hash/padded.hash && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/plain.prompt.md --upd 1 --hash-only > /tmp/request-hash/plain.hash && cmp -s /tmp/request-hash/padded.hash /tmp/request-hash/plain.hash && echo 'surrounding-whitespace=ignored' && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 9 --hash-only`
```
BOM-CRLF-CR-hashes=identical
surrounding-whitespace=ignored
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

> `PYTHONPATH=/workspace/iterative-prompt/scripts python -c 'from index.scripts.tool import Document,read_request_hash,index_prompt_file; p="/tmp/request-hash/main.prompt.md"; d=Document.read(p); b=d.select(2,5); j=index_prompt_file(p,upd_numbers=[2],upd_line=5,include_content=True); print("API-parity=",b.request_hash==read_request_hash(p,2,upd_line=5)==j["blocks"][0]["request_hash"]); print("hash-length=",len(b.request_hash)); print("fenced-text=", "UPD999" in b.body); print("empty-body=",d.select(9).body=="")'`
```
API-parity= True
hash-length= 64
fenced-text= True
empty-body= True
```

Interior whitespace and fenced text participate in the digest, not just visible prose. A duplicate request can be hashed independently only with its current heading coordinate.

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py replace /tmp/request-hash/plain.prompt.md --upd 1 --old 'Hello.' --new 'Hel lo.' > /tmp/request-hash/write.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/plain.prompt.md --upd 1 --hash-only > /tmp/request-hash/interior.hash && if cmp -s /tmp/request-hash/plain.hash /tmp/request-hash/interior.hash; then echo 'ERROR: interior whitespace ignored'; else echo 'interior-whitespace=significant'; fi && python /workspace/iterative-prompt/scripts/write/scripts/tool.py replace /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --old '## UPD999' --new '## UPD998' > /tmp/request-hash/write.json && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line 5 --hash-only > /tmp/request-hash/fenced.hash && if cmp -s /tmp/request-hash/deleted.hash /tmp/request-hash/fenced.hash; then echo 'ERROR: fenced text ignored'; else echo 'fenced-text=significant'; fi && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --tag OTHER --json > /tmp/request-hash/duplicate.json && line=$(python -c 'import json; print(json.load(open("/tmp/request-hash/duplicate.json"))["blocks"][0]["start_line"])') && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --upd 2 --upd-line "$line" --hash-only`
```
interior-whitespace=significant
fenced-text=significant
77fd06d588216628504e4b8d2319ad502c09ba424159f1777d9f77576c2908f3
```

## Fail closed rather than hashing the wrong request

> `cp /tmp/request-hash/main.prompt.md /tmp/request-hash/before-errors.prompt.md; for options in '--upd 2' '--upd 2 --upd-line 6' '--upd 999' '--upd 0'; do python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --hash-only $options 2>&1; printf 'exit=%s\n' "$?"; done; cmp -s /tmp/request-hash/main.prompt.md /tmp/request-hash/before-errors.prompt.md && echo 'read-errors=non-mutating'`
```
error: UPD2: expected one canonical target, found 2; use --upd-line
exit=2
error: UPD2: expected one canonical target, found 0; use --upd-line
exit=2
error: UPD999: expected one canonical target, found 0; use --upd-line
exit=2
error: UPD number and heading line must be positive
exit=2
read-errors=non-mutating
```

> `for options in '' '--upd 2 --upd 8' '--upd 2 --json' '--upd 2 --content' '--upd 2 --no-results' '--upd 2 --full' '--upd 2 --last 1' '--upd 2 --range 1 8' '--upd 2 --pending' '--upd 2 --ready' '--upd 2 --suffix X' '--upd 2 --tag X' '--upd 2 --preview 0'; do python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/request-hash/main.prompt.md --hash-only $options 2>&1 | grep 'error:'; printf 'exit=%s\n' "${PIPESTATUS[0]}"; done`
```
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
tool.py: error: --hash-only requires one --upd and only optional --upd-line
exit=2
```
