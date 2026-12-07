# Beep — named configuration and opt-in playback

With no melody selected, the CLI lists the source configuration and stays silent.

> `python /workspace/iterative-prompt/scripts/beep/scripts/tool.py`
```
{
  "played": false,
  "available_melodies": [
    "triple-beep",
    "original-space-march"
  ],
  "backend": "terminal-bell"
}
```

A named dry-run reports the exact sequence but does not play sound.

> `python /workspace/iterative-prompt/scripts/beep/scripts/tool.py --melody original-space-march --dry-run`
```
{
  "played": false,
  "dry_run": true,
  "melody": "original-space-march",
  "times": 2,
  "notes": [
    [
      392,
      160
    ],
    [
      0,
      60
    ],
    [
      523,
      160
    ],
    [
      587,
      240
    ],
    [
      523,
      160
    ],
    [
      0,
      60
    ],
    [
      659,
      300
    ],
    [
      587,
      160
    ],
    [
      523,
      160
    ],
    [
      440,
      320
    ]
  ],
  "duration_ms": 3560,
  "backend": "terminal-bell"
}
```

Inline JSON can override the source config for a one-off check.

> `python /workspace/iterative-prompt/scripts/beep/scripts/tool.py --melody inline --config '[{"melody":"inline","times":2,"notes":[[440,100],[0,50]]}]' --dry-run`
```
{
  "played": false,
  "dry_run": true,
  "melody": "inline",
  "times": 2,
  "notes": [
    [
      440,
      100
    ],
    [
      0,
      50
    ]
  ],
  "duration_ms": 300,
  "backend": "terminal-bell"
}
```

A JSON file can also supply a one-off configuration.

> `python /workspace/iterative-prompt/scripts/beep/scripts/tool.py --melody custom --config /workspace/iterative-prompt/scripts/beep/tests/case1/fixtures/custom-beep.json --dry-run`
```
{
  "played": false,
  "dry_run": true,
  "melody": "custom",
  "times": 2,
  "notes": [
    [
      440,
      100
    ],
    [
      0,
      50
    ]
  ],
  "duration_ms": 300,
  "backend": "terminal-bell"
}
```

An installed config found under the selected workspace takes precedence over the Brick source seed.

> `python -c 'from pathlib import Path; import json; p=Path("/tmp/beep-installed/.dark-factory/config/iterative-prompt/beep.json"); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps([{"melody":"installed","times":1,"notes":[[880,75]]}]), encoding="utf-8")' && python /workspace/iterative-prompt/scripts/beep/scripts/tool.py --workspace /tmp/beep-installed --melody installed --dry-run`
```
{
  "played": false,
  "dry_run": true,
  "melody": "installed",
  "times": 1,
  "notes": [
    [
      880,
      75
    ]
  ],
  "duration_ms": 75,
  "backend": "terminal-bell"
}
```

Unknown names and unsupported Windows tone frequencies fail before playback.

> `python /workspace/iterative-prompt/scripts/beep/scripts/tool.py --melody missing --dry-run 2>&1; printf 'exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/beep/scripts/tool.py --melody invalid --config '[{"melody":"invalid","times":1,"notes":[[10,100]]}]' --dry-run 2>&1; printf 'exit=%s\n' "$?"`
```
beep: unknown melody 'missing'; available melodies: triple-beep, original-space-march
exit=2
beep: melodies[0].notes[0] frequency must be 0 (pause) or 37..32767 Hz
exit=2
```

Malformed root shapes, duplicate names, and overlong playback configurations are rejected before any sound.

> `python /workspace/iterative-prompt/scripts/beep/scripts/tool.py --config '{"melody":"not-an-array"}' --dry-run 2>&1; printf 'exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/beep/scripts/tool.py --config '[{"melody":"same","times":1,"notes":[[440,1]]},{"melody":"same","times":1,"notes":[[660,1]]}]' --dry-run 2>&1; printf 'exit=%s\n' "$?"; python /workspace/iterative-prompt/scripts/beep/scripts/tool.py --config '[{"melody":"long","times":20,"notes":[[440,5000]]}]' --dry-run 2>&1; printf 'exit=%s\n' "$?"`
```
beep: beep configuration must be a JSON array of melody objects
exit=2
beep: duplicate melody name: same
exit=2
beep: melodies[0] playback must not exceed 60000 ms
exit=2
```

The namespace API shares the same read-only list behavior as the CLI.

> `PYTHONPATH=/workspace/iterative-prompt/scripts python -c 'from beep.scripts.tool import play_melody; print(play_melody(workspace="/workspace"))'`
```
{'played': False, 'available_melodies': ['triple-beep', 'original-space-march'], 'backend': 'terminal-bell'}
```
