# prompt-index CLI - compact UPD/RESULT index

The default index shows the newest blocks with their line ranges and RESULT ranges.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md --last 2 --preview 0`
```
File: /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md (4 total UPD blocks, showing 2)
UPD blocks:
  - UPD3 (lines 21-24) [pending] —
  - UPD4 (lines 25-31) [done] —
    + RESULT (lines 29-31)
```

Pending-only navigation suppresses already completed history.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md --pending --no-results --preview 0`
```
File: /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md (4 total UPD blocks, showing 2)
UPD blocks:
  - UPD2 (lines 17-20) [pending] —
  - UPD3 (lines 21-24) [pending] —
```

Machine-readable selection is generic for scripts that need coordinates without importing another brick.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md --upd 1 --json --preview 20`
```
{
  "file": "/workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md",
  "total_upd_blocks": 4,
  "showing": 1,
  "revision": "5db5abf79d75b06e592a1b97d98ad817bc557da9b45614331f5453f28b7c4463",
  "next_upd": 5,
  "blocks": [
    {
      "upd": 1,
      "start_line": 5,
      "end_line": 16,
      "status": "done",
      "request_preview": "First request.",
      "results": [
        {
          "start_line": 9,
          "end_line": 12,
          "preview": "First result."
        },
        {
          "start_line": 13,
          "end_line": 16,
          "preview": "Second result."
        }
      ],
      "heading": "## UPD1",
      "suffix": "",
      "tags": [],
      "tracking": [],
      "ready": false,
      "request_hash": "e40e97b0789f941591a65baedf2f47ee4acdf7aefe8aa0f7d350e1891ad69b8c"
    }
  ]
}
```

Ranges select a contiguous slice while preserving the RESULT sub-ranges.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md --range 1 2 --json --no-results --preview 0`
```
{
  "file": "/workspace/iterative-prompt/scripts/index/tests/case1/fixtures/sample.prompt.md",
  "total_upd_blocks": 4,
  "showing": 2,
  "revision": "5db5abf79d75b06e592a1b97d98ad817bc557da9b45614331f5453f28b7c4463",
  "next_upd": 5,
  "blocks": [
    {
      "upd": 1,
      "start_line": 5,
      "end_line": 16,
      "status": "done",
      "request_preview": "",
      "results": [],
      "heading": "## UPD1",
      "suffix": "",
      "tags": [],
      "tracking": [],
      "ready": false,
      "request_hash": "e40e97b0789f941591a65baedf2f47ee4acdf7aefe8aa0f7d350e1891ad69b8c"
    },
    {
      "upd": 2,
      "start_line": 17,
      "end_line": 20,
      "status": "pending",
      "request_preview": "",
      "results": [],
      "heading": "## UPD2",
      "suffix": "",
      "tags": [],
      "tracking": [],
      "ready": true,
      "request_hash": "87503aa4bdc3d83f43b48ca72e5e8bcb12269637a6bcf7b62f31ee076e7705f3"
    }
  ]
}
```

Hostile input keeps fenced pseudo-headings and legacy `## RESULT` text inside the request, while pending navigation includes multiple pending blocks and an empty final block.

> `python /workspace/iterative-prompt/scripts/index/scripts/tool.py /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/hostile.prompt.md --pending --no-results --preview 0`
```
File: /workspace/iterative-prompt/scripts/index/tests/case1/fixtures/hostile.prompt.md (5 total UPD blocks, showing 4)
UPD blocks:
  - UPD10 (lines 1-18) [pending] —
  - UPD12 (lines 29-34) [pending] —
  - UPD13 (lines 35-38) [pending] —
  - UPD14 (lines 39-39) [pending] —
```

The canonical parser exposes the corresponding result and terminal-marker states: `cargo` is not `go`, but a standalone final marker is.

> `python -c "import sys; from pathlib import Path; sys.path.insert(0, '/workspace/iterative-prompt/scripts'); from index.scripts.tool import parse_blocks; blocks = parse_blocks(Path('/workspace/iterative-prompt/scripts/index/tests/case1/fixtures/hostile.prompt.md').read_text()); print([(block.number, bool(block.results), block.has_go) for block in blocks])"`
```
[(10, False, False), (11, True, False), (12, False, True), (13, False, False), (14, False, False)]
```
