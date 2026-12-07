"""Follows ./{{BASE}}/brick/contract/sub-skill/contract/sub-skill.md."""

import argparse
from base64 import b64encode
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from hashlib import sha256
from html import escape
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
from time import perf_counter
from types import SimpleNamespace
from typing import Any

import yaml


_tool = Path(__file__).resolve()
_skill = _tool.parents[1]
_local_scripts = _skill.parent
_locator_error = None
try:
    _path = _local_scripts.parent.parent / "brick/scripts/locator/scripts/tool.py"
    _spec = importlib.util.spec_from_file_location("_brick_locator", _path)
    _locator = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_locator)
    paths, published = _locator.locate(_tool), _locator.published
except Exception as error:  # Optional infrastructure only.
    _locator_error = error
    paths = SimpleNamespace(subskill_root=_skill, brick_scripts=_local_scripts)
    published = lambda function: function

FORMATS = ("html", "json", "markdown", "raw", "yaml")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
HTML_UNSAFE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


class AssemblyError(ValueError):
    """Invalid or ambiguous assembly input."""


class ConfigLoader(yaml.SafeLoader):
    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict[str, Any]:
        values = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in values:
                raise AssemblyError(f"line {key_node.start_mark.line + 1}: invalid or duplicate mapping key")
            values[key] = self.construct_object(value_node, deep=deep)
        return values


@dataclass(frozen=True)
class Candidate:
    id: str
    profile: str
    source: str
    priority: int
    weight: int
    compact: str
    order: int
    placement: str


@dataclass(frozen=True)
class Assembly:
    text: str
    report: dict[str, Any]


def _object(value: Any, label: str, keys: set[str] | None = None) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise AssemblyError(f"{label} must be a mapping")
    if keys is not None and (unknown := value.keys() - keys):
        raise AssemblyError(f"{label}: unknown keys: {', '.join(sorted(unknown))}")
    return value


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise AssemblyError(f"{label} must be a nonempty string without NUL")
    return value


def _name(value: Any, label: str) -> str:
    if not NAME.fullmatch(_text(value, label)):
        raise AssemblyError(f"{label} must be an identifier (letters, digits, dot, underscore or hyphen)")
    return value


def _integer(value: Any, label: str, *, nonnegative: bool = False) -> int:
    if type(value) is not int or (nonnegative and value < 0):
        raise AssemblyError(f"{label} must be {'a nonnegative' if nonnegative else 'an'} integer")
    return value


def _format(value: Any, label: str) -> str:
    if value not in FORMATS:
        raise AssemblyError(f"{label} must be one of: {', '.join(FORMATS)}")
    return value


def _placement(value: Any, label: str) -> str:
    value = _text(value, label)
    if value in ("start", "end"):
        return value
    parts = value.split(":")
    if len(parts) not in (3, 4) or parts[0] not in ("before", "after"):
        raise AssemblyError(f"{label}: invalid placement {value!r}")
    if len(parts) == 4 and (parts[1] == "artifact" or parts[3] not in ("first", "last")):
        raise AssemblyError(f"{label}: invalid endpoint in {value!r}")
    if parts[1] in ("artifact", "profile"):
        _name(parts[2], label)
    elif parts[1] == "priority" and re.fullmatch(r"0|[1-9][0-9]*", parts[2]):
        pass
    else:
        raise AssemblyError(f"{label}: invalid anchor in {value!r}")
    return value


def _config(raw: bytes) -> tuple[dict[str, list[Candidate]], set[str], dict[str, tuple[str, int]]]:
    root = _object(yaml.load(raw.decode("utf-8-sig"), Loader=ConfigLoader), "config", {"profiles", "unique_ids"})
    unique_ids = root.get("unique_ids", [])
    if not isinstance(unique_ids, list):
        raise AssemblyError("unique_ids must be a list")
    unique = {_name(value, "unique_ids entry") for value in unique_ids}
    if len(unique) != len(unique_ids):
        raise AssemblyError("unique_ids must not repeat IDs")
    profiles = {}
    formats = {}
    for name, value in _object(root.get("profiles"), "profiles").items():
        _name(name, "profile name")
        spec = _object(value, f"profile {name}", {"artifacts", "format", "format_weight"})
        if "format" in spec:
            formats[name] = (
                _format(spec["format"], f"{name}.format"),
                _integer(spec.get("format_weight", 0), f"{name}.format_weight"),
            )
        elif "format_weight" in spec:
            raise AssemblyError(f"{name}.format_weight requires format")
        artifacts = spec.get("artifacts", [])
        if not isinstance(artifacts, list):
            raise AssemblyError(f"{name}.artifacts must be a list")
        profiles[name] = []
        for index, value in enumerate(artifacts, 1):
            label = f"{name}.artifacts[{index}]"
            item = _object(value, label, {"id", "source", "priority", "weight", "compact", "order", "placement"})
            compact = item.get("compact", "auto")
            if compact not in ("auto", "never", "superseded"):
                raise AssemblyError(f"{label}.compact must be auto, never or superseded")
            profiles[name].append(Candidate(
                _name(item.get("id"), f"{label}.id"), name,
                _text(item.get("source"), f"{label}.source"),
                _integer(item.get("priority", 0), f"{label}.priority", nonnegative=True),
                _integer(item.get("weight", 0), f"{label}.weight"), compact,
                _integer(item.get("order", 0), f"{label}.order"),
                _placement(item.get("placement", "end"), f"{label}.placement"),
            ))
    if "main" not in profiles:
        raise AssemblyError("config must define the main profile")
    return profiles, unique, formats


