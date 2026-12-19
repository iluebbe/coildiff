#!/usr/bin/env python3
"""Checks the built program's diffs, and compares their length with a table of all longest common subsequences.

The proofs are about MIR, and the front end that writes MIR is trusted. So this tests the executable.
"""

import argparse
import itertools
import random
import struct
import subprocess
import sys


def fewest(old, new):
    """How many changes have to be, from the longest common subsequence, row by row."""
    above = [0] * (len(new) + 1)
    for a in old:
        row = [0]
        for j, b in enumerate(new):
            row.append(above[j] + 1 if a == b else max(above[j + 1], row[j]))
        above = row
    return len(old) + len(new) - 2 * above[-1]


def fault(old, new, edits):
    """What is wrong with the edits, or None."""
    i = j = changes = 0
    for edit in edits:
        if edit == ord("="):
            if i == len(old) or j == len(new) or old[i] != new[j]:
                return f"keeps what differs at {i} and {j}"
            i, j = i + 1, j + 1
        elif edit == ord("-"):
            i, changes = i + 1, changes + 1
        else:
            j, changes = j + 1, changes + 1
    if (i, j) != (len(old), len(new)):
        return f"ends at {i} and {j}"
    wanted = fewest(old, new)
    return None if changes == wanted else f"makes {changes} changes instead of {wanted}"


def fixed_cases():
    """All pairs of texts of up to four letters out of two, and a few special ones."""
    texts = [bytes(text) for size in range(5) for text in itertools.product(b"ab", repeat=size)]
    yield from itertools.product(texts, repeat=2)
    yield b"ABCABBA", b"CBABAC"
    yield b"", b"x" * 40
    yield b"x" * 40, b""
    yield b"x" * 40, b"y" * 40
    yield b"same" * 50, b"same" * 50


def random_cases(source, count):
    for _ in range(count):
        letters = source.choice([b"ab", b"abcd", bytes(range(256))])
        old = bytes(source.choices(letters, k=source.randrange(40)))
        if source.randrange(2):
            yield old, bytes(source.choices(letters, k=source.randrange(40)))
            continue
        new = bytearray(old)
        for _ in range(source.randrange(6)):
            at = source.randrange(len(new) + 1)
            if source.randrange(2):
                del new[at : at + source.randrange(1, 4)]
            else:
                new[at:at] = source.choices(letters, k=source.randrange(1, 4))
        yield old, bytes(new)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program")
    parser.add_argument("--cases", type=int, default=20000, help="how many random pairs")
    parser.add_argument("--seed", type=int, default=random.randrange(2**32))
    options = parser.parse_args()
    print(f"seed {options.seed}")

    cases = [*fixed_cases(), *random_cases(random.Random(options.seed), options.cases)]
    message = b"".join(struct.pack("<I", len(text)) + text for case in cases for text in case)
    output = subprocess.run([options.program], input=message, stdout=subprocess.PIPE, check=True).stdout
    at = 0
    for old, new in cases:
        (size,) = struct.unpack_from("<I", output, at)
        edits = output[at + 4 : at + 4 + size]
        at += 4 + size
        wrong = fault(old, new, edits)
        if wrong:
            sys.exit(f"the diff of {old!r} and {new!r} {wrong}: {edits.decode()}")
    if at != len(output):
        sys.exit(f"{len(output) - at} bytes too many")
    print(f"{len(cases)} diffs are right and the shortest")


if __name__ == "__main__":
    main()
