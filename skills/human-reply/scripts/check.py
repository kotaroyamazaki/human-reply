#!/usr/bin/env python3
"""Find stock phrases and repeated shapes in short replies.

Usage: check.py FILE   (or - for stdin). One reply per line; a leading "A1:" style label is allowed.
The patterns come from languages/*.md. English and Japanese only. The output is a hint, not a score.
"""
import collections
import pathlib
import re
import sys

LANGUAGES = pathlib.Path(__file__).resolve().parent.parent / "languages"
LABEL = re.compile(r"^\W*([A-Za-z]?\d{1,3})\W*[:：](?!\d)\s*")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")


def patterns(lang):
    text = (LANGUAGES / f"{lang}.md").read_text(encoding="utf-8")
    block = re.search(r"`{3}patterns\n(.*?)`{3}", text, re.S)
    rows = (line.split("\t", 1) for line in block[1].splitlines() if "\t" in line)
    return {name: re.compile(rx, re.I) for name, rx in rows}


def language(text):
    return "ja" if re.search("[ぁ-んァ-ヶ]", text) else "en"


def parse(text):
    """Return [(label, reply)]."""
    out = []
    for line in text.splitlines():
        if line.strip():
            m = LABEL.match(line)
            out.append((m[1], line[m.end():].strip()) if m else (str(len(out) + 1), line.strip()))
    return out


def stock(reply):
    """Return {pattern name: the matched text}."""
    reply = reply.replace("\u2019", "'")
    hits = {name: rx.search(reply) for name, rx in patterns(language(reply)).items()}
    return {name: m[0] for name, m in hits.items() if m}


def sentences(reply):
    return [s.strip() for s in re.split(r"(?<=[。！？!?])\s*|(?<=\.)\s+", reply) if s.strip()]


def repeats(replies):
    """Endings and emoji shared by three or more replies of two sentences or more."""
    ends, emoji = collections.defaultdict(list), collections.defaultdict(list)
    for label, reply in replies:
        parts = sentences(reply)
        if len(parts) < 2:
            continue
        ends[parts[-1]].append(label)
        found = "".join(EMOJI.findall(reply))
        if found:
            emoji[found].append(label)
    return [(kind, text, labels) for kind, groups in (("same ending", ends), ("same emoji", emoji))
            for text, labels in groups.items() if len(labels) >= 3]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "-":
        text = sys.stdin.buffer.read().decode("utf-8", "replace")
    else:
        with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
            text = f.read()
    replies = parse(text)
    lines = [f"{label}: {name}: {hit}" for label, r in replies for name, hit in stock(r).items()]
    lines += [f"{', '.join(labels)}: {kind}: {text}" for kind, text, labels in repeats(replies)]
    print("\n".join(lines) or f"nothing found in {len(replies)} replies")


if __name__ == "__main__":
    main()