def _selected_format(
    requested: str | None, active: list[str], formats: dict[str, tuple[str, int]],
) -> tuple[str, dict[str, Any]]:
    options = [
        {"profile": profile, "format": formats[profile][0], "weight": formats[profile][1]}
        for profile in active if profile in formats
    ]
    if requested is not None:
        return _format(requested, "format override"), {"via": "override", "candidates": options}
    if not options:
        return "html", {"via": "default", "candidates": options}
    weight = max(option["weight"] for option in options)
    winners = [option for option in options if option["weight"] == weight]
    if len({option["format"] for option in winners}) > 1:
        raise AssemblyError("format weight tie across profiles: " + ", ".join(item["profile"] for item in winners))
    return winners[0]["format"], {"via": "profiles", "weight": weight, "candidates": options}


def _select(
    items: list[Candidate], unique: set[str],
) -> tuple[list[int], dict[int, int]]:
    groups = defaultdict(list)
    for index, item in enumerate(items):
        if item.id in unique:
            groups[item.id].append(index)
    excluded = {}
    for name, group in groups.items():
        highest = max(items[index].weight for index in group)
        winners = [index for index in group if items[index].weight == highest]
        if len(winners) != 1:
            labels = ", ".join(f"{items[index].profile} (candidate {index + 1})" for index in winners)
            raise AssemblyError(f"artifact {name!r} has a weight tie at {highest}: {labels}")
        excluded.update((index, winners[0]) for index in group if index != winners[0])
    return [index for index in range(len(items)) if index not in excluded], excluded


def _arrange(items: list[Candidate], selected: list[int]) -> list[int]:
    anchors = defaultdict(list)
    slots = defaultdict(list)
    for index in selected:
        item = items[index]
        anchors["artifact", item.id].append(index)
        anchors["profile", item.profile].append(index)
        anchors["priority", str(item.priority)].append(index)
    for index in selected:
        item = items[index]
        if item.placement in ("start", "end"):
            slots[item.placement, None].append(index)
            continue
        side, kind, value, *endpoint = item.placement.split(":")
        targets = anchors[kind, value]
        if not targets or (kind == "artifact" and len(targets) != 1):
            raise AssemblyError(f"{item.profile}/{item.id}: missing or ambiguous anchor {item.placement!r}")
        first = endpoint[0] == "first" if endpoint else side == "before"
        target = targets[0] if first else targets[-1]
        slots[side, target].append(index)
    for siblings in slots.values():
        siblings.sort(key=lambda i: (items[i].order, i))
    # Each candidate belongs to exactly one slot. A cycle cannot reach either root.
    pending = [(False, i) for i in reversed(slots["start", None] + slots["end", None])]
    result = []
    while pending:
        emit, index = pending.pop()
        if emit:
            result.append(index)
        else:
            pending.extend((False, i) for i in reversed(slots["after", index]))
            pending.append((True, index))
            pending.extend((False, i) for i in reversed(slots["before", index]))
    if len(result) != len(selected):
        labels = ", ".join(f"{items[i].profile}/{items[i].id}" for i in sorted(set(selected) - set(result)))
        raise AssemblyError(f"cyclic placement leaves artifacts unreachable: {labels}")
    return result


