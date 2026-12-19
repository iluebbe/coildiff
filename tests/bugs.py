"""Bugs that the tests and the proofs have to find: a file, what it has once, and what to put there."""

BUGS = [
    ("diff.rt", "while i < old.len() || j < new.len()", "while i < old.len() && j < new.len()"),
    ("diff.rt", "if i < old.len() && j < new.len() && T::eq(&old[i], &new[j])", "if i < old.len() && j < new.len()"),
    ("diff.rt", "old.len() - i - 1 <= table", "old.len() - i <= table"),
    ("diff.rt", "edits.push(Edit::Remove)", "edits.push(Edit::Insert)"),
    ("diff.rt", "edits.push(Edit::Keep)", "edits.push(Edit::Remove)"),
    ("diff.rt", "a == old.len() && inserts + (a - removes) == new.len()", "a == old.len()"),
    ("diff.rt", "row.push(a)", "row.push(removes)"),
    ("diff.rt", "    while a < old.len()\n        && inserts + (a - removes) < new.len()\n", "    while a + 1 < old.len()\n        && inserts + (a - removes) < new.len()\n"),
    ("diff.rt", "if removed < inserted { inserted } else { removed }", "if removed < inserted { removed } else { inserted }"),
    ("diff.rt", "if before < old.len() { before + 1 } else { before }", "before"),
    ("diff.rt", "< new.len() { before } else { before - 1 }", "< new.len() { before - 1 } else { before - 1 }"),
]
