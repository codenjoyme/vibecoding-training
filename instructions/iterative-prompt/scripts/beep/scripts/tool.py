"""Reusable audible-notification API and CLI for the iterative-prompt Brick.

This module follows ./{{BASE}}/brick/contract/sub-skill/contract/sub-skill.md.
Optional publication infrastructure does not affect local CLI use.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
from typing import Any, Callable
from types import SimpleNamespace

_tool = Path(__file__).resolve()
_skill = _tool.parents[1]
_local_scripts = _skill.parent if _skill.parent.name == "scripts" else _tool.parent
_locator_error = None
try:
    _path = _local_scripts.parent.parent / "brick/scripts/locator/scripts/tool.py"
    _spec = importlib.util.spec_from_file_location("_brick_locator", _path)
    _locator = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_locator)
    paths, published = _locator.locate(_tool), _locator.published
except Exception as error:  # Optional infrastructure only, never business imports.
    _locator_error = error
    paths = SimpleNamespace(
        subskill_root=_skill, brick_scripts=_local_scripts,
        brick_root=_skill.parent.parent if _skill.parent.name == "scripts" else None,
        bricks_root=None, factory_root=None, workspace_root=None,
    )
    published = lambda function: function

BRICK_SCRIPTS = paths.brick_scripts
BRICK_ROOT = BRICK_SCRIPTS.parent
if str(BRICK_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(BRICK_SCRIPTS))


_INSTALLED_CONFIG = Path(".dark-factory") / "config" / "iterative-prompt" / "beep.json"
_SOURCE_CONFIG = BRICK_ROOT / "install" / "seed" / "beep.json"
_MAX_NOTES = 64
_MAX_NOTE_DURATION_MS = 5_000
_MAX_TOTAL_DURATION_MS = 60_000
_MAX_REPEATS = 20
_MIN_WINDOWS_FREQUENCY = 37
_MAX_FREQUENCY = 32_767


def _workspace_root(workspace: str) -> Path:
    path = Path(workspace).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    if path.is_file():
        path = path.parent
    return path.resolve()


def _find_installed_config(workspace: Path) -> Path | None:
    for directory in (workspace, *workspace.parents):
        candidate = directory / _INSTALLED_CONFIG
        if candidate.is_file():
            return candidate
    return None


def _read_config(config: str | None, workspace: str) -> list[dict[str, Any]]:
    workspace_root = _workspace_root(workspace)
    if config is not None:
        supplied = config.strip()
        if not supplied:
            raise ValueError("config must not be empty")
        if supplied.startswith(("[", "{")):
            raw: object = json.loads(supplied)
        else:
            path = Path(supplied).expanduser()
            if not path.is_absolute():
                path = workspace_root / path
            raw = json.loads(path.read_text(encoding="utf-8-sig"))
    else:
        path = _find_installed_config(workspace_root) or _SOURCE_CONFIG
        if not path.is_file():
            raise FileNotFoundError(f"beep configuration not found: {path}")
        raw = json.loads(path.read_text(encoding="utf-8-sig"))

    if not isinstance(raw, list):
        raise ValueError("beep configuration must be a JSON array of melody objects")

    melodies: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    for index, entry in enumerate(raw):
        label = f"melodies[{index}]"
        if not isinstance(entry, dict) or set(entry) != {"melody", "times", "notes"}:
            raise ValueError(f"{label} must contain exactly melody, times, and notes")
        name = entry["melody"]
        if not isinstance(name, str) or not name.strip() or name != name.strip():
            raise ValueError(f"{label}.melody must be a non-empty trimmed string")
        if name in seen_names:
            raise ValueError(f"duplicate melody name: {name}")
        seen_names.add(name)

        repeats = entry["times"]
        if type(repeats) is not int or not 1 <= repeats <= _MAX_REPEATS:
            raise ValueError(f"{label}.times must be an integer from 1 to {_MAX_REPEATS}")

        raw_notes = entry["notes"]
        if not isinstance(raw_notes, list) or not raw_notes or len(raw_notes) > _MAX_NOTES:
            raise ValueError(f"{label}.notes must contain 1 to {_MAX_NOTES} note pairs")
        notes: list[list[int]] = []
        for note_index, note in enumerate(raw_notes):
            note_label = f"{label}.notes[{note_index}]"
            if not isinstance(note, list) or len(note) != 2:
                raise ValueError(f"{note_label} must be [frequency_hz, duration_ms]")
            frequency, duration = note
            if type(frequency) is not int or (frequency != 0 and not _MIN_WINDOWS_FREQUENCY <= frequency <= _MAX_FREQUENCY):
                raise ValueError(
                    f"{note_label} frequency must be 0 (pause) or {_MIN_WINDOWS_FREQUENCY}..{_MAX_FREQUENCY} Hz"
                )
            if type(duration) is not int or not 1 <= duration <= _MAX_NOTE_DURATION_MS:
                raise ValueError(f"{note_label} duration must be an integer from 1 to {_MAX_NOTE_DURATION_MS} ms")
            notes.append([frequency, duration])

        total_duration = repeats * sum(duration for _, duration in notes)
        if total_duration > _MAX_TOTAL_DURATION_MS:
            raise ValueError(f"{label} playback must not exceed {_MAX_TOTAL_DURATION_MS} ms")
        melodies.append({"melody": name, "times": repeats, "notes": notes})
    return melodies


def _backend_name() -> str:
    return "winsound" if os.name == "nt" else "terminal-bell"


def _play_notes(notes: list[list[int]], repeats: int) -> None:
    if os.name == "nt":
        import winsound

        for _ in range(repeats):
            for frequency, duration in notes:
                if frequency == 0:
                    time.sleep(duration / 1000)
                else:
                    winsound.Beep(frequency, duration)
        return

    for _ in range(repeats):
        for frequency, duration in notes:
            if frequency != 0:
                sys.stderr.write("\a")
                sys.stderr.flush()
            time.sleep(duration / 1000)


@published
def play_melody(
    melody: str | None = None,
    *,
    config: str | None = None,
    workspace: str = ".",
    dry_run: bool = False,
) -> dict[str, object]:
    """List configured melodies, or play one named melody when explicitly selected.

    `config` may be an inline JSON array or a path to a JSON file. Without it,
    use the nearest installed config, then the Brick's source config. Playback
    is an explicit side effect; calling without `melody` only lists choices.
    """
    melodies = _read_config(config, workspace)
    if melody is None:
        return {
            "played": False,
            "available_melodies": [entry["melody"] for entry in melodies],
            "backend": _backend_name(),
        }
    if not isinstance(melody, str) or not melody.strip():
        raise ValueError("melody must be a non-empty name")

    selected = next((entry for entry in melodies if entry["melody"] == melody), None)
    if selected is None:
        available = ", ".join(str(entry["melody"]) for entry in melodies) or "<none>"
        raise ValueError(f"unknown melody {melody!r}; available melodies: {available}")

    notes = selected["notes"]
    repeats = selected["times"]
    duration = repeats * sum(note[1] for note in notes)
    if not dry_run:
        _play_notes(notes, repeats)
    return {
        "played": not dry_run,
        "dry_run": dry_run,
        "melody": melody,
        "times": repeats,
        "notes": notes,
        "duration_ms": duration,
        "backend": _backend_name(),
    }


def main(argv: list[str] | None = None) -> int:
    """List configured melodies or play one selected by name."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--melody", help="configured melody name; omitted means list choices without playing")
    parser.add_argument("--config", help="JSON array text or a JSON file path (default: installed config, then source config)")
    parser.add_argument("--workspace", default=".", help="workspace used to find installed config (default: current directory)")
    parser.add_argument("--dry-run", action="store_true", help="show the selected sequence without producing sound")
    args = parser.parse_args(argv)
    try:
        result = play_melody(args.melody, config=args.config, workspace=args.workspace, dry_run=args.dry_run)
    except (OSError, RuntimeError, ValueError) as exc:
        parser.exit(2, f"beep: {exc}\n")
    sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
