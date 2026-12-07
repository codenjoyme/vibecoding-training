# Watch — public CLI paths

A ready pending block exits immediately and reports the selected request coordinates for the calling consumer.

> `python /workspace/iterative-prompt/scripts/watch/scripts/tool.py --max-runtime 0 /workspace/iterative-prompt/scripts/watch/tests/case1/fixtures/ready.prompt.md | sed -E 's/(baseline|state)=\([^)]+\)/\1=<state>/g'; printf 'exit=%s\n' "${PIPESTATUS[0]}"`
```
[watcher] watching /workspace/iterative-prompt/scripts/watch/tests/case1/fixtures/ready.prompt.md baseline=<state>
[watcher] NEW UPD ready: state=<state>
{"upd": 3, "upd_line": 10}
exit=0
```

A draft does not trigger work; its explicit runtime bound exits predictably instead of sleeping forever.

> `python /workspace/iterative-prompt/scripts/watch/scripts/tool.py --max-runtime 0 /workspace/iterative-prompt/scripts/watch/tests/case1/fixtures/draft.prompt.md | sed -E 's/(baseline|state)=\([^)]+\)/\1=<state>/g'; printf 'exit=%s\n' "${PIPESTATUS[0]}"`
```
[watcher] watching /workspace/iterative-prompt/scripts/watch/tests/case1/fixtures/draft.prompt.md baseline=<state>
[watcher] maximum runtime reached — exiting
exit=3
```

An idle helm-log with no blocks follows the same bounded runtime behavior.

> `python /workspace/iterative-prompt/scripts/watch/scripts/tool.py --max-runtime 0 /workspace/iterative-prompt/scripts/watch/tests/case1/fixtures/idle.prompt.md | sed -E 's/(baseline|state)=\([^)]+\)/\1=<state>/g'; printf 'exit=%s\n' "${PIPESTATUS[0]}"`
```
[watcher] watching /workspace/iterative-prompt/scripts/watch/tests/case1/fixtures/idle.prompt.md baseline=<state>
[watcher] maximum runtime reached — exiting
exit=3
```

A missing path exits with the documented file-not-found message.

> `python /workspace/iterative-prompt/scripts/watch/scripts/tool.py /workspace/iterative-prompt/scripts/watch/tests/case1/fixtures/missing.prompt.md; printf 'exit=%s\n' "$?"`
```
[watcher] file not found: /workspace/iterative-prompt/scripts/watch/tests/case1/fixtures/missing.prompt.md
exit=2
```

Invalid bounds fail at argument validation with the public exit-2 contract.

> `python /workspace/iterative-prompt/scripts/watch/scripts/tool.py --max-runtime -1 /workspace/iterative-prompt/scripts/watch/tests/case1/fixtures/draft.prompt.md 2>&1 | grep 'error:'; printf 'exit=%s\n' "${PIPESTATUS[0]}"; python /workspace/iterative-prompt/scripts/watch/scripts/tool.py --max-consecutive-errors 0 /workspace/iterative-prompt/scripts/watch/tests/case1/fixtures/draft.prompt.md 2>&1 | grep 'error:'; printf 'exit=%s\n' "${PIPESTATUS[0]}"`
```
tool.py: error: --max-runtime must be zero or greater
exit=2
tool.py: error: --max-consecutive-errors must be at least 1
exit=2
```
