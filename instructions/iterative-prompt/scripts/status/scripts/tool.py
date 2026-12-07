"""Status lifecycle API and CLI; follows ./{{BASE}}/brick/contract/sub-skill/contract/sub-skill.md.

The module owns status settings, journal records, lifecycle coordinates, and optional hooks.
Import from ``status.scripts.tool`` or run this file as the status CLI.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Mapping, Optional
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
from index.scripts.tool import Block, parse_blocks, read_request_hash
from write.scripts.tool import Editor, route_prompt

try:
    from _hooks_shim import hooks as _hooks_runtime
except ModuleNotFoundError:
    sys.path.insert(0, str(BRICK_SCRIPTS))
    from _hooks_shim import hooks as _hooks_runtime


_SETTING_NAMES = ("ITERATIVE_PROMPT_AUTOCOMMIT", "ITERATIVE_PROMPT_TRACE")
_STATUS_DIR_NAME = "ITERATIVE_PROMPT_STATUS_DIR"
_DEFAULT_STATUS_DIR = Path(".telemetry") / "iterative_prompt"
_TRUE_VALUES = frozenset(("1", "true", "yes", "on"))
_FALSE_VALUES = frozenset(("0", "false", "no", "off"))
_UPD_ID_RE = re.compile(r"^UPD\d+$", re.IGNORECASE)
_HELM_NAME_IGNORED_PARTS = frozenset(("work", ".dark-factory"))
_STATUS_FIELD_ORDER = (
    "status",
    "upd-id",
    "helm-name",
    "autocommit",
    "trace",
    "hash",
    "timestamp",
    "git",
    "started_from",
    "helm-log",
    "upd-line",
    "result-lines",
    "hooks",
)
_LAST_HOOK_OUTPUT = ""


def _start_directory(start: Optional[Path] = None) -> Path:
    path = (start or Path.cwd()).expanduser().resolve()
    return path.parent if path.is_file() else path


def _ancestors(start: Optional[Path] = None) -> list[Path]:
    here = _start_directory(start)
    return [here, *here.parents]


def _script_directory() -> Path:
    return Path(__file__).expanduser().resolve().parent


def discover_env_files() -> list[Path]:
    """Return the first env file found from this tool's scripts directory towards the root."""
    for ancestor in [_script_directory(), *_script_directory().parents]:
        candidate = (ancestor / ".env").resolve()
        if candidate.is_file():
            return [candidate]
    return []


def parse_env_file(path: Path) -> dict[str, str]:
    """Parse the simple KEY=value format used by the env-loader brick."""
    values: dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return values
    for raw_line in lines:
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if not key:
            continue
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]
        values[key] = value
    return values


def resolve_settings(
    start: Optional[Path] = None,
    environ: Optional[Mapping[str, str]] = None,
) -> dict[str, bool]:
    """Resolve runtime booleans with environment precedence."""
    source = os.environ if environ is None else environ
    raw_values: dict[str, Optional[str]] = {
        name: source.get(name) or None for name in _SETTING_NAMES
    }
    unresolved = {name for name, value in raw_values.items() if value is None}
    for env_file in discover_env_files():
        if not unresolved:
            break
        parsed = parse_env_file(env_file)
        for name in tuple(unresolved):
            value = parsed.get(name)
            if value:
                raw_values[name] = value
                unresolved.remove(name)
    return {
        name: parse_bool(raw_values[name], default=True)
        for name in _SETTING_NAMES
    }


def resolve_status_dir(
    start: Optional[Path] = None,
    environ: Optional[Mapping[str, str]] = None,
) -> Path:
    """Resolve the JSONL directory, defaulting to the factory team directory."""
    source = os.environ if environ is None else environ
    raw_value = source.get(_STATUS_DIR_NAME) or None
    if raw_value is None:
        for env_file in discover_env_files():
            raw_value = parse_env_file(env_file).get(_STATUS_DIR_NAME) or None
            if raw_value is not None:
                break
    configured = Path(raw_value).expanduser() if raw_value else _DEFAULT_STATUS_DIR
    if configured.is_absolute():
        return configured.resolve()
    return (_start_directory(start) / configured).resolve()


def parse_bool(value: Optional[str], *, default: bool) -> bool:
    """Convert common dotenv boolean spellings, falling back safely."""
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in _TRUE_VALUES:
        return True
    if normalized in _FALSE_VALUES:
        return False
    return default


