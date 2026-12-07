# Write — direct public CLI coverage

This scenario invokes `write/scripts/tool.py` for the public operations and error paths; inline Python only creates fixtures or checks byte-preservation, and no standalone examples script is used.

## Initialization and max-number allocation

`init` creates a new document with an optional follow block and refuses to overwrite an existing file.

> `rm -rf /tmp/prompt-write-cli && mkdir -p /tmp/prompt-write-cli && printf 'Initial task.' | python /workspace/iterative-prompt/scripts/write/scripts/tool.py init /tmp/prompt-write-cli/created.prompt.md --follow iterative-prompt/SKILL.md`
```
{
  "action": "init",
  "upd": 1,
  "upd_line": 5,
  "revision": "c473e303fb19251e32d77d82453991eb3533fdc657fb4656a674a6b9a036b070"
}
```

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py init /tmp/prompt-write-cli/created.prompt.md --text 'Must not replace.' 2>&1; printf 'exit=%s\n' "$?"`
```
prompt-write: init refuses to overwrite an existing helm-log
exit=2
```

The `upd` operation allocates one above the maximum imported number rather than following source order.

> `printf '## UPD54 ~IMPORT~\nOld.\n### RESULT\nDone.\n## UPD3\nDraft.\n' > /tmp/prompt-write-cli/allocation.prompt.md && python /workspace/iterative-prompt/scripts/write/scripts/tool.py upd /tmp/prompt-write-cli/allocation.prompt.md --text 'Allocated by maximum.' --suffix '~NEW~' && python /workspace/iterative-prompt/scripts/write/scripts/tool.py upd /tmp/prompt-write-cli/allocation.prompt.md --upd 77 --text 'Explicit number.' && python /workspace/iterative-prompt/scripts/write/scripts/tool.py upd /tmp/prompt-write-cli/allocation.prompt.md --upd 77 --text 'Duplicate.' 2>&1; printf 'duplicate-exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/prompt-write-cli/allocation.prompt.md --last 2 --preview 0`
```
{
  "action": "upd",
  "upd": 55,
  "upd_line": 8,
  "revision": "0fe6c60b5d10dfcdd7261b28d355fcca4ba643d8fadf8da8d42bb60d93207e01"
}
{
  "action": "upd",
  "upd": 77,
  "upd_line": 12,
  "revision": "f1dafc656ebe483afa48d41c0a4b59673c7bc25573748986b53902b45fdbb400"
}
prompt-write: UPD number must be positive and unused
duplicate-exit=2
File: /tmp/prompt-write-cli/allocation.prompt.md (4 total UPD blocks, showing 2)
UPD blocks:
  - UPD55 ~NEW~ (lines 8-11) [pending] —
  - UPD77 (lines 12-15) [pending] —
```

## Deterministic route, supplement, result, and tracking

A BOM/CRLF log contains a completed import, an earlier draft, a later CLI-ready request, and another draft.

> `printf '\357\273\277## UPD54 ~A~ ~B~\r\n\r\nOld.\r\n### RESULT\r\nDone.\r\n## UPD3\r\n\r\nDraft.\r\n## UPD4\r\n\r\nReady. go\r\n## UPD5\r\n\r\nDraft five.\r\n' > /tmp/prompt-write-cli/queue.prompt.md`
```
```

