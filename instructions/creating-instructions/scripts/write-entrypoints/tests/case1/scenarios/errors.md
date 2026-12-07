# Explicit failures before writes

Each CLI probe invokes the public entrypoint, checks exit 2 and a real stderr diagnostic, and verifies that the earlier valid destination was not created.

> `python3 -B -c "import subprocess,sys,tempfile; from pathlib import Path; root=Path(tempfile.mkdtemp()); source=root/'invalid.txt'; source.write_bytes(b'\xff'); tool='/workspace/creating-instructions/scripts/write-entrypoints/scripts/tool.py'; cases=[('missing source',['--destinations','copilot'],'required'),('conflicting sources',['--text','x','--content-file',str(source),'--destinations','copilot'],'not allowed'),('unknown destination',['--text','x','--destinations','copilot','unknown'],'invalid choice'),('duplicate destinations',['--text','x','--destinations','copilot','copilot'],'duplicate destinations'),('missing file',['--content-file',str(root/'missing.txt'),'--destinations','copilot'],'No such file'),('invalid UTF-8',['--content-file',str(source),'--destinations','copilot'],'utf-8')]; exec('for name,args,diagnostic in cases:\n result=subprocess.run([sys.executable,tool,\"--workspace\",str(root),*args],capture_output=True,text=True)\n assert result.returncode==2 and diagnostic in result.stderr and not result.stdout,(name,result)\n assert not (root/\".github\").exists(),name\n print(name+\": exit 2, diagnostic, no writes\")')"`
```
missing source: exit 2, diagnostic, no writes
conflicting sources: exit 2, diagnostic, no writes
unknown destination: exit 2, diagnostic, no writes
duplicate destinations: exit 2, diagnostic, no writes
missing file: exit 2, diagnostic, no writes
invalid UTF-8: exit 2, diagnostic, no writes
```

API validation covers empty selections, invalid workspaces, directories and symlink escape. Even a valid first destination must not be written when a later destination fails validation.

> `python3 -B -c "import importlib,sys,tempfile; from pathlib import Path; sys.path.insert(0,'/workspace/creating-instructions/scripts'); api=importlib.import_module('write-entrypoints.scripts.tool'); root=Path(tempfile.mkdtemp()); outside=Path(tempfile.mkdtemp()); (root/'CLAUDE.md').mkdir(); (root/'.cursor').symlink_to(outside,target_is_directory=True); cases=[('empty list',[],root),('string selection','agent',root),('directory target',['copilot','claude-root'],root),('symlink escape',['copilot','cursor'],root),('missing workspace',['copilot'],root/'missing'),('file workspace',['copilot'],root/'plain.txt')]; (root/'plain.txt').write_text('file'); exec('for name,names,workspace in cases:\n try:\n  api.write_entrypoints(names,text=\"rules\",workspace=workspace)\n except (ValueError,OSError) as error:\n  assert str(error)\n else:\n  raise AssertionError(name)\n assert not (root/\".github\").exists() and not list(outside.iterdir()),name\n print(name+\": rejected before writes\")')"`
```
empty list: rejected before writes
string selection: rejected before writes
directory target: rejected before writes
symlink escape: rejected before writes
missing workspace: rejected before writes
file workspace: rejected before writes
```
