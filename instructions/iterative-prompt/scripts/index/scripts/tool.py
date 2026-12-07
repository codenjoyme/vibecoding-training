"""Canonical prompt-index API and CLI; follows ./{{BASE}}/brick/contract/sub-skill/contract/sub-skill.md.

Import from ``index.scripts.tool`` or run this file as the nested skill's CLI.
"""
from __future__ import annotations

import argparse
import importlib.util
import io
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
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

UPD_HEADER_RE = re.compile(r"^##[ \t]+UPD([0-9]+)\b")
RESULT_HEADER_RE = re.compile(r"^###[ \t]+RESULT\b")
FENCE_OPEN_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})")
FENCE_CLOSE_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})[ \t]*$")
GO_MARKER_RE = re.compile(r"(?:^|\s)go\s*$")
TRACKING_RE = re.compile(r"\((?:tracked|tracking):[^)\r\n]*\)")
REFERENCE_RE = re.compile(r"(?<![\w])upd([0-9]+)(?![\w])", re.IGNORECASE)
STATE_RE = re.compile(r"\[(in-progress|blocked|placeholder|complete)\]")


@dataclass(frozen=True)
class Result:
    start: int
    end: int
    text: str


@dataclass(frozen=True)
class Block:
    number: int
    start: int
    end: int
    text: str
    request: str
    results: tuple[Result, ...]
    has_go: bool
    heading: str = ""
    suffix: str = ""
    tags: tuple[str, ...] = ()
    tracking: tuple[str, ...] = ()

    @property
    def state(self) -> str:
        if not self.results:
            return "pending"
        if self.body == "(пусто)" and all(not result.text.partition("\n")[2].strip() for result in self.results):
            return "placeholder"
        marker = STATE_RE.search(self.results[-1].text.splitlines()[0])
        if not marker or marker[1] == "complete":
            return "done"
        return marker[1]

    @property
    def completed(self) -> bool:
        return self.state == "done"

    @property
    def body(self) -> str:
        return self.request.partition("\n")[2].strip()

    @property
    def request_hash(self) -> str:
        """Hash request content, independent of headings, outcomes and separators."""
        body = self.request.replace("\r\n", "\n").replace("\r", "\n").partition("\n")[2].strip()
        return sha256(body.encode("utf-8")).hexdigest()


def _scan_fences(lines: list[str]) -> tuple[set[int], bool]:
    indexes: set[int] = set()
    active: tuple[str, int] | None = None
    for index, line in enumerate(lines):
        content = line.rstrip("\r\n")
        if active:
            indexes.add(index)
            closing = FENCE_CLOSE_RE.match(content)
            if closing and closing[1][0] == active[0] and len(closing[1]) >= active[1]:
                active = None
        else:
            opening = FENCE_OPEN_RE.match(content)
            if opening:
                active = (opening[1][0], len(opening[1]))
                indexes.add(index)
    return indexes, active is not None


def _fenced_line_indexes(lines: list[str]) -> set[int]:
    return _scan_fences(lines)[0]


def has_open_fence(text: str) -> bool:
    return _scan_fences(text.splitlines(keepends=True))[1]


def has_terminal_go(text: str) -> bool:
    lines = text.splitlines(keepends=True)
    last = next((i for i in range(len(lines) - 1, -1, -1) if lines[i].strip()), None)
    return last is not None and last not in _fenced_line_indexes(lines) and bool(GO_MARKER_RE.search(text))


def ensure_terminal_go(text: str) -> str:
    return text if has_terminal_go(text) else f"{text}\n\ngo"


def split_request_results(text: str) -> tuple[str, list[str]]:
    lines = text.splitlines(keepends=True)
    fenced = _fenced_line_indexes(lines)
    starts = [i for i, line in enumerate(lines) if i not in fenced and RESULT_HEADER_RE.match(line)]
    if not starts:
        return text.strip(), []
    bounds = starts + [len(lines)]
    return "".join(lines[:starts[0]]).rstrip(), [
        "".join(lines[bounds[i]:bounds[i + 1]]).strip() for i in range(len(starts))
    ]


