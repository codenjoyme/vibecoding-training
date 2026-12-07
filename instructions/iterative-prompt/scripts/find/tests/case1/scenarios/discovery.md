# Prompt discovery — direct CLI snapshots

Every discovery behavior below invokes the published `find/scripts/tool.py` entrypoint; fixture setup is inline shell/Python, not a separate test helper. Candidates include overlapping path groups, BOM/CRLF, hidden and Unicode names, binary data, fenced/orphan/legacy markers, pending-only content, and symlink aliases/cycles.

Create a hostile temporary tree; symlinks live only under `/tmp` in the Linux test container.

> `python -c 'from pathlib import Path; import shutil; root=Path("/tmp/prompt-find-fixture"); shutil.rmtree(root, ignore_errors=True); files={"a/main.txt":"## UPD2 ~IMPORT~\nBody\n### RESULT [complete]\nDone\n", "b/nested/данные с пробелами.md":"## UPD9\nX\n### RESULT\nY\n## UPD9\nDraft\n", ".hidden/log":"\ufeff## UPD1\r\nX\r\n### RESULT\r\nY\r\n", "draft.md":"## UPD1\nDraft\n", "orphan.md":"### RESULT\nY\n## UPD1\nDraft\n", "fenced.md":"```markdown\n## UPD1\n### RESULT\n```\n", "tilde.md":"~~~\n## UPD1\n### RESULT\n~~~\n", "open.md":"## UPD1\n```\n### RESULT\n", "wrong-close.md":"````\n## UPD1\n```\n### RESULT\n", "legacy.md":"## UPD1\n## RESULT\nY\n", "ordinary.prompt.md":"No headings\n"}; [(root/name).parent.mkdir(parents=True, exist_ok=True) for name in files]; [(root/name).write_bytes(text.encode("utf-8")) for name,text in files.items()]; (root/"binary").write_bytes(b"\xff## UPD1\n### RESULT\n"); (root/"nul").write_bytes(b"\0## UPD1\n### RESULT\n"); (root/"alias").symlink_to(root/"a", target_is_directory=True); (root/"a/loop").symlink_to(root, target_is_directory=True); (root/"alias-file.md").symlink_to(root/"a/main.txt")'`
```
```

Absolute selectors work, and an unmatched group is a successful empty result.

> `python /workspace/iterative-prompt/scripts/find/scripts/tool.py --root /tmp/prompt-find-fixture --paths /tmp/prompt-find-fixture/a/*.txt --json && python /workspace/iterative-prompt/scripts/find/scripts/tool.py --root /tmp/prompt-find-fixture --paths 'missing/*.md' --json`
```
[
  "/tmp/prompt-find-fixture/a/main.txt"
]
[]
```

NUL output preserves a filename containing spaces and non-ASCII text.

> `python /workspace/iterative-prompt/scripts/find/scripts/tool.py --root /tmp/prompt-find-fixture --paths 'b/nested/*.md' --null | python -c 'import sys; print(repr(sys.stdin.buffer.read()))'`
```
b'/tmp/prompt-find-fixture/b/nested/\xd0\xb4\xd0\xb0\xd0\xbd\xd0\xbd\xd1\x8b\xd0\xb5 \xd1\x81 \xd0\xbf\xd1\x80\xd0\xbe\xd0\xb1\xd0\xb5\xd0\xbb\xd0\xb0\xd0\xbc\xd0\xb8.md\x00'
```

Files without a real RESULT are excluded, as are binary candidates and symlink aliases/cycles.

> `python /workspace/iterative-prompt/scripts/find/scripts/tool.py --root /tmp/prompt-find-fixture --paths draft.md orphan.md fenced.md tilde.md open.md wrong-close.md legacy.md ordinary.prompt.md binary nul alias alias-file.md --json`
```
[]
```

The CLI reports invalid selectors, missing roots, and non-directory roots on stderr with exit 2 and no partial success output.

> `python /workspace/iterative-prompt/scripts/find/scripts/tool.py --root /tmp/prompt-find-fixture --paths '' 2>&1; printf 'exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/find/scripts/tool.py --root /tmp/prompt-find-fixture/missing --paths . 2>&1; printf 'exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/find/scripts/tool.py --root /tmp/prompt-find-fixture/a/main.txt --paths . 2>&1; printf 'exit=%s\n' "$?"`
```
prompt-find: at least one nonempty path selector is required
exit=2
prompt-find: [Errno 2] No such file or directory: '/tmp/prompt-find-fixture/missing'
exit=2
prompt-find: root must be a directory
exit=2
```

The namespace import uses the same implementation module without an initializer and does not duplicate discovery behavior.

> `PYTHONPATH=/workspace/iterative-prompt/scripts python -c 'from find.scripts.tool import find_prompts, is_prompt; from pathlib import Path; root=Path("/tmp/prompt-find-fixture"); print("api import:", find_prompts(["a/main.txt"], root=root)[0].name); print("real:", is_prompt(root/"a/main.txt"), "draft:", is_prompt(root/"draft.md"))'`
```
api import: main.txt
real: True draft: False
```
