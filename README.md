# Engineering toolkit

Reusable agent skills for working through engineering decisions in your own code. Each skill travels with its reference notes and examples. The evaluation prompts and scoring keys stay here.

## Testing coach

[Testing Coach](skills/testing-coach/SKILL.md) helps you derive a rule, find a reachable counterexample and design a test that would catch it. It reads the relevant code, caller and tests, then asks one question at a time. You can ask for a hint, a worked example or a direct answer.

The skill now uses `$testing-coach`. This replaces the draft's `$discover-invariants` name and `skills/testing_coach` folder.

### Link skills to a project

Run the command for your platform from the toolkit root with Python 3.10+ installed. Pass an existing project directory. Relative paths are resolved from your current working directory.

**Windows PowerShell**

```powershell
.\scripts\install.ps1 ..\Ordinum-rs
```

**Linux, macOS or Git Bash**

```bash
bash scripts/install.sh ../Ordinum-rs
```

The installer creates a [Codex skill link](https://developers.openai.com/codex/skills/) at `<project>/.agents/skills/<name>` for every toolkit folder containing `SKILL.md`. Append one or more names, such as `testing-coach`, to select specific skills. On Windows, CPython uses a directory junction if Windows denies symlink privileges. Edits from either side change the same files. Keep the toolkit checkout in place.

Rerun the installer to pick up new skills. It keeps matching links and refuses to overwrite an existing copy or unrelated link. If a skill doesn't appear, restart Codex in the target project. Git may list linked files as untracked, especially with Windows junctions. To keep a link local, add its path, e.g. `/.agents/skills/testing-coach`, to the target project's `.git/info/exclude`.

To remove only the coach link, run `.\scripts\uninstall.ps1 ..\Ordinum-rs testing-coach` or `bash scripts/uninstall.sh ../Ordinum-rs testing-coach`. Omit the name to remove all matching toolkit links. Uninstall before moving the toolkit. The scripts leave the original skill files and any local Git exclusions in place.

### Use the coach

Open the project and select a symbol, test or diff. Try any one of these prompts.

- `$testing-coach Help me discover a failure case in this write path. Let me choose the input.`
- `$testing-coach Challenge the assertion in memtable_concurrent_writers_same_key. Keep my existing setup.`
- `$testing-coach Teach me how to derive an invariant for this iterator loop. Give me one hint at a time.`

### Explore the material

| Goal | Start here |
| --- | --- |
| Derive what must hold at a boundary | [Contracts and invariants](skills/testing-coach/references/invariants.md) · [Assertions and resource limits](skills/testing-coach/references/assertions.md) |
| Find tests that pass for the wrong reason | [Properties and oracles](skills/testing-coach/references/properties.md) · [Test design and TDD](skills/testing-coach/references/experiments.md) |
| Reason about histories | [Storage and crash recovery](skills/testing-coach/references/storage.md) · [Concurrency and unsafe Rust](skills/testing-coach/references/concurrency.md) |
| Compare good and incorrect approaches | [Coaching dialogues](skills/testing-coach/examples/dialogues.md) · [Executable Rust examples](skills/testing-coach/examples/oracles.rs) |
| Measure a change | [Benchmark guide](evals/testing-coach/README.md) |

Each note links its sources beside the reasoning they support. The storage examples use fictional contracts. Verify the actual project's promises before applying one.

## Validate changes

From the repository root, use Bash or Git Bash with Python 3.10+ and Rust installed.

```bash
bash scripts/validate.sh
```

This tests installation and removal in temporary projects, checks local documentation links, evaluation data and scoring, then compiles and runs the Rust examples. It works offline. To run only the installer tests in PowerShell use `py -3 scripts/test_skill_links.py`.

## Add another skill

Keep the behaviour and selection criteria in `skills/<name>/SKILL.md`. Put deeper source-backed notes in `references/` and worked examples in `examples/` inside that folder. Use the same lowercase hyphenated name under `evals/` for cases, grading criteria and scored examples. The [benchmark script](scripts/benchmark.py) takes the skill name as its first argument. Add the new skill's validation and executable checks to [validate.sh](scripts/validate.sh).