`next` chooses the first unfinished request for IDE use and skips earlier drafts only when CLI mode requires a terminal `go`.

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py next /tmp/prompt-write-cli/queue.prompt.md --cli && python /workspace/iterative-prompt/scripts/write/scripts/tool.py next /tmp/prompt-write-cli/queue.prompt.md`
```
{
  "action": "select",
  "upd": 4,
  "upd_line": 9,
  "process": true,
  "revision": "defe6ddd4a068558fead77b160f64d5086a77b37ecf5be6c974a341f62f10bc1"
}
{
  "action": "select",
  "upd": 3,
  "upd_line": 6,
  "process": true,
  "revision": "defe6ddd4a068558fead77b160f64d5086a77b37ecf5be6c974a341f62f10bc1"
}
```

Read-only route planning selects an explicit reference and applies CLI readiness when requested; a missing bare reference is planned as a non-processable placeholder.

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/queue.prompt.md --text 'UPD3' --plan && python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/queue.prompt.md --text 'upd3' --plan && python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/queue.prompt.md --text '## UPD3' --plan && python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/queue.prompt.md --text 'sym:UPD3' --plan && python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/queue.prompt.md --text 'UPD3' --cli --plan && python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/queue.prompt.md --text 'UPD4 and UPD3' --cli --plan && python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/queue.prompt.md --text 'UPD77' --plan`
```
{
  "action": "select",
  "upd": 3,
  "upd_line": 6,
  "process": true,
  "revision": "defe6ddd4a068558fead77b160f64d5086a77b37ecf5be6c974a341f62f10bc1",
  "references": [
    3
  ]
}
{
  "action": "select",
  "upd": 3,
  "upd_line": 6,
  "process": true,
  "revision": "defe6ddd4a068558fead77b160f64d5086a77b37ecf5be6c974a341f62f10bc1",
  "references": [
    3
  ]
}
{
  "action": "select",
  "upd": 3,
  "upd_line": 6,
  "process": true,
  "revision": "defe6ddd4a068558fead77b160f64d5086a77b37ecf5be6c974a341f62f10bc1",
  "references": [
    3
  ]
}
{
  "action": "select",
  "upd": 3,
  "upd_line": 6,
  "process": true,
  "revision": "defe6ddd4a068558fead77b160f64d5086a77b37ecf5be6c974a341f62f10bc1",
  "references": [
    3
  ]
}
{
  "action": "select",
  "upd": 3,
  "upd_line": 6,
  "process": false,
  "revision": "defe6ddd4a068558fead77b160f64d5086a77b37ecf5be6c974a341f62f10bc1",
  "references": [
    3
  ]
}
{
  "action": "supplement",
  "upd": 4,
  "upd_line": 9,
  "process": true,
  "revision": "defe6ddd4a068558fead77b160f64d5086a77b37ecf5be6c974a341f62f10bc1",
  "references": [
    4,
    3
  ]
}
{
  "action": "placeholder",
  "upd": 77,
  "upd_line": null,
  "process": false,
  "revision": "defe6ddd4a068558fead77b160f64d5086a77b37ecf5be6c974a341f62f10bc1",
  "references": [
    77
  ]
}
```

A substantive referenced message supplements the request before its first RESULT; a bare unknown reference creates the documented empty placeholder.

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/queue.prompt.md --text $'UPD3\nSupplemented through route.' && python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/queue.prompt.md --text 'UPD77' && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/prompt-write-cli/queue.prompt.md --upd 77 --content`
```
{
  "action": "supplement",
  "upd": 3,
  "upd_line": 6,
  "process": true,
  "revision": "28bf020fba1e6d2886794fdfea6129141bb4401c39c897d5f7d128f010c9398e",
  "references": [
    3
  ]
}
{
  "action": "placeholder",
  "upd": 77,
  "upd_line": 20,
  "process": false,
  "revision": "9350a83d46f58e33dcdd2d36ce426fc2bce108af7145a0f5a10086395e21bf43",
  "references": [
    77
  ]
}
## UPD77

(пусто)

### RESULT (UPD77)

