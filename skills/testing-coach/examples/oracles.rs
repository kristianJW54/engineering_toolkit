//! Hand-worked oracles for a fictional versioned store.
//! Each test shows a weak check accepting a bad result, then distinguishes it
//! from a legal control. No real engine, dependencies or I/O are involved.

#[test]
fn exact_fit_is_allowed() {
    let faulty = |used: usize, capacity: usize| used < capacity;
    let correct = |used: usize, capacity: usize| used <= capacity;
    assert!(faulty(2, 4)); // The old example stays green.
    let cases = [(0, 0, true), (3, 4, true), (4, 4, true), (5, 4, false)];
    let accepts = |fits: fn(usize, usize) -> bool| {
        cases
            .iter()
            .all(|&(n, free, expected)| fits(n, free) == expected)
    };
    assert!(accepts(correct));
    assert!(!accepts(faulty));
}

#[test]
fn a_rejected_update_must_preserve_the_old_value() {
    // The observations are (operation succeeded, value read on the next call).
    let correct = (false, Some(7));
    let faulty = (false, None);
    let accepts = |(ok, next): (bool, Option<u8>)| !ok && next == Some(7);
    assert!(!faulty.0); // Error-only assertion.
    assert!(accepts(correct));
    assert!(!accepts(faulty));
}

#[test]
fn recovery_distinguishes_atomicity_from_durability() {
    // Only one atomic batch, writing (1,1) over (0,0). No later writes.
    let accepts = |acknowledged: bool, pair| pair == (1, 1) || (!acknowledged && pair == (0, 0));
    let lost = (0, 0);
    assert_eq!(lost.0, lost.1); // Atomic-looking, even after loss.
    assert!(!accepts(true, lost));
    assert!(accepts(true, (1, 1)));
    assert!(accepts(false, lost));
    assert!(accepts(false, (1, 1))); // The reply may have been lost.
    for acknowledged in [true, false] {
        assert!(!accepts(acknowledged, (0, 1)));
        assert!(!accepts(acknowledged, (1, 0)));
    }
}

#[test]
fn a_rewrite_must_preserve_each_retained_view() {
    // One key, unique sequence numbers. None represents a deletion.
    let read = |versions: &[(u8, Option<char>)], at: u8| {
        versions
            .iter()
            .filter(|(seq, _)| *seq <= at)
            .max_by_key(|(seq, _)| *seq)
            .and_then(|(_, value)| *value)
    };
    let original = [(1, Some('a')), (2, Some('b')), (3, None)];
    let correct = &original[1..]; // Only views 2 and 3 are retained.
    let faulty = &original[2..];
    assert_eq!(read(faulty, 3), read(&original, 3)); // Latest only.
    let accepts = |versions: &[(u8, Option<char>)]| {
        read(versions, 2) == Some('b') && read(versions, 3).is_none()
    };
    assert!(accepts(&original));
    assert!(accepts(correct));
    assert!(!accepts(faulty));
}