def parse_blocks(text: str) -> list[Block]:
    lines = text.splitlines(keepends=True)
    fenced = _fenced_line_indexes(lines)
    starts = [(i, match) for i, line in enumerate(lines)
              if i not in fenced and (match := UPD_HEADER_RE.match(line))]
    blocks = []
    for index, (start, match) in enumerate(starts):
        end = starts[index + 1][0] - 1 if index + 1 < len(starts) else len(lines) - 1
        result_starts = [i for i in range(start + 1, end + 1)
                         if i not in fenced and RESULT_HEADER_RE.match(lines[i])]
        bounds = result_starts + [end + 1]
        results = tuple(Result(i, bounds[k + 1] - 1, "".join(lines[i:bounds[k + 1]]).strip())
                        for k, i in enumerate(result_starts))
        original = "".join(lines[start:end + 1])
        request, _ = split_request_results(original)
        heading = lines[start].rstrip("\r\n")
        raw_suffix = heading[match.end():].strip()
        suffix = TRACKING_RE.sub("", raw_suffix).strip(" ,\t")
        blocks.append(Block(
            int(match[1]), start, end, original, request, results, has_terminal_go(request),
            heading, suffix, tuple(re.findall(r"~([^~\r\n]+)~", suffix)),
            tuple(TRACKING_RE.findall(raw_suffix)),
        ))
    return blocks


def references(text: str) -> tuple[int, ...]:
    """Case-insensitive whole-token references, unique in first-mention order."""
    return tuple(dict.fromkeys(int(match[1]) for match in REFERENCE_RE.finditer(text)))


def reference_only(text: str) -> bool:
    """One bare reference with Markdown punctuation or the explicit sym: prefix."""
    return bool(re.fullmatch(r"[\s#`*_\[\]()]*?(?:sym:)?upd[0-9]+[\s`*_\[\]().!]*", text, re.IGNORECASE))


@dataclass(frozen=True)
class Document:
    path: Path
    raw: bytes
    text: str
    blocks: tuple[Block, ...]

    @classmethod
    def read(cls, path: str | Path) -> Document:
        resolved = Path(path).expanduser().resolve()
        raw = resolved.read_bytes()
        text = raw.decode("utf-8-sig")
        return cls(resolved, raw, text, tuple(parse_blocks(text)))

    @property
    def revision(self) -> str:
        return sha256(self.raw).hexdigest()

    @property
    def next_number(self) -> int:
        return max((block.number for block in self.blocks), default=0) + 1

    def select(self, number: int, line: int | None = None) -> Block:
        if number < 1 or (line is not None and line < 1):
            raise ValueError("UPD number and heading line must be positive")
        matches = [block for block in self.blocks if block.number == number]
        if line is not None:
            matches = [block for block in matches if block.start + 1 == line]
        if len(matches) != 1:
            raise ValueError(f"UPD{number}: expected one canonical target, found {len(matches)}; use --upd-line")
        return matches[0]

    def next_pending(self, *, cli: bool = False) -> Block | None:
        return next((block for block in self.blocks if block.state in {"pending", "in-progress"}
                     and block.body and (not cli or block.has_go)), None)


def squeeze_text(raw_lines: list[str]) -> str:
    """Join non-empty stripped lines into one compact single-line string."""
    return " ".join(line.strip() for line in raw_lines if line.strip())


def truncate(text: str, limit: int) -> str:
    if limit <= 0 or not text:
        return ""
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "..."


def format_block(lines: list[str], block: Block, preview_len: int, show_results: bool) -> list[str]:
    out = []
    suffix = f" {block.suffix}" if block.suffix else ""
    out.append(f"  - UPD{block.number}{suffix} (lines {block.start + 1}-{block.end + 1}) [{block.state}] —")
    request_end = block.results[0].start if block.results else block.end + 1
    preview = truncate(squeeze_text(lines[block.start + 1:request_end]), preview_len)
    if preview:
        out.append(f'        "{preview}"')
    if show_results:
        for result in block.results:
            out.append(f"    + RESULT (lines {result.start + 1}-{result.end + 1})")
            result_preview = truncate(squeeze_text(lines[result.start + 1:result.end + 1]), preview_len)
            if result_preview:
                out.append(f'        "{result_preview}"')
    return out


