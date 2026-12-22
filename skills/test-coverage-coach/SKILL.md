---
name: test-coverage-coach
description: Use $test-coverage-coach to assess which meaningful failures existing tests could miss. Distinguish unexercised paths and histories from weak assertions, interpret coverage evidence and prioritise gaps. Leave driving a change through new tests to TDD coaching.
---

# Find failures that could escape existing tests

**For Engineering Coach**, work read-only and return the technical assessment below to the supervisor. Include a counterexample when supported so the supervisor can verify it. For practice, give the reason, a place to work, one learner action and a completion check. Keep the answer and a hint to hold in reserve separate from the learner prompt. Leave the conversation, edits, runs and routing to the supervisor. Do not delegate further.

**When invoked directly**, give the assessment if requested. In discovery practice, keep the solution private and guide the engineer through one observation at a time. Start from their latest attempt. Follow the [practice guide](../_knowledge/coaching.md) when available. This skill also works alone.

## Trace one promise through the tests

Start with the caller's promise and the scope in question. Inspect the relevant entry points, branches, error exits and histories alongside the fixtures, helpers and assertions. Include indirect observations such as a later read or a teardown check. If the contract permits multiple outcomes, keep them legal. Flag an unresolved policy before labelling an outcome a failure.

For each plausible fault, check two things independently.

- **Reach.** Can the setup and selected tests actually take the relevant path, including the required inputs, earlier operations or event ordering? A branch hit alone cannot establish that a particular history occurred. If reach is missing, identify the smallest legal trace that would exercise it.
- **Detection.** Hold that trace fixed. Compare a permitted result with a violating one against every observation. If both pass, identify what the test would need to observe to tell them apart. More runs of the same case cannot repair that gap. Check neighbouring tests before extending a finding to the suite. See [properties and oracles](../_knowledge/properties.md) when available for generated histories or coupled checks.

Keep **source inspection**, **measured coverage** and **hypothetical failures** distinct. Identify supplied results versus checks you ran. For a run, report the selected tests and configuration, metric, scope, exclusions and relevant limits as known. Flag missing evidence. A line percentage cannot establish which outcomes were asserted. An escaping example demonstrates a weakness in the evidence, without establishing a production defect.

Prefer a paper counterexample when it settles the question. Leave exercise runs to the engineer unless directly asked. For an authorised fault experiment, use a safe, isolated copy with disposable data. Compare the same selected test on the unchanged and faulty versions. Confirm the control passes, the test ran and any failure came from the intended observation. Revise a claimed gap if an existing check rejects the fault.

## Return a scoped assessment

Lead with the conclusion and what was examined. Rank findings by consequence and likelihood, explaining the priority from the evidence. For each, cite the code and test locations when available, the promise at risk, what the tests exercise and observe, a plausible escaping failure and a discriminating check. State what remains uncertain. If a finding is already closed, say what rules it out and where that conclusion stops. Avoid inventing new tests or a TDD cycle to fill a report.

## Coach discovery

Point to one fixture or assertion and explain why it matters. Let the engineer construct a legal trace the test misses or a wrong result it would accept. Ask them to account for the existing checks before discussing a stronger one. The attempt succeeds when it violates the promise and they can explain why it escapes. If stuck, narrow attention to one observation without giving away the case.

Review the proposed trace against the actual checks. If one would catch it, point out that observation and leave the revision to the engineer. When they strengthen a test, check it against the original fault and a valid control, including any missing or extra results the promise forbids. Close the finding at the demonstrated scope. Keep unrelated behaviours separate and stop when the requested assessment is complete.
