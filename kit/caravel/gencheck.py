"""The --check of the kit/caravel and kit/fw generators: one file on disk against the text the generator would write.

    status(path, text) -> (ok, word)
      ok    the file holds `text` (its kit header, if any, aside)
      word  "up to date"; "missing"; "DIFFERS"; or, for a file that is not kit-owned yet (a legacy output: no kit
            header, no .kit-hashes.json record) whose text equals `text` apart from its leading comment block,
            "not kit-owned yet, same content apart from its leading comment (adopt it once: --adopt)" with ok True:
            the content is consistent, only the ownership step is left.

Standard library plus kit.owners (kit core).
"""
from __future__ import annotations

from pathlib import Path

ADOPT = "not kit-owned yet, same content apart from its leading comment (adopt it once: --adopt)"


def strip_leading_comment(text: str, comment: tuple[str, str] | None) -> str:
    """`text` without the comment block it starts with (line comments, or one or more /* ... */ blocks) and the
    blank lines after it."""
    if comment is None:
        return text
    opener, closer = comment[0], comment[1].strip()
    rest = text
    while True:
        s = rest.lstrip("\n")
        if closer and s.startswith(opener):
            end = s.find(closer, len(opener))
            if end < 0:
                return rest
            rest = s[end + len(closer):].split("\n", 1)[1] if "\n" in s[end + len(closer):] else ""
            continue
        if not closer and s.startswith(opener):
            lines = s.split("\n")
            i = 0
            while i < len(lines) and lines[i].startswith(opener):
                i += 1
            rest = "\n".join(lines[i:])
            continue
        return s


def status(path: Path, text: str) -> tuple[bool, str]:
    from kit import owners
    p = Path(path)
    if not p.is_file():
        return False, "missing"
    if owners.body_of(p) == text:
        return True, "up to date"
    cur = p.read_text()
    if not owners.is_kit_owned(p, cur):          # no kit header and no .kit-hashes.json record: not kit-owned yet
        c = owners.comment_of(p)
        if c is not None and strip_leading_comment(cur, c) == strip_leading_comment(text, c):
            return True, ADOPT
    return False, "DIFFERS"