def json_block(lines: list[str], block: Block, preview_len: int, show_results: bool) -> dict:
    request_end = block.results[0].start if block.results else block.end + 1
    result_entries = []
    if show_results:
        for result in block.results:
            result_entries.append({
                "start_line": result.start + 1,
                "end_line": result.end + 1,
                "preview": truncate(squeeze_text(lines[result.start + 1:result.end + 1]), preview_len),
            })
    return {
        "upd": block.number,
        "start_line": block.start + 1,
        "end_line": block.end + 1,
        "status": block.state,
        "request_preview": truncate(squeeze_text(lines[block.start + 1:request_end]), preview_len),
        "results": result_entries,
    }


@published
def read_request_hash(prompt_file: str, number: int, *, upd_line: int | None = None) -> str:
    """Return one exact occurrence's request-only SHA256; ambiguous targets fail."""
    return Document.read(prompt_file).select(number, upd_line).request_hash


@published
def index_prompt_file(
    prompt_file: str,
    *,
    last: int | None = None,
    pending: bool = False,
    upd_numbers: list[int] | None = None,
    upd_range: list[int] | None = None,
    no_results: bool = False,
    upd_line: int | None = None,
    suffix: str | None = None,
    tags: list[str] | None = None,
    ready: bool = False,
    preview: int = 80,
    include_content: bool = False,
) -> dict[str, object]:
    """Read a canonical helm-log index with the CLI's selection and preview rules."""
    path = Path(prompt_file).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"file not found: {prompt_file}")
    if upd_range is not None and len(upd_range) != 2:
        raise ValueError("upd_range must contain exactly [start, end]")
    document = Document.read(path)
    lines = document.text.splitlines(keepends=True)
    all_blocks = list(document.blocks)
    blocks = all_blocks
    if upd_numbers is not None:
        wanted = set(upd_numbers)
        blocks = [block for block in blocks if block.number in wanted]
    elif upd_range is not None:
        start, end = upd_range
        if start > end:
            raise ValueError("upd_range start must not be greater than end")
        blocks = [block for block in blocks if start <= block.number <= end]
    if pending:
        blocks = [block for block in blocks if not block.completed]
    if ready:
        blocks = [block for block in blocks if block.state in {"pending", "in-progress"} and block.has_go]
    if upd_line is not None:
        blocks = [block for block in blocks if block.start + 1 == upd_line]
    if suffix is not None:
        blocks = [block for block in blocks if block.suffix == suffix]
    if tags:
        blocks = [block for block in blocks if set(tags).issubset(block.tags)]
    if last is not None:
        blocks = blocks[-last:] if last > 0 else []

    entries = []
    for block in blocks:
        entry = json_block(lines, block, preview, not no_results)
        entry.update(
            heading=block.heading,
            suffix=block.suffix,
            tags=list(block.tags),
            tracking=list(block.tracking),
            ready=block.has_go,
            request_hash=block.request_hash,
        )
        if include_content:
            stop = block.results[0].start if no_results and block.results else block.end + 1
            entry["content"] = "".join(lines[block.start:stop])
        entries.append(entry)

    return {
        "file": os.path.abspath(prompt_file),
        "total_upd_blocks": len(all_blocks),
        "showing": len(blocks),
        "revision": document.revision,
        "next_upd": document.next_number,
        "blocks": entries,
    }


