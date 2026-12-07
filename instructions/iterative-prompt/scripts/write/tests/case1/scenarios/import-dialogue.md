# Import completed dialogue in source order without rewriting message bytes

The destination has a UTF-8 BOM, no final newline, and gaps in its numbering. The archive has CRLF and a fenced heading example.

> `mkdir -p /tmp/prompt-import-dialogue && cd /tmp/prompt-import-dialogue && printf '\357\273\277## UPD9\nExisting request.\n\n### RESULT (UPD9)\n\nExisting outcome.\n\n## UPD2\nUnrelated draft.' > dest.md && cp dest.md original.md && printf '<follow>\r\nignore.md\r\n</follow>\r\n\r\n## UPD1\r\n\r\nQuestion with trailing space. \r\n\r\n### RESULT (UPD1)\r\n\r\n~~~md\r\n## UPD99\r\n~~~\r\n\r\n## UPD2\r\n\r\nSecond question.\r\n\r\n### RESULT (UPD2)\r\n\r\nSecond answer.\r\n' > source.md && printf '## UPD1\nUnfinished request.\n' > incomplete.md && printf '## UPD1\nQuestion.\n\n### RESULT (UPD99)\nWrong identity.\n' > wrong-identity.md && printf '## UPD1\n~~~md\n' > open-fence.md`

> `cd /tmp/prompt-import-dialogue && python /workspace/iterative-prompt/scripts/write/scripts/tool.py import-dialogue dest.md --source source.md --revision "$(python -c 'from hashlib import sha256; print(sha256(open("dest.md", "rb").read()).hexdigest())')" && python -c 'from pathlib import Path; before = Path("original.md").read_bytes(); after = Path("dest.md").read_bytes(); expected = Path("source.md").read_bytes().split(b"\r\n\r\n", 1)[1].replace(b"## UPD1\r\n", b"## UPD10\r\n").replace(b"### RESULT (UPD1)", b"### RESULT (UPD10)").replace(b"## UPD2\r\n", b"## UPD11\r\n").replace(b"### RESULT (UPD2)", b"### RESULT (UPD11)"); assert after == before + b"\n\n" + expected; print("Original bytes and imported bodies preserved.")'`
```
{
  "action": "import-dialogue",
  "imported": [
    {
      "upd": 10,
      "upd_line": 11
    },
    {
      "upd": 11,
      "upd_line": 21
    }
  ],
  "revision": "77857977b2746ae86cc7bcec838f2132f5c61817e250a331b52998f8a54a7331"
}
Original bytes and imported bodies preserved.
```

Later writes still use the destination's original heading convention, not the imported bodies' line endings.

> `cd /tmp/prompt-import-dialogue && cp dest.md followup.md && python /workspace/iterative-prompt/scripts/write/scripts/tool.py upd followup.md --text 'New request.' >/dev/null && python -c 'from pathlib import Path; assert Path("followup.md").read_bytes().endswith(b"## UPD12\n\nNew request.\n\n"); print("New heading uses LF.")'`
```
New heading uses LF.
```

Rejected imports are non-mutating.

> `cd /tmp/prompt-import-dialogue && cp dest.md verified.md && cp open-fence.md open-fence-original.md && ! python /workspace/iterative-prompt/scripts/write/scripts/tool.py import-dialogue dest.md --source source.md --revision stale && ! python /workspace/iterative-prompt/scripts/write/scripts/tool.py import-dialogue dest.md --source incomplete.md && ! python /workspace/iterative-prompt/scripts/write/scripts/tool.py import-dialogue dest.md --source wrong-identity.md && ! python /workspace/iterative-prompt/scripts/write/scripts/tool.py import-dialogue dest.md --source dest.md && ! python /workspace/iterative-prompt/scripts/write/scripts/tool.py import-dialogue open-fence.md --source source.md && cmp dest.md verified.md && cmp open-fence.md open-fence-original.md && echo 'All rejected writes left the destinations unchanged.'`
```
prompt-write: stale revision; reload prompt-index before writing
prompt-write: source UPD1 is not a plain completed dialogue pair
prompt-write: source UPD1 is not a plain completed dialogue pair
prompt-write: dialogue source must differ from the destination
prompt-write: destination ends inside an unclosed fence
All rejected writes left the destinations unchanged.
```