def discover_repositories(start: Optional[Path] = None) -> list[Path]:
    """Find git repositories from the starting directory towards its parents."""
    repositories: list[Path] = []
    seen: set[Path] = set()
    for candidate in _ancestors(start):
        if not (candidate / ".git").exists():
            continue
        try:
            result = subprocess.run(
                ["git", "-C", str(candidate), "rev-parse", "--show-toplevel"],
                capture_output=True,
                check=False,
                text=True,
                timeout=5,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        if result.returncode != 0 or not result.stdout.strip():
            continue
        repository = Path(result.stdout.strip()).resolve()
        if repository not in seen:
            seen.add(repository)
            repositories.append(repository)
    return repositories


def latest_commit(repository: Path) -> str:
    """Return a repository's short HEAD hash, or an empty string if unavailable."""
    try:
        result = subprocess.run(
            ["git", "-C", str(repository), "log", "-1", "--format=%h"],
            capture_output=True,
            check=False,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    if result.returncode != 0:
        return ""
    return result.stdout.strip()


def git_snapshot(start: Optional[Path] = None) -> dict[str, list[str]]:
    """Return latest commits and absolute repository paths in nested-first order."""
    repositories = discover_repositories(start)
    return {
        "last_commits": [latest_commit(repository) for repository in repositories],
        "paths": [str(repository) for repository in repositories],
    }


def _absolute_path(value: str | Path) -> str:
    return str(Path(value).expanduser().resolve())


def _project_root(path: Path) -> Optional[Path]:
    """Return the nearest filesystem ancestor that owns a Git worktree."""
    for candidate in [path, *path.parents]:
        if (candidate / ".git").exists():
            return candidate
    return None


@published
def helm_name(
    helm_log: Optional[str | Path],
    *,
    root: Optional[str | Path] = None,
    include_filename: bool = True,
) -> Optional[str]:
    """Return a stable project-relative helm name without private layout parts."""
    if helm_log is None:
        return None
    path = Path(helm_log).expanduser()
    file_name = path.name.partition(".")[0]
    if root is not None:
        project_root = Path(root).expanduser()
        if not project_root.is_absolute():
            raise ValueError("helm-name root must be absolute")
        project_root = project_root.resolve()
        path = (project_root / path).resolve()
    else:
        project_root = _project_root(path.parent)
    if project_root is not None:
        parent_parts = list(path.parent.relative_to(project_root).parts)
        name_parts = [
            part
            for part in parent_parts
            if part.casefold() not in _HELM_NAME_IGNORED_PARTS
        ]
        if include_filename or not name_parts:
            name_parts.append(file_name)
        return "_".join(name_parts) or None

    parent_parts = list(path.parent.parts)
    work_indexes = [
        index
        for index, part in enumerate(parent_parts)
        if part.casefold() == "work"
    ]
    if work_indexes:
        work_index = work_indexes[-1]
        name_parts = parent_parts[work_index + 1 :]
        if not name_parts and work_index:
            parent = parent_parts[work_index - 1]
            if parent != path.anchor and parent.casefold() not in _HELM_NAME_IGNORED_PARTS:
                name_parts = [parent]
        if include_filename or not name_parts:
            name_parts.append(file_name)
        return "_".join(part for part in name_parts if part) or None
    folder = path.parent.name
    if not folder:
        return file_name or None
    if not include_filename:
        return folder
    return f"{folder}_{file_name}" if file_name else folder


def _normalize_upd_id(value: str) -> str:
    normalized = value.strip().upper()
    if not _UPD_ID_RE.fullmatch(normalized):
        raise ValueError(f"upd-id must match UPD<number>, got {value!r}")
    return normalized


def _format_timestamp(now: Optional[datetime] = None) -> str:
    value = now or datetime.now(timezone.utc)
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace(
        "+00:00", "Z"
    )


def _status_hash(timestamp: str, helm_log: Optional[str], upd_id: Optional[str]) -> str:
    hash_input = json.dumps(
        {
            "timestamp": timestamp,
            "helm-log": helm_log,
            "upd-id": upd_id,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(hash_input.encode("utf-8")).hexdigest()[:8]


def build_status(
    start: Optional[Path] = None,
    *,
    environ: Optional[Mapping[str, str]] = None,
    now: Optional[datetime] = None,
    status_value: Optional[str] = None,
    started_from: Optional[str] = None,
    helm_log: Optional[str] = None,
    upd_id: Optional[str] = None,
    upd_line: Optional[int] = None,
    result_lines: Optional[list[int]] = None,
    hook_paths: Optional[list[str]] = None,
) -> dict[str, object]:
    """Build the JSON-serializable status payload."""
    settings = resolve_settings(start, environ)
    timestamp = _format_timestamp(now)
    git = git_snapshot(Path(helm_log).expanduser().parent if helm_log else start)
    status_hash = _status_hash(timestamp, helm_log, upd_id)
    return {
        "status": status_value,
        "upd-id": upd_id,
        "helm-name": helm_name(helm_log),
        "autocommit": settings["ITERATIVE_PROMPT_AUTOCOMMIT"],
        "trace": settings["ITERATIVE_PROMPT_TRACE"],
        "hash": status_hash,
        "timestamp": timestamp,
        "git": git,
        "started_from": started_from,
        "helm-log": helm_log,
        "upd-line": upd_line,
        "result-lines": result_lines,
        "hooks": list(hook_paths or []),
    }


def pretty_json(payload: object) -> str:
    """Render a payload as human-readable UTF-8 JSON with a final newline."""
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def compact_json(payload: object) -> str:
    """Render one JSONL record without pretty-print whitespace."""
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def normalize_status_record(record: Mapping[str, object]) -> dict[str, object]:
    """Serialize old and current records in the current canonical field order."""
    normalized = dict(record)
    helm_log = normalized.get("helm-log")
    if isinstance(helm_log, str):
        normalized["helm-name"] = helm_name(helm_log)
    output = {
        field: normalized.get(field, []) if field == "hooks" else normalized.get(field)
        for field in _STATUS_FIELD_ORDER
    }
    if "ingress" in normalized:
        output = {**{key: value for key, value in output.items() if key != "hooks"},
                  "ingress": normalized["ingress"], "hooks": output["hooks"]}
    return output


def _finish_lost_start_repositories(
    finish_record: Mapping[str, object],
    start_record: Mapping[str, object],
) -> bool:
    """Return whether a finish record lost a strict subset of its start repositories."""
    finish_git = finish_record.get("git")
    start_git = start_record.get("git")
    if not isinstance(finish_git, dict) or not isinstance(start_git, dict):
        return False
    finish_paths = finish_git.get("paths")
    start_paths = start_git.get("paths")
    if not isinstance(finish_paths, list) or not isinstance(start_paths, list):
        return False
    if not all(isinstance(path, str) for path in [*finish_paths, *start_paths]):
        return False
    return bool(start_paths) and set(finish_paths) < set(start_paths)


def rewrite_status_log(path: Path) -> int:
    """Migrate every valid JSONL record to the current status schema in place."""
    records = _read_status_records(path)
    if not records:
        return 0
    starts = {
        record["hash"]: record
        for record in records
        if record.get("status") == "start" and isinstance(record.get("hash"), str)
    }
    normalized_records = []
    for record in records:
        normalized = normalize_status_record(record)
        start_record = starts.get(record.get("started_from"))
        if (
            normalized["status"] == "finish"
            and isinstance(start_record, dict)
            and _finish_lost_start_repositories(normalized, start_record)
        ):
            normalized["git"] = start_record["git"]
        normalized_records.append(normalized)
    payload = "".join(compact_json(record) + "\n" for record in normalized_records)
    temporary_path: Optional[Path] = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            newline="\n",
            delete=False,
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
        ) as stream:
            temporary_path = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_path, path)
        temporary_path = None
    finally:
        if temporary_path is not None:
            try:
                temporary_path.unlink()
            except OSError:
                pass
    return len(records)


def _status_log_path(
    start: Optional[Path],
    environ: Optional[Mapping[str, str]],
) -> Path:
    return resolve_status_dir(start, environ) / "status.jsonl"


def _hooks_workspace(start: Optional[Path]) -> Path:
    return _start_directory(start)


def _resolve_hook_paths(start: Optional[Path], phase: str) -> list[str]:
    try:
        return _hooks_runtime.paths(
            "iterative-prompt",
            phase,
            workspace_root=_hooks_workspace(start),
        )
    except Exception as exc:  # noqa: BLE001 - hooks are optional and fail-safe
        print(f"[hooks] path resolution failed for iterative-prompt.{phase}: {exc}", file=sys.stderr)
        return []


def _run_hooks(
    start: Optional[Path],
    phase: str,
    payload: Mapping[str, object],
    hook_paths: list[str],
    correlation_id: Optional[str],
    causation_id: Optional[str],
) -> str:
    global _LAST_HOOK_OUTPUT
    if not hook_paths:
        _LAST_HOOK_OUTPUT = ""
        return ""
    try:
        _LAST_HOOK_OUTPUT = _hooks_runtime.emit(
            "iterative-prompt",
            phase,
            dict(payload),
            correlation_id=correlation_id,
            causation_id=causation_id,
            workspace_root=_hooks_workspace(start),
        )
    except Exception as exc:  # noqa: BLE001 - hooks are optional and fail-safe
        print(f"[hooks] dispatch failed for iterative-prompt.{phase}: {exc}", file=sys.stderr)
        _LAST_HOOK_OUTPUT = ""
    return _LAST_HOOK_OUTPUT


def last_hooks_output() -> str:
    return _LAST_HOOK_OUTPUT


def _append_status_record(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(compact_json(payload) + "\n")


def _read_status_records(path: Path) -> list[dict[str, object]]:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    records: list[dict[str, object]] = []
    for line in lines:
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(record, dict):
            records.append(record)
    return records


def _find_start_record(path: Path, started_from: str) -> Optional[dict[str, object]]:
    for record in reversed(_read_status_records(path)):
        if record.get("status") != "start":
            continue
        if record.get("hash") == started_from or record.get("started_from") == started_from:
            return record
    return None


def _select_upd_block(
    lines: list[str], upd_id: str, upd_line: Optional[int] = None,
) -> Optional[Block]:
    """Select one canonical occurrence; never guess between duplicate numbers."""
    number = int(_normalize_upd_id(upd_id)[3:])
    matches = [block for block in parse_blocks("".join(lines)) if block.number == number]
    if upd_line is not None:
        if upd_line < 1:
            raise ValueError("upd-line must be a positive 1-based heading coordinate")
        for block in matches:
            if block.start + 1 == upd_line:
                return block
        raise ValueError(f"UPD{number} is not a canonical heading at line {upd_line}")
    if len(matches) > 1:
        raise ValueError(f"ambiguous UPD{number}; use --upd-line from prompt-index")
    return matches[0] if matches else None


def _find_upd_coordinates(
    path: Path,
    upd_id: str,
    *,
    missing_at_end: bool,
    upd_line: Optional[int] = None,
) -> tuple[int, list[int]]:
    """Return the 1-based UPD header and RESULT lines for one prompt block."""
    if not path.is_file():
        raise FileNotFoundError(f"helm-log not found: {path}")

    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    except OSError as exc:
        raise OSError(f"could not read helm-log: {path}") from exc

    normalized_id = _normalize_upd_id(upd_id)
    block = _select_upd_block(lines, normalized_id, upd_line)
    if block is None:
        if missing_at_end:
            return len(lines) + 1, []
        raise ValueError(f"UPD header not found in {path}: {normalized_id}")
    return block.start + 1, [result.start + 1 for result in block.results]


def _track_helm_log(
    path: Path,
    upd_id: str,
    start_hash: str,
    finish_hash: str,
    *,
    upd_line: Optional[int] = None,
) -> None:
    """Delegate every heading mutation to the shared writer boundary."""
    Editor.read(path).track(int(_normalize_upd_id(upd_id)[3:]), start_hash, finish_hash, line=upd_line)


def _check_request_hash(
    helm_log: str | Path,
    upd_id: str,
    expected: str,
    upd_line: Optional[int],
) -> None:
    """Reject an unacknowledged request without duplicating reader hash semantics."""
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("request-hash must be a 64-character lowercase SHA256 digest")
    actual = read_request_hash(str(helm_log), int(_normalize_upd_id(upd_id)[3:]), upd_line=upd_line)
    if actual != expected:
        raise ValueError("request changed; reload the selected UPD through index and process amendments before finishing")


def start_status(
    start: Optional[Path],
    helm_log: str | Path,
    upd_id: str,
    *,
    environ: Optional[Mapping[str, str]] = None,
    now: Optional[datetime] = None,
    upd_line: Optional[int] = None,
    ingress: Optional[dict] = None,
) -> dict[str, object]:
    """Create and optionally persist a start record for one UPD."""
    normalized_upd_id = _normalize_upd_id(upd_id)
    absolute_helm_log = _absolute_path(helm_log)
    target_line, _ = _find_upd_coordinates(
        Path(absolute_helm_log),
        normalized_upd_id,
        missing_at_end=True,
        upd_line=upd_line,
    )
    hook_paths = _resolve_hook_paths(start, "start")
    payload = build_status(
        start,
        environ=environ,
        now=now,
        status_value="start",
        helm_log=absolute_helm_log,
        upd_id=normalized_upd_id,
        upd_line=target_line,
        hook_paths=hook_paths,
    )
    if ingress is not None:
        payload = {**{key: value for key, value in payload.items() if key != "hooks"},
                   "ingress": ingress, "hooks": payload["hooks"]}
    _run_hooks(start, "start", payload, hook_paths, str(payload["hash"]), None)
    payload["upd-line"], _ = _find_upd_coordinates(
        Path(absolute_helm_log),
        normalized_upd_id,
        missing_at_end=True,
        upd_line=upd_line,
    )
    if payload["trace"]:
        _append_status_record(_status_log_path(start, environ), payload)
    return payload


def finish_status(
    start: Optional[Path],
    started_from: str,
    *,
    helm_log: Optional[str | Path] = None,
    environ: Optional[Mapping[str, str]] = None,
    now: Optional[datetime] = None,
    upd_line: Optional[int] = None,
    request_hash: Optional[str] = None,
    upd_id: Optional[str] = None,
) -> dict[str, object]:
    """Finish a tracked UPD using its recorded or explicitly relocated helm log."""
    log_path = _status_log_path(start, environ)
    if not resolve_settings(start, environ)["ITERATIVE_PROMPT_TRACE"]:
        if request_hash is not None:
            if helm_log is None or upd_id is None:
                raise ValueError("guarded finish with trace disabled requires --helm-log and --upd-id")
            _check_request_hash(helm_log, upd_id, request_hash, upd_line)
        hook_paths = _resolve_hook_paths(start, "finish")
        payload = build_status(
            start,
            environ=environ,
            now=now,
            status_value="finish",
            started_from=started_from,
            hook_paths=hook_paths,
        )
        _run_hooks(start, "finish", payload, hook_paths, started_from, started_from)
        if request_hash is not None:
            _check_request_hash(helm_log, upd_id, request_hash, upd_line)
        return payload

    start_record = _find_start_record(log_path, started_from)
    if start_record is None:
        raise ValueError(f"start record not found for hash {started_from!r}: {log_path}")
    recorded_helm_log = start_record.get("helm-log")
    requested_upd_id = upd_id
    upd_id = start_record.get("upd-id")
    if not isinstance(recorded_helm_log, str) or not isinstance(upd_id, str):
        raise ValueError(f"start record is missing helm-log or upd-id: {started_from!r}")
    if request_hash is not None and requested_upd_id is not None and _normalize_upd_id(requested_upd_id) != upd_id:
        raise ValueError("finish upd-id does not match its start record")
    resolved_helm_log = _absolute_path(helm_log) if helm_log is not None else recorded_helm_log

    target_line = upd_line
    if target_line is None:
        # A unique number survives preamble edits and relocation. Duplicate
        # numbers require the recorded occurrence; stale coordinates fail.
        content = Path(resolved_helm_log).read_text(encoding="utf-8", errors="replace")
        matches = [block for block in parse_blocks(content) if block.number == int(upd_id[3:])]
        if len(matches) > 1:
            recorded_line = start_record.get("upd-line")
            if not isinstance(recorded_line, int):
                raise ValueError(f"ambiguous {upd_id}; use --upd-line from prompt-index")
            target_line = recorded_line
    target_line, _ = _find_upd_coordinates(
        Path(resolved_helm_log), upd_id, missing_at_end=False, upd_line=target_line,
    )
    if request_hash is not None:
        _check_request_hash(resolved_helm_log, upd_id, request_hash, target_line)

    hook_paths = _resolve_hook_paths(start, "finish")
    payload = build_status(
        start,
        environ=environ,
        now=now,
        status_value="finish",
        started_from=started_from,
        helm_log=resolved_helm_log,
        upd_id=upd_id,
        hook_paths=hook_paths,
    )
    _track_helm_log(
        Path(resolved_helm_log), upd_id, started_from, str(payload["hash"]),
        upd_line=target_line,
    )
    _run_hooks(start, "finish", payload, hook_paths, started_from, started_from)
    if request_hash is not None:
        _check_request_hash(resolved_helm_log, upd_id, request_hash, target_line)
    upd_line, result_lines = _find_upd_coordinates(
        Path(resolved_helm_log),
        upd_id,
        missing_at_end=False,
        upd_line=target_line,
    )
    payload["upd-line"] = upd_line
    payload["result-lines"] = result_lines
    _append_status_record(log_path, payload)
    return payload


@published
def get_current_status(cwd: str = ".") -> dict[str, object]:
    """Resolve current lifecycle settings and repository snapshot without writing."""
    return build_status(Path(cwd).expanduser())


@published
def start_prompt_status(
    helm_log: str,
    upd_id: str,
    *,
    cwd: str = ".",
    upd_line: int | None = None,
    ingress: dict[str, object] | None = None,
) -> dict[str, object]:
    """Record lifecycle start for one canonical UPD; may run configured start hooks."""
    return start_status(Path(cwd).expanduser(), helm_log, upd_id,
                        upd_line=upd_line, ingress=ingress)


@published
def finish_prompt_status(
    started_from: str,
    *,
    cwd: str = ".",
    helm_log: str | None = None,
    upd_line: int | None = None,
    request_hash: str | None = None,
    upd_id: str | None = None,
) -> dict[str, object]:
    """Record finish/tracking, optionally refusing an unprocessed request amendment."""
    return finish_status(Path(cwd).expanduser(), started_from,
                         helm_log=helm_log, upd_line=upd_line,
                         request_hash=request_hash, upd_id=upd_id)


@published
def migrate_prompt_status_log(cwd: str = ".") -> dict[str, object]:
    """Explicitly migrate the configured status journal and return its record count."""
    status_path = _status_log_path(Path(cwd).expanduser(), None)
    count = rewrite_status_log(status_path)
    return {"status": "migrate", "upd-id": None, "helm-name": None, "records": count}


def main(argv: list[str] | None = None) -> int:
    global _LAST_HOOK_OUTPUT
    _LAST_HOOK_OUTPUT = ""
    parser = argparse.ArgumentParser(description=__doc__)
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument("--start", action="store_true", help="Record the start of an UPD.")
    operation.add_argument("--finish", action="store_true", help="Record the finish of an UPD.")
    operation.add_argument("--migrate", action="store_true", help="Rewrite status.jsonl using the current field schema.")
    parser.add_argument(
        "--cwd",
        type=Path,
        default=None,
        help="Launch workspace used for status output and nested git lookup (default: cwd).",
    )
    parser.add_argument(
        "--helm-log",
        dest="helm_log",
        default=None,
        help="Helm log for --start, or its explicit relocated path for --finish.",
    )
    parser.add_argument("--upd-id", "--upd_id", dest="upd_id", default=None)
    message = parser.add_mutually_exclusive_group()
    message.add_argument("--message", help="Start by routing/capturing this exact chat text through prompt-write.")
    message.add_argument("--message-file", type=Path, help="UTF-8 chat text file; exact bytes are decoded without newline rewriting.")
    parser.add_argument("--cli", action="store_true", help="Require go when selecting message work.")
    parser.add_argument("--upd-line", type=int, default=None,
                        help="Positive 1-based canonical UPD heading coordinate; required for duplicate numbers.")
    parser.add_argument("--started-from", "--started_from", dest="started_from", default=None)
    parser.add_argument("--request-hash", help="For --finish, require the last processed request SHA256 from index.")
    args = parser.parse_args(argv)
    if args.request_hash is not None and not args.finish:
        parser.error("--request-hash is only valid with --finish")
    try:
        if args.start:
            if args.message is not None or args.message_file is not None:
                if args.helm_log is None:
                    parser.error("--message requires --helm-log")
                text = args.message if args.message is not None else args.message_file.read_bytes().decode("utf-8")
                decision = route_prompt(args.helm_log, text, line=args.upd_line, cli=args.cli)
                args.upd_id = f"UPD{decision['upd']}"
                args.upd_line = decision["upd_line"]
            else:
                decision = None
            if args.helm_log is None or args.upd_id is None:
                parser.error("--start requires --helm-log and --upd-id")
            payload = start_prompt_status(args.helm_log, args.upd_id, cwd=str(args.cwd or "."),
                                          upd_line=args.upd_line, ingress=decision)
        elif args.finish:
            if args.started_from is None:
                parser.error("--finish requires --started-from")
            payload = finish_prompt_status(args.started_from, cwd=str(args.cwd or "."),
                                           helm_log=args.helm_log, upd_line=args.upd_line,
                                           request_hash=args.request_hash, upd_id=args.upd_id)
        elif args.migrate:
            payload = migrate_prompt_status_log(str(args.cwd or "."))
        else:
            payload = get_current_status(str(args.cwd or "."))
    except (FileNotFoundError, OSError, ValueError) as exc:
        parser.exit(2, f"status: {exc}\n")
    sys.stdout.write(pretty_json(payload))
    if _LAST_HOOK_OUTPUT:
        sys.stdout.write("\n" + _LAST_HOOK_OUTPUT + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