def _rebase_links(content: str, source: Path, destination: Path) -> str:
    pattern = (
        r"(?m)^[ \t]{0,3}(`{3,}|~{3,})[^\n]*\n[\s\S]*?^[ \t]{0,3}\1[ \t]*$"
        r"|`+[^`\n]+`+|(?P<link>!?\[[^\]\n]*\]\()(?P<target>[^\s()<>]+)(?=\))"
    )

    def replace(match: re.Match[str]) -> str:
        target = match["target"]
        if target is None or re.match(r"^(?:[/\\#?]|[a-zA-Z][a-zA-Z0-9+.-]*:)", target):
            return match[0]
        path, *suffix = re.split(r"(?=[?#])", target, maxsplit=1)
        relative = Path(os.path.relpath(source.parent / path, destination)).as_posix()
        return match["link"] + relative + "".join(suffix)

    return re.sub(pattern, replace, content)


def _render(artifacts: list[dict[str, Any]], output_format: str, link_base: Path | None) -> str:
    if output_format == "raw":
        blocks = []
        for row in artifacts:
            if row["encoding"] != "utf-8":
                raise AssemblyError(f"raw format requires UTF-8 text: {row['resolved_path']}")
            content = row["content"].replace("\r\n", "\n").strip("\n")
            if link_base is not None:
                content = _rebase_links(content, Path(row["resolved_path"]), link_base)
            blocks.append(content)
        return "\n\n".join(blocks) + "\n" if blocks else ""
    if output_format == "json":
        return json.dumps({"artifacts": artifacts}, ensure_ascii=False, indent=2) + "\n"
    if output_format == "yaml":
        return yaml.safe_dump({"artifacts": artifacts}, sort_keys=False, allow_unicode=True)
    if output_format == "html":
        blocks = []
        for row in artifacts:
            attrs = " ".join(
                f'{key.replace("_", "-")}="{escape(str(value), quote=True)}"'
                for key, value in row.items() if key != "content"
            )
            content = escape(row["content"], quote=False).replace("\r", "&#13;")
            blocks.append(f"<artifact {attrs}>\n{content}\n</artifact>\n")
        return "<context>\n" + "".join(blocks) + "</context>\n"
    blocks = []
    for row in artifacts:
        metadata = {key: value for key, value in row.items() if key != "content"}
        content = row["content"]
        fence = "`" * max(4, 1 + max(map(len, re.findall(r"`+", content)), default=0))
        language = "md" if row["encoding"] == "utf-8" else "base64"
        newline = "" if content.endswith("\n") else "\n"
        blocks.append(
            "<!-- artifact -->\n```yaml\n"
            + yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True)
            + f"```\n{fence}{language}\n{content}{newline}{fence}\n"
        )
    return "\n".join(blocks)


def _snapshot(path: Path) -> tuple[str, str, str]:
    try:
        if not path.is_file():
            raise AssemblyError(f"artifact is not a regular file: {path}")
        raw = path.read_bytes()
    except OSError as error:
        raise AssemblyError(f"cannot read artifact {path}: {error}") from error
    digest = sha256(raw).hexdigest()
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        pass
    else:
        if not HTML_UNSAFE.search(content):
            return digest, "utf-8", content
    return digest, "base64", b64encode(raw).decode("ascii")


