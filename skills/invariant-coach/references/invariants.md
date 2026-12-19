# Derive the rule from the code

Choose the row matching the uncertainty. Each sample question is a separate turn. Substitute the real symbols and values.

| Clue | Reasoning move | Example challenge |
| --- | --- | --- |
| A word has two meanings | Use [Example Mapping](https://cucumber.io/blog/bdd/example-mapping-introduction/). Make two plausible policies disagree on one input. | “One booking ends at 10 and another starts at 10. What does the caller expect?” |
| A function returns a value | Derive a postcondition relating input and output. Avoid forcing a state invariant onto a pure function. | “For a sorted result with the right length, what wrong output would still pass?” |
| A loop builds a result | Use [Gries's derivation](https://www.cs.cornell.edu/gries/july2016/StandardStrategyForInvariantsAndLoops.pdf). Replace all input with the part already processed. Later check entry, preservation, exit and termination separately. | “Just before iteration i, which records should the running total describe?” |
| A guard feels arbitrary | Use [backwards reasoning](https://www.cs.utexas.edu/~EWD/transcriptions/EWD04xx/EWD472.html). Substitute the update into the desired postcondition. Check machine arithmetic separately. | “After advancing by n, what inequality must the new cursor satisfy?” |
| Two representations of one fact | Use a [representation invariant](https://web.mit.edu/6.102/www/sp26/classes/07-abstraction-functions-rep-invariants/). Describe the abstract value first. Check both directions and when temporary disagreement is observable. | “Both indexes have three entries. What lookup could still disagree?” |
| A mutation, rejection or retry | Track what may change and what must stay unchanged, the frame condition. Check the next call as well as the return value. | “After a failed rename, what could a second lookup tell you that the error code cannot?” |
| A resource changes hands | Track one identity, who owns each obligation, and all paths that transfer or discharge it. Try conservation when states are disjoint. | “At this early return, who is responsible for returning the permit?” |
| A proof gets stuck | Find two states satisfying the proposed rule where the same next step has different consequences. Ask for the missing relationship. | “The output prefix is right in both runs. Which other value does the next branch inspect?” |

An invariant needs a scope. A fact may hold at every loop head, at each public return, under an ownership condition, or at every observable transition. Keep assumptions, result guarantees, preserved facts and eventual progress separate. Ask for establishment, then one preserving transition, then the exit argument on different turns.

## Work backwards from a consumer

Suppose a block reader returns a slice of exactly `n` bytes and advances a cursor only on success. Its caller retries after more data arrives. Sketch two transitions privately.

| Return | Caller can rely on | Evidence to inspect |
| --- | --- | --- |
| Success | Bytes equal the original range beginning at the old cursor. The next unread position follows that range. | Compare with a labelled input and the next read. A length check alone accepts the wrong slice. |
| Incomplete | The retry starts at the same byte. | Retry after appending the missing suffix and compare with reading the complete input once. |

For a buffer of length `L` and cursor `p`, derive `p + n <= L` in mathematical integers. On an unsigned machine, establish `p <= L` before subtracting, then compare `n <= L - p`, or use checked addition. Try zero, exact fit and one beyond where legal. A parser that consumes zero bytes can meet this local bound and still leave its caller looping forever.

For a loop copying records, “the cursor stays in bounds” lacks the relation between bytes and records. Strengthen it at the loop head with “the output represents precisely the first i complete records, and the cursor is their encoded length”. Check the base case, then each continue, break and error path. For termination, identify a quantity that falls on every continuing path. A retry with unchanged input needs a separate progress argument.

When a proposed witness violates a private helper's precondition, follow the public path that supplies it. If a checked constructor excludes the state, move the exercise to the constructor or the test's sensitivity. A debug assertion on its own may leave a release path open.
