# Namespace API and standalone operation

Import without modifying process environment, working directory or files. Verify neutral publication metadata and invoke each adapter plus the shared dispatcher.

> `python3 -B -c "import importlib,os,sys,tempfile; from pathlib import Path; sys.path.insert(0,'/workspace/creating-instructions/scripts'); before=(dict(os.environ),Path.cwd(),list(sys.path)); api=importlib.import_module('write-entrypoints.scripts.tool'); assert before==(dict(os.environ),Path.cwd(),list(sys.path)); assert api._locator_error is None; names=['write_entrypoints','write_copilot','write_cursor','write_claude','write_claude_root','write_agent']; assert all(getattr(getattr(api,name),'__published__',False) for name in names); root=Path(tempfile.mkdtemp()); content='API rules\n'; destinations=[('write_copilot','.github/copilot-instructions.md'),('write_cursor','.cursor/rules/core-instructions.mdc'),('write_claude','.claude/CLAUDE.md'),('write_claude_root','CLAUDE.md'),('write_agent','AGENT.md')]; exec('for name,relative in destinations:\n target=getattr(api,name)(content,root)\n assert target==root/relative and target.read_text().endswith(content)'); source=root/'source.txt'; source.write_text('from file'); assert api.write_entrypoints(['agent','claude-root'],content_file=source,workspace=root)==[root/'AGENT.md',root/'CLAUDE.md']; assert (root/'AGENT.md').read_bytes()==b'from file'; assert api.write_entrypoints(['agent'],text='',workspace=root)==[root/'AGENT.md']; assert (root/'AGENT.md').read_bytes()==b''; print('Namespace API: six marked functions; no import side effects; five adapters and ordered file/text dispatcher work.')"`
```
Namespace API: six marked functions; no import side effects; five adapters and ordered file/text dispatcher work.
```

An extracted skill has no required business dependency; missing optional locator does not prevent local publication or invent a workspace.

> `python3 -B -c "import importlib.util,shutil,tempfile; from pathlib import Path; root=Path(tempfile.mkdtemp()); skill=root/'write-entrypoints'; shutil.copytree('/workspace/creating-instructions/scripts/write-entrypoints',skill,ignore=shutil.ignore_patterns('__pycache__')); spec=importlib.util.spec_from_file_location('standalone_entrypoints',skill/'scripts/tool.py'); api=importlib.util.module_from_spec(spec); spec.loader.exec_module(api); assert api._locator_error is not None and api.paths.workspace_root is None; workspace=root/'project'; workspace.mkdir(); assert api.write_entrypoints(['copilot'],text='standalone',workspace=workspace)==[workspace/'.github/copilot-instructions.md']; assert (workspace/'.github/copilot-instructions.md').read_bytes()==b'standalone'; print('Copied standalone skill publishes successfully without locator.')"`
```
Copied standalone skill publishes successfully without locator.
```
