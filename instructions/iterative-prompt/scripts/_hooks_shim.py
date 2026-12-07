"""Optional hooks-brick bridge for brick consumers."""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from typing import Any, Optional


def _local_setting(name: str) -> Optional[str]:
    value = os.environ.get(name)
    if value:
        return value
    here = Path(__file__).resolve().parent
    for ancestor in (here, *here.parents):
        path = ancestor / ".env"
        if not path.is_file():
            continue
        for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, candidate = line.partition("=")
            if key.strip() == name:
                return candidate.strip().strip("\"'")
        break
    return None


def _find_hooks_brick() -> Optional[Path]:
    override = _local_setting("DARK_FACTORY_HOOKS_BRICK")
    if override:
        candidate = Path(override).expanduser().resolve()
        if candidate.is_dir():
            candidate = candidate / "scripts" / "hooks.py"
        if candidate.is_file():
            return candidate
    here = Path(__file__).resolve().parent
    for ancestor in (here, *here.parents):
        candidate = ancestor / "hooks" / "scripts" / "hooks.py"
        if candidate.is_file():
            return candidate
    return None


def _load_module(path: Path) -> Any:
    module_name = "_dark_factory_hooks_runtime"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"could not load hooks brick: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


class _NullHooks:
    def paths(self, brick: str, phase: str, *, workspace_root: Optional[Path] = None) -> list[str]:
        return []

    def emit(self, brick: str, phase: str, payload: Any, **kwargs: Any) -> str:
        return ""


class _HooksFacade:
    def __init__(self) -> None:
        self._module: Any = None
        self._path = _find_hooks_brick()
        self._warned = False

    def _runner(self, workspace_root: Optional[Path]) -> Any:
        if self._module is None:
            if self._path is not None:
                try:
                    self._module = _load_module(self._path)
                except Exception as exc:  # noqa: BLE001 - optional dependency must be fail-safe
                    print(f"[hooks] could not load hooks brick {self._path}: {exc}", file=sys.stderr)
                    self._path = None
            if not self._warned:
                if self._module is None:
                    print("[hooks] hooks brick not found; skipping optional dispatch", file=sys.stderr)
                    self._warned = True
            if self._module is None:
                return _NullHooks()
        if workspace_root is None:
            return self._module.hooks
        environment = dict(os.environ)
        for name in ("DARK_FACTORY_HOOKS", "DARK_FACTORY_HOOK_DEPTH", "DARK_FACTORY_HOOKS_CONFIG_DIR"):
            if not environment.get(name):
                local_value = _local_setting(name)
                if local_value:
                    environment[name] = local_value
        return self._module.HookRunner(workspace_root=workspace_root, environment=environment)

    def paths(self, brick: str, phase: str, *, workspace_root: Optional[Path] = None) -> list[str]:
        try:
            return self._runner(workspace_root).paths(brick, phase)
        except Exception as exc:  # noqa: BLE001 - optional dependency must be fail-safe
            print(f"[hooks] path resolution failed for {brick}.{phase}: {exc}", file=sys.stderr)
            return []

    def emit(
        self,
        brick: str,
        phase: str,
        payload: Any,
        *,
        correlation_id: Optional[str] = None,
        causation_id: Optional[str] = None,
        workspace_root: Optional[Path] = None,
    ) -> str:
        try:
            return self._runner(workspace_root).emit(
                brick,
                phase,
                payload,
                correlation_id=correlation_id,
                causation_id=causation_id,
            )
        except Exception as exc:  # noqa: BLE001 - optional dependency must be fail-safe
            print(f"[hooks] dispatch failed for {brick}.{phase}: {exc}", file=sys.stderr)
            return ""


hooks = _HooksFacade()