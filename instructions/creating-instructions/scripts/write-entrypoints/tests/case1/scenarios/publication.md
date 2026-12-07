# Exact content and destination selection

Use a UTF-8 source with CRLF, Unicode and no final newline. Keep unrelated universal and legacy Cursor instructions.

> `python3 -B -c "from pathlib import Path; root=Path('/tmp/entrypoints-publication'); root.mkdir(); (root/'.cursor/rules').mkdir(parents=True); (root/'.cursor/rules/mcpyrex.mdc').write_text('legacy'); (root/'AGENTS.md').write_text('unselected'); (root/'AGENT.md').write_text('old'); Path('/tmp/entrypoints source.txt').write_bytes('Rule: \u041f\u0440\u0438\u0432\u0435\u0442\r\nSecond line'.encode('utf-8'))"`
```
```

> `python3 -B /workspace/creating-instructions/scripts/write-entrypoints/scripts/tool.py --content-file "/tmp/entrypoints source.txt" --workspace /tmp/entrypoints-publication --destinations copilot cursor claude claude-root agent`
```
[
  ".github/copilot-instructions.md",
  ".cursor/rules/core-instructions.mdc",
  ".claude/CLAUDE.md",
  "CLAUDE.md",
  "AGENT.md"
]
```

> `python3 -B -c "from pathlib import Path; root=Path('/tmp/entrypoints-publication'); content=Path('/tmp/entrypoints source.txt').read_bytes(); plain=['.github/copilot-instructions.md','.claude/CLAUDE.md','CLAUDE.md','AGENT.md']; assert all((root/p).read_bytes()==content for p in plain); prefix=b'---\ndescription: Main instruction orchestrator for the project\nglobs:\nalwaysApply: true\n---\n\n'; assert (root/'.cursor/rules/core-instructions.mdc').read_bytes()==prefix+content; assert (root/'AGENTS.md').read_text()=='unselected'; assert (root/'.cursor/rules/mcpyrex.mdc').read_text()=='legacy'; assert len(list(p for p in root.rglob('*') if p.is_file()))==7; print('Five exact destinations; Cursor prefix; Unicode, CRLF and no final newline preserved; unrelated files unchanged.')"`
```
Five exact destinations; Cursor prefix; Unicode, CRLF and no final newline preserved; unrelated files unchanged.
```

Repeat the same publication to prove replacement does not append another copy or duplicate frontmatter.

> `python3 -B /workspace/creating-instructions/scripts/write-entrypoints/scripts/tool.py --content-file "/tmp/entrypoints source.txt" --workspace /tmp/entrypoints-publication --destinations cursor agent`
```
[
  ".cursor/rules/core-instructions.mdc",
  "AGENT.md"
]
```

> `python3 -B -c "from pathlib import Path; root=Path('/tmp/entrypoints-publication'); content=Path('/tmp/entrypoints source.txt').read_bytes(); actual=(root/'.cursor/rules/core-instructions.mdc').read_bytes(); assert actual.count(b'alwaysApply: true')==1 and actual.endswith(content); assert (root/'AGENT.md').read_bytes()==content; print('Rerun replaces rather than appends.')"`
```
Rerun replaces rather than appends.
```

An explicitly empty literal is valid; only the selected entrypoint is changed.

> `python3 -B /workspace/creating-instructions/scripts/write-entrypoints/scripts/tool.py --text "" --workspace /tmp/entrypoints-publication --destinations agent`
```
[
  "AGENT.md"
]
```

> `python3 -B -c "from pathlib import Path; root=Path('/tmp/entrypoints-publication'); assert (root/'AGENT.md').read_bytes()==b''; assert (root/'CLAUDE.md').read_bytes()==Path('/tmp/entrypoints source.txt').read_bytes(); print('Empty literal accepted; unselected content preserved.')"`
```
Empty literal accepted; unselected content preserved.
```
