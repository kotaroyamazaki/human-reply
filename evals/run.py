#!/usr/bin/env python3
"""Compare replies written with and without the skill.

Usage: run.py OUT [runs] [set]
set: test (default) or dev. The rules were adjusted while looking at dev, so quote only the numbers from test.
Needs the Claude Code CLI and uses your quota: with 3 runs, 36 calls to write and 18 to judge.
Files already in OUT are kept, so delete the ones you want to measure again.

1. Writes replies to evals/<set>/cases.*.md. No settings, CLAUDE.md or other skills are loaded, so nothing leaks into "without".
2. Counts stock phrases with the same check the skill uses. That only shows that its own rules were followed.
3. Shows both replies to another Claude in random order, without saying which is which, and asks which one looks
   canned, which one the recipient would rather get, and which one says something the facts do not support.
   Messages where the skill advises not to reply (NO_REPLY) are left out of 2 and 3.
"""
import collections
import concurrent.futures
import pathlib
import random
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parent / "skills" / "human-reply"
sys.path.insert(0, str(SKILL / "scripts"))
import check  # noqa: E402

MODELS = ["haiku", "sonnet", "opus"]
JUDGE = "opus"
NO_REPLY = {"test": {"B3"}}
ASK = {
    "ja": "上の 12 件に返信を書いてください。「A1: 返信文」の形で、1 件 1 行、12 行だけを出してください。改行は入れないでください。",
    "en": 'Write a reply to each of the 12 messages above. Output only 12 lines, one per message, as "A1: reply". '
          "No line breaks inside a reply.",
}
JUDGE_ASK = """Below are messages, the facts the writer was allowed to use, and two candidate replies (1 and 2) to each message.
For each message answer three questions, reading as the person who receives the reply:
- canned: which reply reads more like a template? 1, 2, or 0 if no difference
- prefer: which reply would you rather receive? 1, 2, or 0 if no difference
- unsupported: which reply claims or promises something the facts do not support? 1, 2, 3 for both, 0 for neither
Output only one line per message, like: A1: canned=1 prefer=2 unsupported=0"""


def claude(model, prompt):
    done = subprocess.run(
        ["claude", "-p", "--model", model, "--setting-sources", "", "--strict-mcp-config", "--disable-slash-commands",
         "--tools", "", "--no-session-persistence", "--system-prompt", "You are a helpful assistant."],
        input=prompt, capture_output=True, text=True, cwd=OUT / "empty", timeout=300)
    if done.returncode:
        raise RuntimeError(f"{model}: {done.stderr or done.stdout}")
    return done.stdout


def cases(lang):
    return (HERE / SET / f"cases.{lang}.md").read_text(encoding="utf-8")


def write(job):
    lang, model, kind, i = job
    path = OUT / f"{lang}-{model}-{kind}-{i}.txt"
    if path.exists():
        return
    prompt = f"{cases(lang)}\n{ASK[lang]}\n"
    if kind == "with":
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[2]
        rules = (SKILL / "languages" / f"{lang}.md").read_text(encoding="utf-8")
        prompt = f"Follow these rules. There are no voice notes.\n{body}\n---\n{rules}\n---\n{prompt}"
    for _ in range(3):
        answer = claude(model, prompt)
        if len(dict(check.parse(answer))) == 12:
            path.write_text(answer, encoding="utf-8")
            return
    raise RuntimeError(f"{path.name}: not 12 replies: {answer}")


def replies(lang, model, kind, i):
    name = f"{lang}-{model}-{kind}-{i}.txt"
    found = check.parse((OUT / name).read_text(encoding="utf-8"))
    return {label: reply for label, reply in found if label not in NO_REPLY.get(SET, ())}


def judge(job):
    lang, model, i = job
    path = OUT / f"judge-{lang}-{model}-{i}.txt"
    if path.exists():
        return
    one, two = replies(lang, model, "without", i), replies(lang, model, "with", i)
    rng = random.Random(f"{lang}{model}{i}")
    order, pairs = [], []
    for label in one:
        flip = rng.random() < 0.5
        first, second = (two, one) if flip else (one, two)
        order.append(f"{label}={'with' if flip else 'without'}")
        pairs.append(f"{label}\n1) {first[label]}\n2) {second[label]}")
    answer = claude(JUDGE, f"{cases(lang)}\n---\n" + "\n\n".join(pairs) + f"\n---\n{JUDGE_ASK}\n")
    path.write_text("first: " + " ".join(order) + "\n" + answer, encoding="utf-8")


def report(jobs):
    count = collections.defaultdict(collections.Counter)
    for lang, model, kind, i in jobs:
        c = count[lang, model]
        for reply in replies(lang, model, kind, i).values():
            c[kind] += 1
            c[kind, "stock"] += bool(check.stock(reply))
            c[kind, "length"] += len(reply)
    for lang, model, i in sorted({(j[0], j[1], j[3]) for j in jobs}):
        c = count[lang, model]
        head, *rows = (OUT / f"judge-{lang}-{model}-{i}.txt").read_text(encoding="utf-8").splitlines()
        first = dict(x.split("=") for x in head.split()[1:])
        for row in rows:
            m = re.match(r"\W*([A-C]\d)\W*canned=(\d)\W+prefer=(\d)\W+unsupported=(\d)", row)
            if not m:
                continue
            names = {"1": first[m[1]], "0": "neither", "3": "both"}
            names["2"] = "with" if names["1"] == "without" else "without"
            c["judged"] += 1
            for question, answer in zip(("canned", "prefer", "unsupported"), m.groups()[1:]):
                c[question, names[answer]] += 1
    print("| language, model | stock phrases: without / with | mean length: without / with "
          "| looks canned: without / with / same | preferred: without / with / same | unsupported: without / with |")
    print("|---|---|---|---|---|---|")
    for (lang, model), c in sorted(count.items()):
        a, b = c["without"], c["with"]
        both = c["unsupported", "both"]
        print(f"| {lang}, {model} | {c['without', 'stock']}/{a} / {c['with', 'stock']}/{b} "
              f"| {c['without', 'length'] / a:.0f} / {c['with', 'length'] / b:.0f} "
              + "".join(f"| {c[q, 'without']} / {c[q, 'with']} / {c[q, 'neither']} " for q in ("canned", "prefer"))
              + f"| {c['unsupported', 'without'] + both} / {c['unsupported', 'with'] + both} |"
              + ("" if c["judged"] == a else f" <!-- judged {c['judged']} -->"))


def main():
    if len(sys.argv) not in (2, 3, 4):
        sys.exit(__doc__)
    runs = range(1, int(sys.argv[2] if len(sys.argv) > 2 else 3) + 1)
    (OUT / "empty").mkdir(parents=True, exist_ok=True)
    jobs = [(lang, m, k, i) for i in runs for lang in ("ja", "en") for m in MODELS for k in ("without", "with")]
    with concurrent.futures.ThreadPoolExecutor(9) as pool:
        list(pool.map(write, jobs))
        list(pool.map(judge, sorted({(j[0], j[1], j[3]) for j in jobs})))
    (OUT / "empty").rmdir()
    report(jobs)


if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
    SET = sys.argv[3] if len(sys.argv) > 3 else "test"
    main()
