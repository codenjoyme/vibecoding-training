"""Prompt-write API and CLI; follows ./{{BASE}}/brick/contract/sub-skill/contract/sub-skill.md.

Import from ``write.scripts.tool`` or run this file as the nested skill's CLI.
"""
from __future__ import annotations

import argparse
import importlib.util
from dataclasses import dataclass
import json
import os
from pathlib import Path
import sys
import tempfile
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
from index.scripts.tool import (
    Block,
    Document,
    has_open_fence,
    parse_blocks,
    reference_only,
    references,
    split_request_results,
)


def validate_fragment(text: str) -> None:
    if not text.strip():
        raise ValueError("text must not be empty")
    if parse_blocks(text) or split_request_results(text)[1]:
        raise ValueError("payload contains structural UPD/RESULT headings; fence examples first")
    if has_open_fence(text):
        raise ValueError("payload has an unclosed fence; close it before writing")


def _lf(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def initialize(path: str | Path, *, follow: str = "", text: str = "") -> Document:
    path = Path(path).expanduser().resolve()
    if path.exists():
        raise ValueError("init refuses to overwrite an existing helm-log")
    if text:
        validate_fragment(text)
    path.parent.mkdir(parents=True, exist_ok=True)
    preamble = f"<follow>\n{follow}\n</follow>\n\n" if follow else ""
    with path.open("xb") as stream:
        stream.write(_lf(preamble + "## UPD1\n\n" + text + ("\n" if text else "")).encode("utf-8"))
    return Document.read(path)


def plan_route(document: Document, text: str, *, line: int | None = None, cli: bool = False) -> dict:
    if not text.strip():
        raise ValueError("text must not be empty")
    refs = references(text)
    candidates = [block for block in document.blocks if block.number in refs]
    if line is not None:
        candidates = [block for block in candidates if block.start + 1 == line]
        if len(candidates) != 1:
            raise ValueError("explicit upd-line does not identify a referenced canonical block")
        chosen = candidates[0]
    elif len(refs) == 1:
        unfinished = [block for block in candidates if not block.completed]
        choices = unfinished if len(unfinished) == 1 else candidates
        if len(choices) > 1:
            raise ValueError("ambiguous referenced number; use --upd-line from prompt-index")
        chosen = choices[0] if choices else None
    else:
        chosen = next((block for block in candidates if not block.completed
                       and block.state != "placeholder" and (not cli or block.has_go)), None)
    if chosen:
        action = "select" if reference_only(text) else "supplement"
        process = (action == "supplement" or chosen.state != "placeholder" and bool(chosen.body)) and (not cli or chosen.has_go)
        return {"action": action, "upd": chosen.number, "upd_line": chosen.start + 1,
                "process": process, "revision": document.revision, "references": list(refs)}
    if len(refs) == 1 and reference_only(text):
        return {"action": "placeholder", "upd": refs[0], "upd_line": None,
                "process": False, "revision": document.revision, "references": list(refs)}
    return {"action": "create", "upd": document.next_number, "upd_line": None,
            "process": True, "revision": document.revision, "references": list(refs)}


@dataclass
class Editor:
    document: Document

    @classmethod
    def read(cls, path: str | Path) -> Editor:
        path = Path(path).expanduser().absolute()
        if path.is_symlink():
            raise ValueError("symlink helm-logs are not writable")
        return cls(Document.read(path))

    @property
    def newline(self) -> str:
        first = self.document.text.find("\n")
        return "\r\n" if first > 0 and self.document.text[first - 1] == "\r" else "\n"

    def offset(self, line: int) -> int:
        return sum(len(part) for part in self.document.text.splitlines(keepends=True)[:line])

    def save(self, text: str, *, revision: str | None = None) -> Document:
        old = self.document
        if revision is not None and revision != old.revision:
            raise ValueError("stale revision; reload prompt-index before writing")
        if old.path.read_bytes() != old.raw:
            raise ValueError("helm-log changed since read; reload before writing")
        raw = text.encode("utf-8")
        if old.raw.startswith(b"\xef\xbb\xbf"):
            raw = b"\xef\xbb\xbf" + raw
        temporary = None
        try:
            with tempfile.NamedTemporaryFile("wb", dir=old.path.parent, delete=False,
                                             prefix=".prompt-write-", suffix=".tmp") as stream:
                temporary = Path(stream.name)
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            os.chmod(temporary, old.path.stat().st_mode)
            if old.path.read_bytes() != old.raw:
                raise ValueError("helm-log changed before replace; retry from a fresh index")
            os.replace(temporary, old.path)
            temporary = None
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        self.document = Document.read(old.path)
        return self.document

    def insert(self, offset: int, content: str, *, revision: str | None = None) -> Document:
        original = self.document.text
        before = original[:offset]
        if has_open_fence(before):
            raise ValueError("insertion boundary is inside an unclosed fence; repair source first")
        gap = "" if before.endswith(self.newline * 2) else self.newline if before.endswith(self.newline) else self.newline * 2
        content = _lf(content).replace("\n", self.newline)
        tail = "" if content.endswith(("\n", "\r")) else self.newline
        return self.save(before + gap + content + tail + self.newline + original[offset:], revision=revision)

    def append_upd(self, text: str, *, number: int | None = None, suffix: str = "",
                   revision: str | None = None) -> Block:
        validate_fragment(text)
        number = self.document.next_number if number is None else number
        if number < 1 or any(block.number == number for block in self.document.blocks):
            raise ValueError("UPD number must be positive and unused")
        if "\n" in suffix or "\r" in suffix:
            raise ValueError("suffix must fit one heading line")
        heading = f"## UPD{number}" + (f" {suffix}" if suffix else "")
        self.insert(len(self.document.text), heading + self.newline * 2 + text, revision=revision)
        return self.document.select(number)

    def import_dialogue(self, source: Document, *, revision: str | None = None) -> tuple[Block, ...]:
        if self.document.path.samefile(source.path):
            raise ValueError("dialogue source must differ from the destination")
        if not source.blocks or has_open_fence(source.text):
            raise ValueError("dialogue source must contain complete UPD/RESULT pairs")
        original = self.document.text
        if has_open_fence(original):
            raise ValueError("destination ends inside an unclosed fence")
        start = self.document.next_number
        additions: list[str] = []
        for offset, block in enumerate(source.blocks):
            lines = block.text.splitlines(keepends=True)
            heading = f"## UPD{block.number}"
            result = f"### RESULT (UPD{block.number})"
            if block.heading != heading or not block.body or len(block.results) != 1:
                raise ValueError(f"source UPD{block.number} is not a plain completed dialogue pair")
            boundary = block.results[0].start - block.start
            if lines[boundary].rstrip("\r\n") != result or not "".join(lines[boundary + 1:]).strip():
                raise ValueError(f"source UPD{block.number} is not a plain completed dialogue pair")
            number = start + offset
            lines[0] = f"## UPD{number}" + lines[0][len(heading):]
            lines[boundary] = f"### RESULT (UPD{number})" + lines[boundary][len(result):]
            additions.extend(lines)
        gap = "" if not original or original.endswith(self.newline * 2) else (
            self.newline if original.endswith(self.newline) else self.newline * 2
        )
        self.save(original + gap + "".join(additions), revision=revision)
        return self.document.blocks[-len(source.blocks):]

    def append_result(self, number: int, text: str, *, line: int | None = None,
                      label: str = "", state: str = "complete", revision: str | None = None) -> Block:
        validate_fragment(text)
        if state not in {"complete", "in-progress", "blocked"}:
            raise ValueError("result state must be complete, in-progress, or blocked")
        if any(character in label for character in "\r\n"):
            raise ValueError("result label must fit one line")
        block = self.document.select(number, line)
        heading = f"### RESULT ({label or 'UPD' + str(number)}) [{state}]"
        self.insert(self.offset(block.end + 1), heading + self.newline * 2 + text, revision=revision)
        return self.document.select(number, block.start + 1)

    def supplement(self, number: int, text: str, *, line: int | None = None,
                   revision: str | None = None) -> Block:
        validate_fragment(text)
        block = self.document.select(number, line)
        boundary = block.results[0].start if block.results else block.end + 1
        first = len(text) - len(text.lstrip())
        if not text[first:].startswith(("...", "…")):
            marked = text[:first] + "..." + text[first:]
            try:
                validate_fragment(marked)
            except ValueError:
                # An inline marker must not turn a leading fenced example into structure.
                marked = "...\n\n" + text
            text = marked
        self.insert(self.offset(boundary), text, revision=revision)
        return self.document.select(number, block.start + 1)

    def track(self, number: int, start: str, finish: str, *, line: int | None = None,
              revision: str | None = None) -> Block:
        if not start or not finish or any(character in start + finish for character in "\r\n()"):
            raise ValueError("tracking hashes must be nonempty single-line values without parentheses")
        block = self.document.select(number, line)
        pair = f"(tracked: {start} : {finish})"
        if pair in block.tracking:
            return block
        lines = self.document.text.splitlines(keepends=True)
        original = lines[block.start]
        ending = original[len(original.rstrip("\r\n")):]
        lines[block.start] = original.rstrip() + (", " if block.tracking else " ") + pair + ending
        self.save("".join(lines), revision=revision)
        return self.document.select(number, block.start + 1)

    def route(self, text: str, *, line: int | None = None, cli: bool = False,
              plan: bool = False, revision: str | None = None) -> dict:
        if revision is not None and revision != self.document.revision:
            raise ValueError("stale revision; reload prompt-index before routing")
        decision = plan_route(self.document, text, line=line, cli=cli)
        if plan:
            return decision
        if decision["action"] == "create":
            block = self.append_upd(text, revision=revision)
        elif decision["action"] == "placeholder":
            block = self.append_upd("(пусто)", number=decision["upd"], revision=revision)
            self.insert(self.offset(block.end + 1), f"### RESULT (UPD{block.number})", revision=None)
            block = self.document.select(block.number)
        elif decision["action"] == "supplement":
            block = self.supplement(decision["upd"], text, line=decision["upd_line"], revision=revision)
        else:
            block = self.document.select(decision["upd"], decision["upd_line"])
        decision.update(upd_line=block.start + 1, revision=self.document.revision)
        if cli:
            decision["process"] = decision["process"] and block.has_go
        return decision

    def replace_text(self, number: int, old: str, new: str, *, line: int | None = None,
                     revision: str | None = None) -> Block:
        """Explicit literal maintenance inside one canonical block, not a regex."""
        if not old:
            raise ValueError("replacement source must not be empty")
        block = self.document.select(number, line)
        if old not in block.text:
            raise ValueError("replacement source not found in selected block")
        original = self.document.text
        begin, end = self.offset(block.start), self.offset(block.end + 1)
        replacement = original[begin:end].replace(old, new)
        parsed = parse_blocks(replacement)
        if len(parsed) != 1 or parsed[0].number != number or len(parsed[0].results) != len(block.results):
            raise ValueError("literal maintenance must not change UPD/RESULT structure")
        self.save(original[:begin] + replacement + original[end:], revision=revision)
        return self.document.select(number, block.start + 1)


@published
def initialize_prompt(path: str, *, follow: str = "", text: str = "") -> dict[str, object]:
    """Create a new helm-log and return its canonical identity and revision."""
    document = initialize(path, follow=follow, text=text)
    return {"action": "init", "upd": 1, "upd_line": document.blocks[0].start + 1,
            "revision": document.revision}


@published
def route_prompt(
    path: str,
    text: str,
    *,
    line: int | None = None,
    cli: bool = False,
    plan: bool = False,
    revision: str | None = None,
) -> dict[str, object]:
    """Route/capture text in one helm-log, or return a read-only route plan."""
    return Editor.read(path).route(text, line=line, cli=cli, plan=plan, revision=revision)


@published
def select_next_prompt(path: str, *, cli: bool = False) -> dict[str, object]:
    """Select the next pending request without changing the helm-log."""
    document = Editor.read(path).document
    block = document.next_pending(cli=cli)
    return {"action": "select" if block else "idle", "upd": block.number if block else None,
            "upd_line": block.start + 1 if block else None, "process": block is not None,
            "revision": document.revision}


@published
def append_prompt_upd(
    path: str,
    text: str,
    *,
    number: int | None = None,
    suffix: str = "",
    revision: str | None = None,
) -> dict[str, object]:
    """Append one request with optimistic revision checks."""
    editor = Editor.read(path)
    block = editor.append_upd(text, number=number, suffix=suffix, revision=revision)
    return {"action": "upd", "upd": block.number, "upd_line": block.start + 1,
            "revision": editor.document.revision}


@published
def import_prompt_dialogue(path: str, source: str, *, revision: str | None = None) -> dict[str, object]:
    """Append completed dialogue pairs to an existing helm-log with fresh numbers."""
    editor = Editor.read(path)
    blocks = editor.import_dialogue(Document.read(source), revision=revision)
    return {"action": "import-dialogue",
            "imported": [{"upd": block.number, "upd_line": block.start + 1} for block in blocks],
            "revision": editor.document.revision}


@published
def append_prompt_result(
    path: str,
    number: int,
    text: str,
    *,
    line: int | None = None,
    label: str = "",
    state: str = "complete",
    revision: str | None = None,
) -> dict[str, object]:
    """Append one RESULT to the precise request occurrence and return its revision."""
    editor = Editor.read(path)
    block = editor.append_result(number, text, line=line, label=label, state=state, revision=revision)
    return {"action": "result", "upd": block.number, "upd_line": block.start + 1,
            "revision": editor.document.revision}


@published
def supplement_prompt(
    path: str,
    number: int,
    text: str,
    *,
    line: int | None = None,
    revision: str | None = None,
) -> dict[str, object]:
    """Insert an ellipsis-marked supplement, otherwise unchanged, before the first RESULT."""
    editor = Editor.read(path)
    block = editor.supplement(number, text, line=line, revision=revision)
    return {"action": "supplement", "upd": block.number, "upd_line": block.start + 1,
            "revision": editor.document.revision}


@published
def track_prompt(
    path: str,
    number: int,
    start_hash: str,
    finish_hash: str,
    *,
    line: int | None = None,
    revision: str | None = None,
) -> dict[str, object]:
    """Append a lifecycle tracking pair to the selected UPD heading."""
    editor = Editor.read(path)
    block = editor.track(number, start_hash, finish_hash, line=line, revision=revision)
    return {"action": "track", "upd": block.number, "upd_line": block.start + 1,
            "revision": editor.document.revision}


@published
def replace_prompt_text(
    path: str,
    number: int,
    old: str,
    new: str,
    *,
    line: int | None = None,
    revision: str | None = None,
) -> dict[str, object]:
    """Replace literal text within one request without changing its UPD/RESULT structure."""
    editor = Editor.read(path)
    block = editor.replace_text(number, old, new, line=line, revision=revision)
    return {"action": "replace", "upd": block.number, "upd_line": block.start + 1,
            "revision": editor.document.revision}


def main(argv: list[str] | None = None) -> int:
    """Run the prompt-write CLI over the same importable Editor API."""
    parser = argparse.ArgumentParser(description="Route, write, and import helm-log entries.", prog="tool.py")
    parser.add_argument("operation", choices=("init", "upd", "route", "next", "supplement", "result", "track", "replace", "import-dialogue"))
    parser.add_argument("helm_log", type=Path)
    parser.add_argument("--upd", type=int)
    parser.add_argument("--upd-line", type=int)
    parser.add_argument("--revision")
    parser.add_argument("--old")
    parser.add_argument("--new")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--text")
    source.add_argument("--text-file", type=Path)
    source.add_argument("--source", type=Path, help="Text-only dialogue helm-log to import.")
    parser.add_argument("--label", default="")
    parser.add_argument("--suffix", default="")
    parser.add_argument("--state", choices=("complete", "in-progress", "blocked"), default="complete")
    parser.add_argument("--follow", default="")
    parser.add_argument("--start-hash")
    parser.add_argument("--finish-hash")
    parser.add_argument("--cli", action="store_true")
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args(argv)
    try:
        if (args.operation == "import-dialogue") != (args.source is not None):
            raise ValueError("import-dialogue requires --source; other operations do not accept it")
        text = args.text if args.text is not None else args.text_file.read_bytes().decode("utf-8") if args.text_file else ""
        if args.operation in {"upd", "route", "supplement", "result"} and args.text is None and args.text_file is None:
            text = sys.stdin.buffer.read().decode("utf-8-sig")
        elif args.operation == "init" and args.text is None and args.text_file is None and not sys.stdin.isatty():
            text = sys.stdin.buffer.read().decode("utf-8-sig")
        if args.operation == "init":
            output = initialize_prompt(str(args.helm_log), follow=args.follow, text=text)
        elif args.operation == "import-dialogue":
            output = import_prompt_dialogue(str(args.helm_log), str(args.source), revision=args.revision)
        else:
            if args.operation == "route":
                output = route_prompt(str(args.helm_log), text, line=args.upd_line, cli=args.cli,
                                      plan=args.plan, revision=args.revision)
            elif args.operation == "next":
                output = select_next_prompt(str(args.helm_log), cli=args.cli)
            else:
                if args.operation != "upd" and args.upd is None:
                    raise ValueError("targeted write requires --upd")
                if args.operation == "upd":
                    output = append_prompt_upd(str(args.helm_log), text, number=args.upd,
                                               suffix=args.suffix, revision=args.revision)
                elif args.operation == "result":
                    output = append_prompt_result(str(args.helm_log), args.upd, text, line=args.upd_line,
                                                  label=args.label, state=args.state, revision=args.revision)
                elif args.operation == "supplement":
                    output = supplement_prompt(str(args.helm_log), args.upd, text, line=args.upd_line,
                                               revision=args.revision)
                elif args.operation == "replace":
                    if args.old is None or args.new is None:
                        raise ValueError("replace requires --old and --new")
                    output = replace_prompt_text(str(args.helm_log), args.upd, args.old, args.new,
                                                 line=args.upd_line, revision=args.revision)
                else:
                    output = track_prompt(str(args.helm_log), args.upd, args.start_hash or "",
                                          args.finish_hash or "", line=args.upd_line,
                                          revision=args.revision)
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0
    except (OSError, UnicodeError, ValueError) as exc:
        parser.exit(2, f"prompt-write: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
