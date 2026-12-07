# Write appends RESULT history without replacing prior outcomes

An existing complete RESULT remains byte-for-byte visible when a later section is appended to the same UPD.

> `mkdir -p /tmp/prompt-write-history && printf '## UPD42\nOriginal request.\n\n### RESULT (LEGACY) [complete]\n\nOriginal historical result body.\n' > /tmp/prompt-write-history/history.prompt.md && python /workspace/iterative-prompt/scripts/write/scripts/tool.py result /tmp/prompt-write-history/history.prompt.md --upd 42 --text 'Later additive outcome.' --label FOLLOWUP --state in-progress && python /workspace/iterative-prompt/scripts/index/scripts/tool.py /tmp/prompt-write-history/history.prompt.md --upd 42 --content`
```
{
  "action": "result",
  "upd": 42,
  "upd_line": 1,
  "revision": "889f266730739b78b3c0f8c2cc933d0cd80d8cbcd9c040b749faf740304aad97"
}
## UPD42
Original request.

### RESULT (LEGACY) [complete]

Original historical result body.

### RESULT (FOLLOWUP) [in-progress]

Later additive outcome.
```
