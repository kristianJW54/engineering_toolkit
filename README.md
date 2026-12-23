# Engineering toolkit

Reusable agent skills for working through engineering decisions in your own code. Skills share a [knowledge library](skills/_knowledge) and keep their own exercises. The evaluation prompts and scoring keys stay here.

## Start with Engineering Coach

Use [`$engineering-coach`](skills/engineering-coach/SKILL.md) for coaching across design, review, documentation, implementation and testing. Describe the work and which part you want to practise. You can change direction mid-session.

> $engineering-coach Help me design the memtable seal operation. Let's agree on the API and then test it.

**You do the engineering by default.** Once you establish a rule, the coach points you to one place to apply it and explains how to check your work. It reviews your attempt against that rule before moving on. You can ask for a specific example or command without handing over the exercise.

An agreed plan leaves the first unfinished step open. A follow-up such as “How?” or a question about Rust gets enough explanation to let you continue the same exercise. If you bring back a draft or a passing test, the coach reviews what it establishes before you move on. You can ask for just a definition, pause the work or stop. See [worked conversations](skills/engineering-coach/references/continuity.md).

The coach picks [one practical exercise](skills/_knowledge/coaching.md) based on your goal, the decision you want to practise and the evidence you still need. For the same [lock-bit method](skills/engineering-coach/references/decisions.md#lock-bit-practice), that might mean sketching who owns release, controlling a contested interleaving or writing a regression. If the evidence changes, so can the exercise.

TDD is one way to guide a change. Property checks, fuzzing, deterministic replay and smoke tests answer different questions and can be useful with or without TDD. The coach explains why a move fits and leaves you the action.

In TDD you choose the example, write the test, predict and observe red, implement the change and decide what to refactor. The coach helps diagnose surprises and keeps the steps tied to your original objective. For example, ownership can rule out calls through a consumed handle, while a read-back test checks whether data survives sealing. You get one coaching conversation. Session state stays in that conversation unless you ask to save a handoff.

| Specialist | Contribution | Evaluation |
| --- | --- | --- |
| [Invariant Coach](skills/invariant-coach/SKILL.md) | Derive a rule, check reachability and identify a counterexample | [Cases](evals/invariant-coach/README.md) |
| [Contract Designer](skills/contract-designer/SKILL.md) | Try a proposed interface against a real caller, misuse or early exit | [Cases](evals/contract-designer/README.md) |
| [Rust Master](skills/rust-master/SKILL.md) | Check what Rust guarantees and what your implementation still needs to establish | [Cases](evals/rust-master/README.md) |
| [Test Coverage Coach](skills/test-coverage-coach/SKILL.md) | Find a path the suite misses or a wrong result the assertions accept | [Cases](evals/test-coverage-coach/README.md) |
| [TDD Coach](skills/tdd-coach/SKILL.md) | Choose the observation, drive the test cycle and check the evidence | [Cases](evals/tdd-coach/README.md) |

Engineering Coach is the only coach configured for implicit invocation. The five specialists are available explicitly for standalone use. The coach can ask for a complete technical consultation or an exercise tailored to your current attempt. A specialist can supply the answer privately while you practise deriving it. The supervisor chooses a mode from context. You can also ask for a mode explicitly.

| Mode | When and how it works |
| --- | --- |
| Quick | A focused hint or explanation stays local. |
| Investigative | For substantive work the coach requests two independent, read-only investigations. It chooses expertise by the question, checks both reports and selects one next action. If delegation is unavailable, it discloses the local fallback. |
| Practical | You apply the finding in documentation, a comment, code or a test. The coach reviews your work against the invariant. |

The same conversation can move from investigation to action in one turn. A follow-up uses the existing evidence unless something material changes. To avoid delegation, ask to work locally. Independent agents may consume additional model usage.

### How the coach checks advice

Each specialist contribution and the combined reply are scored separately for fit, evidence, agency and progress. The coach uses 4/4 advice, repairs near misses and rejects unsafe or unsupported conclusions. An accurate answer that abandons an open exercise fails. These scores assess the guidance. Your work and its observed results determine when the goal is met. See [worked decisions](skills/engineering-coach/references/decisions.md) and the [supervisor benchmark](evals/engineering-coach/README.md).

Try “Show a short audit of the advice on this turn and why you chose that next step.” For a checkpoint, ask “What have we established, what have we tested, and what should I do next?”

### Choose your installation scope

For personal use across projects, run `.\scripts\install.ps1 --user` in PowerShell or `bash scripts/install.sh --user` in Bash. This links into `~/.agents/skills/`. Install the full toolkit to make all specialists available. Append a specialist name for standalone use. Use the same arguments with the uninstall script to remove personal links. Choose one scope per skill to avoid duplicate discovery.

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

The installer creates a [Codex skill link](https://developers.openai.com/codex/skills/) at `<project>/.agents/skills/<name>` for every toolkit folder containing `SKILL.md`. Append one or more names, such as `invariant-coach`, to select specific skills. On Windows, CPython uses a directory junction if Windows denies symlink privileges. Edits from either side change the same files. Keep the toolkit checkout in place.

Rerun the installer after upgrading from the original layout. It also links `_knowledge` alongside the skills and keeps it until the last toolkit skill is unlinked. It keeps matching links and refuses to overwrite an existing copy or unrelated link. If a skill doesn't appear, restart Codex in the target project. Git may list linked files as untracked, especially with Windows junctions. To keep links local, add one line per linked folder, such as `/.agents/skills/engineering-coach` and `/.agents/skills/_knowledge`, to the target project's `.git/info/exclude`.

To remove only the invariant specialist link, run `.\scripts\uninstall.ps1 ..\Ordinum-rs invariant-coach` or `bash scripts/uninstall.sh ../Ordinum-rs invariant-coach`. Omit the name to remove all matching toolkit links. Uninstall before moving the toolkit. The scripts leave the original skill files and any local Git exclusions in place.

### Use the coach

Open the project and select a symbol, test or diff. Try any one of these prompts.

- `$engineering-coach Review this flush path with me. Record assumptions and evidence as we go.`
- `$engineering-coach Challenge the assertion in memtable_concurrent_writers_same_key. Keep my existing setup.`
- `$engineering-coach Teach me how to derive an invariant for this iterator loop. Give me one hint at a time.`

### Explore the material

| Goal | Start here |
| --- | --- |
| Derive what must hold at a boundary | [Contracts and invariants](skills/invariant-coach/references/invariants.md) · [Assertions and resource limits](skills/invariant-coach/references/assertions.md) |
| Find tests that pass for the wrong reason | [Properties and oracles](skills/_knowledge/properties.md) · [Test design and TDD](skills/invariant-coach/references/experiments.md) |
| Reason about histories | [Storage and crash recovery](skills/_knowledge/storage.md) · [Concurrency and unsafe Rust](skills/_knowledge/concurrency.md) |
| Compare good and incorrect approaches | [Coaching dialogues](skills/invariant-coach/examples/dialogues.md) · [Executable Rust examples](skills/invariant-coach/examples/oracles.rs) |
| Measure a change | [Benchmark guide](evals/invariant-coach/README.md) |

Each note links its sources beside the reasoning they support. The storage examples use fictional contracts. Verify the actual project's promises before applying one.

## Validate changes

From the repository root, use Bash or Git Bash with Python 3.10+ and Rust installed.

```bash
bash scripts/validate.sh
```

This tests installation and removal in temporary projects, checks local documentation links, evaluation data and scoring, then compiles and runs the Rust examples. It works offline. To run only the installer tests in PowerShell use `py -3 scripts/test_skill_links.py`.

The [session benchmark](evals/engineering-coach/README.md#same-session-benchmark) checks whether the coach keeps the exercise alive across short replies, side questions and revised work. You can read the [lock-bit trial with two specialist reviewers](evals/engineering-coach/claim-trial.json) or [append review trial](evals/engineering-coach/review-trial.json) and score the recorded grades offline. A live run uses model allowance.

## Add another skill

The [specialist roadmap](docs/specialist-sketches.md) covers the three recent additions and sketches Systems Designer, Rust Safety Comment Coach and Refactor Coach. Each proposal includes a first evaluation.

The supervisor looks at sibling skill descriptions and shared note titles when choosing an exercise. Give a specialist a clear description of the decisions it can help with. Describe what it returns when consulted by the supervisor. For a new technique, a focused note under `skills/_knowledge/` may be sufficient. There is no fixed list of specialist names to update.

Keep the behaviour and selection criteria in `skills/<name>/SKILL.md`. Put reusable concepts in `skills/_knowledge/` and link them from each skill with `../_knowledge/<topic>.md`. Keep skill-specific guidance in `references/` and worked examples in `examples/` inside that folder. Use the same lowercase hyphenated name under `evals/` for cases, grading criteria and scored examples. The [benchmark script](scripts/benchmark.py) takes the skill name as its first argument. [validate.sh](scripts/validate.sh) discovers skill suites and Python tests automatically. Add any language-specific executable checks there.