```

The standalone `supplement` and `result` operations preserve earlier RESULT history and expose in-progress/complete states.

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py supplement /tmp/prompt-write-cli/queue.prompt.md --upd 3 --text 'Explicit supplement.' && python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/prompt-write-cli/queue.prompt.md --upd 3 --text 'First section.' --label '**QA1**' --state in-progress && python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/prompt-write-cli/queue.prompt.md --upd 3 --text 'Final section.' --label '**QA2**' --state complete && python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/prompt-write-cli/queue.prompt.md --upd 5 --text 'Blocking question.' --state blocked && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/prompt-write-cli/queue.prompt.md --upd 5 --preview 0`
```
{
  "action": "supplement",
  "upd": 3,
  "upd_line": 6,
  "revision": "5dc71c9722659b26a4616f76f331d4a8669dde1563150fb7ce2ab3798ed1c976"
}
{
  "action": "result",
  "upd": 3,
  "upd_line": 6,
  "revision": "4721e68b6e475b802aef5d452067dbf1dd2e2562370158cdc95b2286933b623b"
}
{
  "action": "result",
  "upd": 3,
  "upd_line": 6,
  "revision": "b910b6e50bb7b4e67a5954079c9bbeb653525e077a2b68310c46654fb5a389f2"
}
{
  "action": "result",
  "upd": 5,
  "upd_line": 26,
  "revision": "b481601dd058764fb749c17474b2e870592eaafd1809bdd9f32d705e5e033edc"
}
File: /tmp/prompt-write-cli/queue.prompt.md (5 total UPD blocks, showing 1)
UPD blocks:
  - UPD5 (lines 26-33) [blocked] —
    + RESULT (lines 30-33)
```

Tracking appends cumulative pairs after existing suffixes and is idempotent for an exact repeat.

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py track /tmp/prompt-write-cli/queue.prompt.md --upd 3 --start-hash start1 --finish-hash finish1 && python /workspace/iterative-prompt/scripts/write/scripts/tool.py track /tmp/prompt-write-cli/queue.prompt.md --upd 3 --start-hash start1 --finish-hash finish1 && python /workspace/iterative-prompt/scripts/write/scripts/tool.py track /tmp/prompt-write-cli/queue.prompt.md --upd 3 --start-hash start2 --finish-hash finish2 && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/prompt-write-cli/queue.prompt.md --upd 3 --preview 0`
```
{
  "action": "track",
  "upd": 3,
  "upd_line": 6,
  "revision": "1932004f62af5cdaedf2d2cd74b9b13b38c5b99482e1e4d7cb6576ea2877b7c2"
}
{
  "action": "track",
  "upd": 3,
  "upd_line": 6,
  "revision": "1932004f62af5cdaedf2d2cd74b9b13b38c5b99482e1e4d7cb6576ea2877b7c2"
}
{
  "action": "track",
  "upd": 3,
  "upd_line": 6,
  "revision": "f27a55f074bcce00208519ede7d8f608de5aee6dc1cb716cbf3628d0af754b14"
}
File: /tmp/prompt-write-cli/queue.prompt.md (5 total UPD blocks, showing 1)
UPD blocks:
  - UPD3 (lines 6-22) [done] —
    + RESULT (lines 15-18)
    + RESULT (lines 19-22)
