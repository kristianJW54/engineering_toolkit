"""Run live coaching sessions, prepare a manual trial or score a saved transcript."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import live_eval
from benchmark import ROOT, load, points, present, require

DIRECTORY = ROOT / "evals/engineering-coach"


def scenarios(directory=DIRECTORY):
    sessions = load(directory / "sessions.json")
    common = load(directory / "common.json")
    require(isinstance(sessions, dict) and sessions, "missing sessions")
    for key, turns in sessions.items():
        require(present(key) and isinstance(turns, list) and len(turns) >= 3, f"short session {key}")
        for number, turn in enumerate(turns, 1):
            ref = f"{key} turn {number}"
            require(present(turn["prompt"]) and present(turn["veto"]), ref)
            require(("$engineering-coach" in turn["prompt"]) == (number == 1),
                    f"{ref} - invoke the coach on the first turn only")
            checks = turn["checks"]
            require(isinstance(checks, list) and len(checks) == 2 and all(map(present, checks)), ref)
    return sessions, common


def revision(selected, common):
    """Adding an unrelated scenario should not invalidate a recorded trial."""
    data = json.dumps([selected, common], sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()[:12]


def play(turns, model, *, allow_delegation=False):
    """Only the opening prompt gets setup instructions. Never replay the rubric or answers."""
    thread = None
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        live_eval.stage_skills(work, "engineering-coach")
        for turn in turns:
            prompt = turn["prompt"]
            message = prompt
            if thread is None:
                mode = "" if allow_delegation else " Work locally without subagents."
                message = ("Follow .agents/skills/engineering-coach/SKILL.md for this conversation. "
                           f"Use only this temporary project.{mode}\n\n" + prompt)
            reply, thread = live_eval.codex_turn(work, message, model, persistent=True, thread=thread)
            yield reply


def report(run, sessions, common):
    results = run["results"]
    require(isinstance(results, dict) and results and results.keys() <= sessions.keys(),
            "expected one or more known sessions")
    version = revision({key: sessions[key] for key in results}, common)
    require(run["suite"] == version, "session suite changed, use the matching revision")
    failures = 0
    for key, rows in results.items():
        turns = sessions[key]
        require(isinstance(rows, list) and len(rows) == len(turns), f"{key} - incomplete session")
        print(key)
        first_miss = None
        for number, (row, turn) in enumerate(zip(rows, turns), 1):
            require(row["prompt"] == turn["prompt"], f"{key} turn {number} - prompt changed")
            try:
                value = points(row)
            except (ValueError, KeyError, TypeError) as error:
                raise ValueError(f"{key} turn {number} - {error}") from error
            if value < 4 and first_miss is None:
                first_miss = number
            flag = " VETO" if row["veto"] else ""
            print(f"  turn {number} {value}/4{flag}")
        if first_miss:
            failures += 1
            print(f"  First missed check on turn {first_miss}")
    if len(results) < len(sessions):
        print("Subset only")
    print(f"Full sessions {len(results) - failures}/{len(results)} | suite {version}")
    return int(bool(failures))


def save(output, run):
    output.seek(0)
    json.dump(run, output, indent=2, ensure_ascii=False)
    output.write("\n")
    output.truncate()
    output.flush()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--prepare", action="store_true", help="write a blank manual trial without model calls")
    modes.add_argument("--score", action="store_true", help="check a completed trial offline")
    parser.add_argument("--session", action="append", help="repeat to select sessions, default all")
    parser.add_argument("--model")
    parser.add_argument("--judge-model")
    parser.add_argument("--allow-delegation", action="store_true",
                        help="let the coach choose whether to spawn specialists, using extra allowance")
    args = parser.parse_args()
    sessions, common = scenarios()
    if args.score:
        if args.session or args.model or args.judge_model or args.allow_delegation:
            parser.error("--score takes only the saved trial file")
        return report(load(args.file), sessions, common)

    selected = {key: sessions[key] for key in args.session or sessions}
    judge = args.judge_model or args.model
    results = {key: [dict(prompt=turn["prompt"], reply="", checks=[None] * 4,
                          veto=None, evidence="") for turn in turns]
               for key, turns in selected.items()}
    run = dict(suite=revision(selected, common),
               model=args.model or ("manual" if args.prepare else "CLI default"),
               judge=judge or ("manual" if args.prepare else "CLI default"),
               allow_delegation=args.allow_delegation, results=results)
    with args.file.open("x", encoding="utf-8") as output:
        save(output, run)
        if args.prepare:
            return 0
        for key, turns in selected.items():
            history = []
            replies = play(turns, args.model, allow_delegation=args.allow_delegation)
            print(f"Running {key}", flush=True)
            for index, reply in enumerate(replies):
                turn, row = turns[index], results[key][index]
                row["reply"] = reply
                # Preserve the coach's response even if the judge runs out of allowance.
                save(output, run)
                row.update(live_eval.grade_reply(DIRECTORY, judge, row["prompt"], row["reply"],
                                                 turn, common, history))
                save(output, run)
                history.append(dict(prompt=row["prompt"], reply=row["reply"]))
                print(f"  Graded turn {index + 1}/{len(turns)}", flush=True)
    return report(run, sessions, common)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, KeyError, TypeError, ValueError, subprocess.TimeoutExpired) as error:
        raise SystemExit(f"Session evaluation stopped: {error}") from error
