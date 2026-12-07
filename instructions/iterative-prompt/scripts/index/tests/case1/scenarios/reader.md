# Canonical reader — suffixes, content, duplicate identity, and readiness

Full-file output cannot silently ignore selection filters; invalid combinations fail without printing task content.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md --full --last 1 2>&1; printf 'exit=%s\n' "$?"`
```
usage: tool.py [-h] [--last N] [--pending] [--upd UPD_NUMBERS]
               [--range START END] [--no-results] [--json] [--content]
               [--full] [--hash-only] [--upd-line UPD_LINE] [--suffix SUFFIX]
               [--tag TAG] [--ready] [--preview N]
               prompt_file
tool.py: error: --full cannot be combined with selection, --json, --content, or --no-results
exit=2
```

Suffix and tag filters exclude historical tracking pairs and preserve source order.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/merged.prompt.md --tag GOOGLE --preview 0`
```
File: /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/merged.prompt.md (5 total UPD blocks, showing 2)
UPD blocks:
  - UPD54 ~GOOGLE~ ~DARK_FACTORY~ (lines 3-14) [done] —
    + RESULT (lines 7-10)
    + RESULT (lines 11-14)
  - UPD4 arbitrary suffix ~GOOGLE~ (lines 19-22) [pending] —
```

The repeated number is selected by its physical heading coordinate. Request-only output excludes RESULT segments but keeps fenced examples.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/merged.prompt.md --upd 4 --upd-line 23 --content --no-results`
```
## UPD4 ~OTHER~

'''markdown
## UPD999
### RESULT
go
'''

Repeated number and fenced examples.

```

CLI readiness skips the earlier draft and selects a later ready request; go inside a fenced example never wakes a request.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/merged.prompt.md --ready --preview 0`
```
File: /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/merged.prompt.md (5 total UPD blocks, showing 1)
UPD blocks:
  - UPD4 arbitrary suffix ~GOOGLE~ (lines 19-22) [pending] —
```

Direct package import exposes the same structure, next number, reference spelling, and queue policy as the CLI.

> `PYTHONPATH=/workspace/iterative-prompt/scripts python -c "from index.scripts.tool import Document, references, reference_only; d=Document.read('/workspace/iterative-prompt/scripts/index/tests/case1/fixtures/merged.prompt.md'); print('next=', d.next_number); print([(b.number,b.start+1,b.state,b.tags,len(b.tracking)) for b in d.blocks]); print('CLI target=', d.next_pending(cli=True).number); print('IDE target=',d.next_pending().number); print(references('## UPD38 upd38 sym:UPD7 xUPD9 UPD8x UPDn')); print([reference_only(x) for x in ['UPD38','upd38','## UPD38','sym:UPD38','do UPD38']])"`
```
next= 55
[(54, 3, 'done', ('GOOGLE', 'DARK_FACTORY'), 2), (3, 15, 'pending', (), 0), (4, 19, 'pending', ('GOOGLE',), 0), (4, 23, 'in-progress', ('OTHER',), 0), (8, 37, 'pending', ('EMPTY',), 0)]
CLI target= 4
IDE target= 3
(38, 7)
[True, True, True, True, False]
```

An unclosed fence hides apparent markers through EOF; legacy RESULT is not a result; cargo is not go.

> `PYTHONPATH=/workspace/iterative-prompt/scripts python -c "from index.scripts.tool import parse_blocks,has_terminal_go; t='## UPD1\n\n~~~md\n## UPD99\n### RESULT\ngo\n'; print([(b.number,len(b.results),b.has_go) for b in parse_blocks(t)]); print([(s,has_terminal_go(s)) for s in ['cargo','go','GO','Ready. go','go then text']]); print(len(parse_blocks('## UPD1\n## RESULT\nlegacy')[0].results))"`
```
[(1, 0, False)]
[('cargo', False), ('go', True), ('GO', False), ('Ready. go', True), ('go then text', False)]
0
```

Explicit full-file mode includes the preamble and every original block.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md --full`
```
<follow>
iterative-prompt/SKILL.md
</follow>

## UPD1

First request.

### RESULT (UPD1)

First result.

### RESULT (UPD1.1)

Second result.

## UPD2

Pending request. go

## UPD3

Draft request.

## UPD4

Another request.

### RESULT (UPD4)

Result.
```

Empty slices are successful; invalid ranges and missing files fail with exit 2.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md --last 0 --preview 0 && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md --range 4 2 2>&1 | grep 'error:'; printf 'range-exit=%s\n' "${PIPESTATUS[0]}"; python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/missing-index.prompt.md --json 2>&1; printf 'missing-exit=%s\n' "$?"`
```
File: /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md (4 total UPD blocks, showing 0)
UPD blocks:
tool.py: error: --range START must not be greater than END
range-exit=2
error: file not found: /tmp/missing-index.prompt.md
missing-exit=2
```