@published
def assemble(
    config: str | Path = "context-assembler.yaml", *,
    profiles: Sequence[str] = (), format_override: str | None = None,
    link_base: str | Path | None = None,
) -> Assembly:
    """Return rendered text and a provenance report from one assembly run."""
    config_path = Path(config).resolve()
    try:
        if not config_path.is_file():
            raise AssemblyError("configuration is not a regular file")
        raw = config_path.read_bytes()
        definitions, unique, formats = _config(raw)
    except (OSError, ValueError, yaml.YAMLError) as error:
        raise AssemblyError(f"{config_path}: {error}") from error
    if isinstance(profiles, str):
        raise AssemblyError("profiles must be a sequence of names, not a string")
    requested = [_name(profile, "requested profile") for profile in profiles]
    if len(requested) != len(set(requested)):
        raise AssemblyError("requested profiles must not repeat")
    active = ["main", *(profile for profile in requested if profile != "main")]
    for profile in active:
        if profile not in definitions:
            raise AssemblyError(f"{config_path}: unknown profile {profile!r}")

    output_format, format_decision = _selected_format(format_override, active, formats)
    if link_base is not None and output_format != "raw":
        raise AssemblyError("link_base requires raw format")
    destination = Path(link_base).resolve() if link_base is not None else None
    items = [item for profile in active for item in definitions[profile]]
    selected, excluded = _select(items, unique)
    arranged = _arrange(items, selected)
    positions = {index: position for position, index in enumerate(arranged)}
    snapshots = {}
    trace = []
    rendered = {}
    for index, item in enumerate(items):
        path = (config_path.parent / item.source).resolve()
        metadata = {
            "candidate": index + 1, "id": item.id, "profile": item.profile,
            "source": item.source, "resolved_path": str(path),
            "priority": item.priority, "weight": item.weight, "compact": item.compact,
            "order": item.order, "placement": item.placement,
        }
        if index in excluded:
            trace.append({**metadata, "status": "excluded", "reason": "lower-weight", "winner": excluded[index] + 1})
            continue
        if path not in snapshots:
            snapshots[path] = _snapshot(path)
        digest, encoding, content = snapshots[path]
        metadata.update(sha256=digest, encoding=encoding, position=positions[index])
        trace.append({**metadata, "status": "included"})
        rendered[index] = {**metadata, "content": content}
    text = _render([rendered[index] for index in arranged], output_format, destination)
    report = {
        "schema_version": 1, "config": str(config_path), "config_sha256": sha256(raw).hexdigest(),
        "profiles": active, "format": output_format, "format_decision": format_decision,
        "artifact_order": [index + 1 for index in arranged], "candidates": trace,
        "output_sha256": sha256(text.encode("utf-8")).hexdigest(),
    }
    if destination is not None:
        report["link_base"] = str(destination)
    fingerprint = json.dumps(report, sort_keys=True, ensure_ascii=True).encode("ascii")
    return Assembly(text, {"assembly_id": sha256(fingerprint).hexdigest(), **report})


def _write(path: Path, text: str) -> None:
    temp = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temp = Path(handle.name)
            handle.write(text.encode("utf-8"))
        temp.replace(path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compose documents from explicit configuration profiles.")
    parser.add_argument("command", nargs="?", choices=("assemble", "explain"), default="assemble")
    parser.add_argument("--config", type=Path, default=Path("context-assembler.yaml"), help="YAML configuration")
    parser.add_argument("--profile", help="comma-separated profiles; main is always first")
    parser.add_argument("--format", choices=FORMATS, help="override profile format selection")
    parser.add_argument("--link-base", type=Path, help="rebase simple relative links in raw output to this directory")
    destinations = parser.add_mutually_exclusive_group()
    destinations.add_argument("--file", type=Path, help="write the rendered context instead of stdout")
    destinations.add_argument("--explain", action="store_true", help="print the report instead of context")
    parser.add_argument("--explain-file", type=Path, help="also save the JSON report from exactly this run")
    parser.add_argument("--strict", action="store_true", help="structural validation is always strict")
    parser.add_argument("--trace", action="store_true", help="emit one diagnostic JSON record to stderr")
    args = parser.parse_args(argv)
    started = perf_counter()
    event: dict[str, Any] = {"schema_version": 1, "operation": args.command}
    try:
        if args.command == "explain" and (args.file or args.explain_file):
            raise AssemblyError("explain writes only to stdout; use --explain-file with assemble")
        output = args.file.absolute() if args.file is not None else None
        report_path = args.explain_file.absolute() if args.explain_file is not None else None
        touched = [args.config.resolve(), *(path.resolve() for path in (output, report_path) if path is not None)]
        if len(set(touched)) != len(touched):
            raise AssemblyError("config, output and report paths must be distinct")
        profiles = () if args.profile is None else tuple(part.strip() for part in args.profile.split(","))
        event.update(config=str(touched[0]), requested_profiles=profiles, format_override=args.format)
        result = assemble(args.config, profiles=profiles, format_override=args.format, link_base=args.link_base)
        event["assembly"] = result.report
        report = json.dumps(result.report, ensure_ascii=False, indent=2) + "\n"
        if report_path is not None:
            if str(report_path.resolve()) in {item["resolved_path"] for item in result.report["candidates"]}:
                raise AssemblyError("report path must not overwrite an artifact source")
            _write(report_path, report)
        if output is not None:
            _write(output, result.text)
        else:
            text = report if args.explain or args.command == "explain" else result.text
            sys.stdout.buffer.write(text.encode("utf-8"))
            sys.stdout.buffer.flush()
        event["status"] = "ok"
        return 0
    except (OSError, ValueError) as error:
        event.update(status="error", error_type=type(error).__name__)
        print(f"tool.py: {error}", file=sys.stderr)
        return 2
    finally:
        if args.trace:
            event["elapsed_ms"] = round((perf_counter() - started) * 1000)
            print(json.dumps(event), file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