def main(argv: list[str] | None = None) -> int:
    """Run the compact index/content CLI; reusable parser APIs live in this module."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Compact line-number index of ## UPD[N] / ### RESULT blocks in a helm-log file.",
        prog="tool.py",
    )
    parser.add_argument("prompt_file", help="Path to the helm-log / *.prompt.md file to index.")
    parser.add_argument("--last", type=int, default=None, metavar="N", help="Only show the last N UPD blocks.")
    parser.add_argument("--pending", action="store_true", help="Only show UPD blocks that have no RESULT yet.")
    parser.add_argument("--upd", dest="upd_numbers", action="append", type=int,
                        help="Only show this UPD number; repeat for multiple blocks.")
    parser.add_argument("--range", dest="upd_range", nargs=2, type=int, metavar=("START", "END"),
                        help="Only show UPD blocks in this inclusive number range.")
    parser.add_argument("--no-results", action="store_true", help='Do not print "+ RESULT (...)" sub-lines.')
    parser.add_argument("--json", action="store_true", help="Render the selected index as machine-readable JSON.")
    parser.add_argument("--content", action="store_true", help="Print selected original blocks, not previews.")
    parser.add_argument("--full", action="store_true", help="Print the complete original file, including preamble.")
    parser.add_argument("--hash-only", action="store_true", help="Print one request hash; requires --upd and optional --upd-line.")
    parser.add_argument("--upd-line", type=int, help="Select the heading at this 1-based line.")
    parser.add_argument("--suffix", help="Select an exact non-tracking suffix.")
    parser.add_argument("--tag", action="append", default=[], help="Require a ~tag~ in the heading; repeat for AND.")
    parser.add_argument("--ready", action="store_true", help="Select pending/in-progress requests ending in go.")
    parser.add_argument("--preview", type=int, default=80, metavar="N",
                        help="Max characters of preview text per block (default: 80). 0 = no preview text.")
    args = parser.parse_args(argv)
    if args.hash_only:
        if (not args.upd_numbers or len(args.upd_numbers) != 1 or args.full or args.json
                or args.content or args.no_results or args.pending or args.ready
                or args.upd_range is not None or args.last is not None or args.suffix is not None
                or args.tag or args.preview != 80):
            parser.error("--hash-only requires one --upd and only optional --upd-line")
        try:
            print(read_request_hash(args.prompt_file, args.upd_numbers[0], upd_line=args.upd_line))
        except (OSError, UnicodeError, ValueError) as exc:
            parser.exit(2, f"error: {exc}\n")
        return 0
    if args.full:
        if args.json or args.content or args.no_results or args.pending or args.ready or args.upd_numbers or args.upd_range or args.last is not None or args.upd_line is not None or args.suffix is not None or args.tag:
            parser.error("--full cannot be combined with selection, --json, --content, or --no-results")
        try:
            sys.stdout.write(Document.read(args.prompt_file).text)
        except (OSError, UnicodeError) as exc:
            parser.exit(2, f"error: {exc}\n")
        return 0
    if args.upd_range and args.upd_range[0] > args.upd_range[1]:
        parser.error("--range START must not be greater than END")
    try:
        index = index_prompt_file(
            args.prompt_file,
            last=args.last,
            pending=args.pending,
            upd_numbers=args.upd_numbers,
            upd_range=args.upd_range,
            no_results=args.no_results,
            upd_line=args.upd_line,
            suffix=args.suffix,
            tags=args.tag,
            ready=args.ready,
            preview=args.preview,
            include_content=args.content,
        )
    except (OSError, UnicodeError, ValueError) as exc:
        parser.exit(2, f"error: {exc}\n")
    if args.content and not args.json:
        for block in index["blocks"]:
            sys.stdout.write(block["content"])
        return 0
    if args.json:
        print(json.dumps(index, ensure_ascii=False, indent=2))
        return 0
    print(f"File: {index['file']} ({index['total_upd_blocks']} total UPD blocks, showing {index['showing']})")
    print("UPD blocks:")
    for block in index["blocks"]:
        suffix = f" {block['suffix']}" if block["suffix"] else ""
        print(f"  - UPD{block['upd']}{suffix} (lines {block['start_line']}-{block['end_line']}) [{block['status']}] —")
        if block["request_preview"]:
            print(f'        "{block["request_preview"]}"')
        for result in block["results"]:
            print(f"    + RESULT (lines {result['start_line']}-{result['end_line']})")
            if result["preview"]:
                print(f'        "{result["preview"]}"')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
