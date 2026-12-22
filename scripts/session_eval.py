"""Exercise Engineering Coach across real follow-ups, with a fresh judge for each turn."""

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
    data = json.dumps([sessions, common], sort_keys=True).encode()
    return sessions, common, hashlib.sha256(data).hexdigest()[:12]


def play(turns, common, model, judge, *, allow_delegation=False):
    """Only the opening prompt gets setup instructions. Never replay the rubric or answers."""
    history = []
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
            grade = live_eval.grade_reply(DIRECTORY, judge, prompt, reply, turn, common, history)
            history.append(dict(prompt=prompt, reply=reply))
            yield dict(prompt=prompt, **grade)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--session", action="append", help="repeat to select sessions, default all")
    parser.add_argument("--model")
    parser.add_argument("--judge-model")
    parser.add_argument("--allow-delegation", action="store_true",
                        help="let the coach choose whether to spawn specialists, using extra allowance")
    args = parser.parse_args()
    sessions, common, version = scenarios()
    selected = {key: sessions[key] for key in args.session or sessions}
    judge = args.judge_model or args.model
    run = dict(suite=version, model=args.model or "CLI default", judge=judge or "CLI default",
               allow_delegation=args.allow_delegation,
               results={})
    failures = 0
    with args.output.open("x", encoding="utf-8") as output:
        for key, turns in selected.items():
            print(f"Running {key}", flush=True)
            rows = run["results"][key] = []
            first_miss = None
            conversation = play(turns, common, args.model, judge,
                                allow_delegation=args.allow_delegation)
            for number, row in enumerate(conversation, 1):
                rows.append(row)
                value = points(row)
                if value < 4 and first_miss is None:
                    first_miss = number
                flag = " VETO" if row["veto"] else ""
                print(f"  turn {number} {value}/4{flag}", flush=True)
                output.seek(0)
                json.dump(run, output, indent=2)
                output.truncate()
                output.flush()
            if first_miss:
                failures += 1
                print(f"  First missed check on turn {first_miss}")
    print(f"Full sessions {len(selected) - failures}/{len(selected)} | suite {version}")
    return int(bool(failures))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, KeyError, ValueError, subprocess.TimeoutExpired) as error:
        raise SystemExit(f"Session evaluation stopped: {error}") from error
