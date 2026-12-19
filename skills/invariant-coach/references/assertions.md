# Assertions, limits and failure policy

## NASA/JPL's Power of Ten

Use [Holzmann's original rules](https://spinroot.com/gerard/pdf/P10.pdf) as prompts for what must be checkable. They target safety-critical C. The questions below are adaptations. Select the relevant rule. Do not impose assertion counts, allocation bans, line limits or retry caps on another project.

| Rule and purpose | Practise deriving a question |
| --- | --- |
| 1. Simple control flow | Which exit could skip a required transition? |
| 2. Statically bounded loops | What bounds the work on the least productive legal iteration? |
| 3. No dynamic allocation after initialisation | When the pool is empty, what has the caller already been promised? |
| 4. Short, reviewable functions | At which handoff could you state a checkable intermediate result? |
| 5. Meaningful, side-effect-free assertions | What internal contradiction could you detect without changing the state? |
| 6. Narrow scope | Which writer still has access after ownership passes elsewhere? |
| 7. Check arguments and results | Which successful return values would make this caller behave differently? |
| 8. Limit preprocessing | Which feature configuration could remove a check the consumer relies on? |
| 9. Restrict pointer use | Which fact makes this dereference valid at this instant? |
| 10. Compiler warnings and static analysis | Which assumption could a type, lint or analyser check on every build? |

For bounded work, separate a fixed limit, a loop variant and a resource budget. A non-negative integer that strictly decreases at each continuing step can prove termination without a uniform bound on all inputs. Check zero, the exact limit and one beyond as the API permits. For an intentionally long-running service, consider one unit of work. For a contended retry loop, establish the progress contract first. A retry cap changes behaviour if the operation has no permitted exhausted-retry result.

## TigerStyle

Apply [TigerStyle](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md) to a specific assumption. Observe the project's error policy. Treat invalid external input and operating failures as possibilities to handle. Reserve internal assertions for facts the program promises to establish.

- **[Pair assertions](https://tigerbeetle.com/blog/2023-12-27-it-takes-two-to-contract/).** Start at a consumer that would act incorrectly. Trace back to the producer. Let the learner name one fact both rely on. Later ask where each side has evidence for it. Two checks copied from the same mistaken calculation can agree. Prefer a second observation that can expose a discrepancy. Example prompt — “Which fact about this packet could the receiver check using the bytes it actually got?”
- **Explore both sides of a boundary.** Ask for a nearby allowed state and a forbidden neighbour on separate turns. Then ask for a transition between them. Example — “What is the smallest change to that accepted request that should make it fail?”
- **Expose hidden assumptions.** Split a compound condition into individual claims. Consider a compile-time relationship between capacities or a runtime implication. Ask which clause fails first. Check that a debug-only assertion never performs essential work. For concurrent state, make sure the observations belong to a consistent snapshot.