```

Literal replacement is limited to the selected UPD/RESULT structure; successful edits retain the original BOM and CRLF convention.

> `python /workspace/iterative-prompt/scripts/write/scripts/tool.py replace /tmp/prompt-write-cli/queue.prompt.md --upd 3 --old 'Draft.' --new 'Draft updated.' && python -c 'from pathlib import Path; data=Path("/tmp/prompt-write-cli/queue.prompt.md").read_bytes(); print("BOM=", data.startswith(b"\xef\xbb\xbf"), "CRLF=", b"\r\n" in data, "lone-LF=", b"\n" in data.replace(b"\r\n", b""))'`
```
{
  "action": "replace",
  "upd": 3,
  "upd_line": 6,
  "revision": "a6826c7dbb331ebd81e9d462299be3fc3fd5bd8b84440a33993c778de1cd0c48"
}
BOM= True CRLF= True lone-LF= False
```

Structural replacement is refused and leaves the file unchanged.

> `cp /tmp/prompt-write-cli/queue.prompt.md /tmp/prompt-write-cli/replace-before.prompt.md && python /workspace/iterative-prompt/scripts/write/scripts/tool.py replace /tmp/prompt-write-cli/queue.prompt.md --upd 3 --old 'Draft updated.' --new $'## UPD88\nInjected.' 2>&1; printf 'exit=%s\n' "$?"; cmp -s /tmp/prompt-write-cli/queue.prompt.md /tmp/prompt-write-cli/replace-before.prompt.md && echo 'source=unchanged'`
```
prompt-write: literal maintenance must not change UPD/RESULT structure
exit=2
source=unchanged
```

## Failures and duplicate selection

Empty, structural, and unclosed-fence payloads fail before writing; a stale revision and a mismatched coordinate also leave the source unchanged.

> `cp /tmp/prompt-write-cli/queue.prompt.md /tmp/prompt-write-cli/unchanged.prompt.md && python /workspace/iterative-prompt/scripts/write/scripts/tool.py upd /tmp/prompt-write-cli/queue.prompt.md --text '' 2>&1; printf 'empty-exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/write/scripts/tool.py upd /tmp/prompt-write-cli/queue.prompt.md --text $'## UPD88\nInjected.' 2>&1; printf 'structure-exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/write/scripts/tool.py upd /tmp/prompt-write-cli/queue.prompt.md --text $'```md\nunclosed' 2>&1; printf 'fence-exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/prompt-write-cli/queue.prompt.md --upd 3 --text 'Stale.' --revision stale 2>&1; printf 'stale-exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/prompt-write-cli/queue.prompt.md --upd 3 --upd-line 1 --text 'Wrong target.' 2>&1; printf 'line-exit=%s\n' "$?"; cmp -s /tmp/prompt-write-cli/queue.prompt.md /tmp/prompt-write-cli/unchanged.prompt.md && echo 'source=unchanged'`
```
prompt-write: text must not be empty
empty-exit=2
prompt-write: payload contains structural UPD/RESULT headings; fence examples first
structure-exit=2
prompt-write: payload has an unclosed fence; close it before writing
fence-exit=2
prompt-write: stale revision; reload prompt-index before writing
stale-exit=2
prompt-write: UPD3: expected one canonical target, found 0; use --upd-line
line-exit=2
source=unchanged
```

Duplicate numbers require a canonical heading line for route and mutation.

> `printf '## UPD1\nOne.\n## UPD1 ~IMPORT~\nTwo.\n' > /tmp/prompt-write-cli/duplicates.prompt.md && python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/duplicates.prompt.md --text 'UPD1' --plan 2>&1; printf 'ambiguous-exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/write/scripts/tool.py route /tmp/prompt-write-cli/duplicates.prompt.md --text 'UPD1' --upd-line 3 --plan; python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/prompt-write-cli/duplicates.prompt.md --upd 1 --text 'Ambiguous.' 2>&1; printf 'result-exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/prompt-write-cli/duplicates.prompt.md --upd 1 --upd-line 3 --text 'Selected occurrence.' && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/prompt-write-cli/duplicates.prompt.md --full`
```
prompt-write: ambiguous referenced number; use --upd-line from prompt-index
ambiguous-exit=2
{
  "action": "select",
  "upd": 1,
  "upd_line": 3,
  "process": true,
  "revision": "c78491b2cd9b9878548de2fa0fab3cc53c159201ba3418f245001e39a646b30f",
  "references": [
    1
  ]
}
prompt-write: UPD1: expected one canonical target, found 2; use --upd-line
result-exit=2
{
  "action": "result",
  "upd": 1,
  "upd_line": 3,
  "revision": "c6f31563aab2012b3a55e27f31a4967c585515421fed092bc72dd12538125bef"
}
## UPD1
One.
## UPD1 ~IMPORT~
Two.

### RESULT (UPD1) [complete]

Selected occurrence.
```

The namespace import is ordinary and resolves to the same `tool.py` module used by the CLI.

> `PYTHONPATH=/workspace/iterative-prompt/scripts python -c 'from write.scripts.tool import Editor, initialize; from index.scripts.tool import Document; print("namespace-import:", Editor.__name__, initialize.__name__, Document.__name__)'`
```
namespace-import: Editor initialize Document
```
