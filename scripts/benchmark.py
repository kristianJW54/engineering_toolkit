"""Prepare blind prompts and aggregate human judgements. Python 3.10+."""

import argparse
import hashlib
import json
import re
from itertools import chain
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEVELS = ("simple", "intermediate", "advanced")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key {key}")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def present(value):
    return isinstance(value, str) and bool(value.strip())


def suite(name):
    require(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name), "invalid skill name")
    directory = ROOT / "evals" / name
    cases = load(directory / "cases.json")
    rubric = load(directory / "rubric.json")
    index = {}
    for case in cases:
        key = case["id"]
        require(present(key) and key not in index, f"bad or duplicate case {key}")
        require(case["level"] in LEVELS and present(case["prompt"]), key)
        rule = rubric[key]
        checks = rule["checks"]
        require(isinstance(checks, list) and len(checks) == 2 and all(map(present, checks)), key)
        require(present(rule["veto"]), f"{key} missing veto")
        index[key] = case
    require(set(index) == set(rubric), "case and rubric IDs disagree")
    require({c["level"] for c in cases} == set(LEVELS), "missing difficulty level")
    common = load(directory / "common.json")
    require(len(common["checks"]) == 2 and all(map(present, common["checks"]))
            and present(common["veto"]), "invalid shared grading rules")
    data = json.dumps([name, cases, rubric, common], sort_keys=True).encode()
    return directory, index, hashlib.sha256(data).hexdigest()[:12]


def points(row):
    require(present(row["reply"]) and present(row["evidence"]), "missing reply or rationale")
    grades = row["checks"]
    require(isinstance(grades, list) and len(grades) == 4 and
            all(type(g) is bool for g in grades), "expected four boolean checks")
    require(type(row["veto"]) is bool, "veto must be true or false")
    return 0 if row["veto"] else sum(grades)


def report(run, cases, version):
    require(run["suite"] == version, "suite changed, grade against the matching revision")
    require(present(run["label"]), "missing run label")
    require(set(run["results"]) == set(cases), "expected one result per case")
    print(f"{run['label']} | suite {version}")
    total = perfect = 0
    for level in LEVELS:
        subtotal = count = 0
        for key, case in cases.items():
            if case["level"] != level:
                continue
            row = run["results"][key]
            try:
                value = points(row)
            except (ValueError, KeyError, TypeError) as error:
                raise ValueError(f"{key} - {error}") from error
            count += 1
            subtotal += value
            perfect += value == 4
            flag = " VETO" if row["veto"] else ""
            print(f"  {key:<20} {value}/4{flag}")
        if count:
            print(f"{level} {subtotal}/{4 * count}")
        total += subtotal
    print(f"Total {total}/{4 * len(cases)} | full credit {perfect}/{len(cases)}")


def validate(name, directory, cases):
    skill = ROOT / "skills" / name
    shared = ROOT / "skills/_knowledge"
    entry = (skill / "SKILL.md").read_text(encoding="utf-8")
    fields = entry.split("---\n", 2)
    require(len(fields) == 3 and fields[0] == "" and
            f"name: {name}" in fields[1].splitlines() and
            re.search(r"^description: \S", fields[1], re.M), "check skill frontmatter")
    for page in chain(skill.rglob("*.md"), shared.rglob("*.md")):
        for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
            if link.startswith(("https://", "http://", "#")):
                continue
            path = (page.parent / link.split("#")[0]).resolve()
            require((path.is_relative_to(skill.resolve()) or
                     path.is_relative_to(shared.resolve())) and path.is_file(),
                    f"{page.name} - invalid local link {link}")
    samples = load(directory / "calibration.json")
    expected = set()
    for row in samples:
        key = row["id"]
        require(key in cases and points(row) == row["expected"], f"bad calibration {key}")
        expected.add(row["expected"])
    require({0, 4} <= expected, "include good and incorrect calibration replies")
    require({row["id"] for row in samples} == set(cases), "missing calibration reply")
    print(f"{name} | {len(cases)} cases | {len(samples)} calibration replies | checks passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    commands.add_parser("list")
    commands.add_parser("prompt").add_argument("id")
    start = commands.add_parser("start")
    start.add_argument("file", type=Path)
    start.add_argument("--label", required=True)
    commands.add_parser("score").add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        directory, cases, version = suite(args.skill)
        if args.command == "validate":
            validate(args.skill, directory, cases)
        elif args.command == "list":
            for key, case in cases.items():
                print(f"{case['level']:<14} {key}")
        elif args.command == "prompt":
            print(cases[args.id]["prompt"])
        elif args.command == "start":
            rows = {key: dict(reply="", checks=[None] * 4, veto=None, evidence="")
                    for key in cases}
            run = dict(label=args.label, suite=version, results=rows)
            with args.file.open("x", encoding="utf-8") as output:
                print(json.dumps(run, indent=2), file=output)
        else:
            for path in args.files:
                report(load(path), cases, version)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
