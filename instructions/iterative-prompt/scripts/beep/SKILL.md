---
name: beep
description: Play an explicitly requested named notification melody from the iterative-prompt config.
version: 1.0.0
dependencies:
  references:
    - brick
---

# Beep

Use this nested skill only when the operator explicitly requests an audible melody; silence is the default and lifecycle completion never invokes sound automatically. Its CLI and importable API share [scripts/tool.py](scripts/tool.py).

## Configuration

The [source beep seed](../../install/seed/beep.json) may be placed by the optional upstream installer using [the owner declaration](../../install/config.yaml). Runtime resolution checks the nearest installed config below the supplied workspace's ancestors, then the source seed. Installation never plays a melody.

The JSON root is an array of named melodies. Each item has exactly `melody` (unique name), `times` (repeat count), and `notes` (ordered `[frequency_hz, duration_ms]` pairs). A frequency of `0` is a pause; on Windows audible frequencies must be `37..32767 Hz`, note duration is `1..5000 ms`, and one playback is limited to 60 seconds. The source seed provides `triple-beep` and an original `original-space-march`; these are not automatic settings.

## CLI

Run `python "./{{BASE}}/iterative-prompt/scripts/beep/scripts/tool.py"` to list melody names without sound. Select a configured melody to play it, or use `--dry-run` to inspect the selected sequence without sound:

```powershell
python "./{{BASE}}/iterative-prompt/scripts/beep/scripts/tool.py" --melody original-space-march --workspace .
python "./{{BASE}}/iterative-prompt/scripts/beep/scripts/tool.py" --melody original-space-march --dry-run
python "./{{BASE}}/iterative-prompt/scripts/beep/scripts/tool.py" --melody custom --config '[{"melody":"custom","times":1,"notes":[[440,120],[0,80]]}]' --dry-run
```

`--config` accepts either an inline JSON array or a JSON file path; relative file paths use `--workspace`. Invalid JSON, duplicate names, unknown melodies, and invalid frequency/duration values fail with exit code 2 before any sound is produced. On Windows the configured tones use `winsound.Beep`; other platforms emit the terminal bell for each non-pause note and honor pause/duration timing, but cannot guarantee pitch.

## Python API

Add the owning skill's common `scripts/` directory to `sys.path` and import `play_melody` from `beep.scripts.tool`; calling without a melody lists choices, while a named melody plays only when explicitly called.

## Testing

Run `pwsh ./{{BASE}}/iterative-prompt/scripts/beep/tests/case1/test.ps1` for Docker snapshots of default listing, named dry-run, inline/file config overrides, installed-config precedence, and invalid inputs. Snapshots use `--dry-run` so tests never produce audio.
