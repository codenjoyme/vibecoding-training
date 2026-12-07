# Watch — real polling and fault boundaries

These cases use the public watcher CLI with actual filesystem changes and errors; no polling interval, clock, or file-state function is monkeypatched.

The watcher starts on a draft, compares metadata, then reads a later ready request after the file is rewritten.

> `rm -rf /tmp/watch-polling; mkdir -p /tmp/watch-polling; printf '## UPD1\nDraft.\n' > /tmp/watch-polling/main.prompt.md; (sleep 0.5; printf '## UPD1\nDraft.\n## UPD2\nReady after change. go\n' > /tmp/watch-polling/main.prompt.md) & python /workspace/iterative-prompt/scripts/watch/scripts/tool.py --max-runtime 8 --max-consecutive-errors 2 /tmp/watch-polling/main.prompt.md | sed -E 's/(baseline|state)=\([^)]+\)/\1=<state>/g'; printf 'exit=%s\n' "${PIPESTATUS[0]}"`
```
[watcher] watching /tmp/watch-polling/main.prompt.md baseline=<state>
[watcher] NEW UPD ready: state=<state>
{"upd": 2, "upd_line": 3}
exit=0
```

A path that disappears after startup raises real polling errors until the configured consecutive-error limit returns exit 4. Synchronize on the first observed draft-change poll before removal instead of racing a fixed half-second against cold imports; only that setup message is omitted from the captured verdict.

> `python -c "import subprocess,sys,re; from pathlib import Path; path=Path('/tmp/watch-errors/main.prompt.md'); path.parent.mkdir(parents=True,exist_ok=True); path.write_text('## UPD1\nDraft.\n'); process=subprocess.Popen([sys.executable,'/workspace/iterative-prompt/scripts/watch/scripts/tool.py','--max-runtime','15','--max-consecutive-errors','2',str(path)],stdout=subprocess.PIPE,text=True); first=process.stdout.readline(); assert 'watching' in first,first; path.write_text('## UPD1\nChanged draft.\n'); ready=process.stdout.readline(); assert 'file changed' in ready,ready; path.unlink(); output=process.communicate(timeout=25)[0]; print(re.sub(r'(baseline|state)=\([^)]+\)',r'\1=<state>',first+output),end=''); print('exit='+str(process.returncode)); assert process.returncode==4"`
```
[watcher] watching /tmp/watch-errors/main.prompt.md baseline=<state>
[watcher] caught FileNotFoundError: [Errno 2] No such file or directory: '/tmp/watch-errors/main.prompt.md' (1/2)
[watcher] caught FileNotFoundError: [Errno 2] No such file or directory: '/tmp/watch-errors/main.prompt.md' (2/2)
[watcher] consecutive error limit reached — exiting
exit=4
```

A foreground SIGINT during the polling sleep is handled by the public CLI as exit 130.

> `rm -rf /tmp/watch-interrupt; mkdir -p /tmp/watch-interrupt; printf '## UPD1\nDraft.\n' > /tmp/watch-interrupt/main.prompt.md; timeout --preserve-status -s INT 1 python /workspace/iterative-prompt/scripts/watch/scripts/tool.py --max-runtime 20 /tmp/watch-interrupt/main.prompt.md | sed -E 's/(baseline|state)=\([^)]+\)/\1=<state>/g'; printf 'exit=%s\n' "${PIPESTATUS[0]}"`
```
[watcher] watching /tmp/watch-interrupt/main.prompt.md baseline=<state>
[watcher] interrupted by user — exiting cleanly
exit=130
```

The namespace API import is inert: it neither starts polling nor changes process variables.

> `PYTHONPATH=/workspace/iterative-prompt/scripts python -c 'import os; before=dict(os.environ); import watch.scripts.tool as watcher; print("namespace-import:", watcher.__name__); print("environment-unchanged:", before == dict(os.environ))'`
```
namespace-import: watch.scripts.tool
environment-unchanged: True
```
