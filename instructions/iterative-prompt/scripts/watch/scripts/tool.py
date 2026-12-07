"""Resilient helm-log watcher API and CLI; follows ./{{BASE}}/brick/contract/sub-skill/contract/sub-skill.md.

Wakes when a source-ordered pending/in-progress UPD request ends with go, either
at startup or after the file changes. Survives transient errors (file lock by
editor, encoding hiccups, etc.) with a bounded consecutive-error retry loop.
Polls metadata first and reads file content only after a detected change.

Usage:
    python ./{{BASE}}/scripts/watch/scripts/tool.py [--max-runtime SECONDS]
        [--max-consecutive-errors COUNT] [path-to-main.prompt.md]

Exits 0 with canonical `upd` and `upd_line` JSON when a ready request exists.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import time
from pathlib import Path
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
if str(BRICK_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(BRICK_SCRIPTS))
from index.scripts.tool import parse_blocks


def _df_home() -> Path:
    """Resolve DF_HOME env var, else fall back to the owning iterative-prompt skill."""
    env_home = os.environ.get("DF_HOME")
    if env_home:
        p = Path(env_home)
        if p.is_dir():
            return p.resolve()
    return Path(__file__).resolve().parents[3]


DEFAULT_PATH = _df_home() / 'work' / 'main.prompt.md'
SLEEP_IDLE = 4       # seconds between polls when nothing changed
SLEEP_BUSY = 1       # faster polling when file changed but no `go` yet
DEFAULT_MAX_CONSECUTIVE_ERRORS = 5
EXIT_MAX_RUNTIME = 3
EXIT_MAX_CONSECUTIVE_ERRORS = 4


def read_file(p: Path) -> str:
    """Read the full file with retries to dodge editor save locks on Windows."""
    for attempt in range(5):
        try:
            return p.read_text(encoding='utf-8', errors='replace')
        except (PermissionError, OSError):
            if attempt == 4:
                raise
            time.sleep(0.2)
    raise RuntimeError('unreachable')


def file_state(p: Path) -> tuple[int, int]:
    for attempt in range(5):
        try:
            stat = p.stat()
            return stat.st_mtime_ns, stat.st_size
        except (PermissionError, OSError):
            if attempt == 4:
                raise
            time.sleep(0.2)
    raise RuntimeError('unreachable')


def _first_ready_target(content: str) -> dict[str, int] | None:
    upd_blocks = parse_blocks(content)
    for block in upd_blocks:
        if block.state in {"pending", "in-progress"} and block.body and block.has_go:
            return {"upd": block.number, "upd_line": block.start + 1}
    return None


def has_ready_upd(content: str) -> bool:
    """Return whether source-ordered canonical content has executable work."""
    return _first_ready_target(content) is not None


@published
def find_ready_upd(path: str) -> dict[str, int] | None:
    """Read one helm-log and return its first ready UPD coordinates, or None."""
    return _first_ready_target(read_file(Path(path).expanduser()))


def _print_ready_target(target: dict[str, int]) -> None:
    print(json.dumps(target), flush=True)


def print_ready_target(content: str) -> None:
    target = _first_ready_target(content)
    if target is None:
        raise ValueError("no ready UPD in the supplied content")
    _print_ready_target(target)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', nargs='?', type=Path, default=DEFAULT_PATH)
    parser.add_argument('--max-runtime', type=float, default=None, metavar='SECONDS')
    parser.add_argument(
        '--max-consecutive-errors',
        type=int,
        default=DEFAULT_MAX_CONSECUTIVE_ERRORS,
        metavar='COUNT',
    )
    args = parser.parse_args(argv)
    if args.max_runtime is not None and args.max_runtime < 0:
        parser.error('--max-runtime must be zero or greater')
    if args.max_consecutive_errors < 1:
        parser.error('--max-consecutive-errors must be at least 1')
    return args


def remaining_runtime(started_at: float, max_runtime: float | None) -> float | None:
    if max_runtime is None:
        return None
    return max_runtime - (time.monotonic() - started_at)


def sleep_until_next_poll(delay: float, started_at: float, max_runtime: float | None) -> bool:
    remaining = remaining_runtime(started_at, max_runtime)
    if remaining is not None and remaining <= 0:
        return False
    time.sleep(delay if remaining is None else min(delay, remaining))
    return True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    path = args.path
    if not path.exists():
        print(f'[watcher] file not found: {path}', flush=True)
        return 2

    started_at = time.monotonic()

    try:
        baseline = file_state(path)
    except Exception as exc:
        print(f'[watcher] initial state error: {exc!r}; starting with empty baseline', flush=True)
        baseline = None
    print(f'[watcher] watching {path} baseline={baseline}', flush=True)

    try:
        target = find_ready_upd(str(path))
        if target is not None:
            print(f'[watcher] NEW UPD ready: state={baseline}', flush=True)
            _print_ready_target(target)
            return 0
    except Exception as exc:
        print(f'[watcher] initial content error: {exc!r}; continuing', flush=True)

    consecutive_errors = 0
    pending_change = False
    while True:
        try:
            if not sleep_until_next_poll(SLEEP_BUSY if pending_change else SLEEP_IDLE, started_at, args.max_runtime):
                print('[watcher] maximum runtime reached — exiting', flush=True)
                return EXIT_MAX_RUNTIME
            current = file_state(path)
            if current != baseline:
                target = find_ready_upd(str(path))
                if target is not None:
                    print(f'[watcher] NEW UPD ready: state={current}', flush=True)
                    _print_ready_target(target)
                    return 0
                if not pending_change:
                    print('[watcher] file changed but no `go` yet — polling faster', flush=True)
                else:
                    print('[watcher] still no `go`; waiting...', flush=True)
                pending_change = True
                baseline = current
            # else: no change, keep waiting
            consecutive_errors = 0
        except KeyboardInterrupt:
            print('[watcher] interrupted by user — exiting cleanly', flush=True)
            return 130
        except Exception as exc:
            consecutive_errors += 1
            print(
                f'[watcher] caught {type(exc).__name__}: {exc} '
                f'({consecutive_errors}/{args.max_consecutive_errors})',
                flush=True,
            )
            if consecutive_errors >= args.max_consecutive_errors:
                print('[watcher] consecutive error limit reached — exiting', flush=True)
                return EXIT_MAX_CONSECUTIVE_ERRORS
            if not sleep_until_next_poll(SLEEP_IDLE, started_at, args.max_runtime):
                print('[watcher] maximum runtime reached — exiting', flush=True)
                return EXIT_MAX_RUNTIME


if __name__ == '__main__':
    raise SystemExit(main())
