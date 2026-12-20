# coildiff

The shortest diff of two lists, written in [Rattle](https://github.com/anthropics/rattle), with contracts that say exactly what it returns.

```rust
diff(b"kitten", b"mitten"); // Remove, Insert, and Keep five times, in an order that fits both
diff(&old_lines, &new_lines); // for elements of any type with ==
```

> [!WARNING]
> **Rattle proves every contract here, but Rattle itself is an unaudited research preview with known holes.** Its front end is trusted and not verified, and this specification has had no independent review.

`diff(old, new)` gives a list of steps, each `Keep`, `Remove` or `Insert`. [`Script`](coildiff/specs/Script.antt) says in 23 lines what it promises:

| Clause | Promises |
|---|---|
| `fits` | The steps go through both lists from the start to the end. `Keep` is only for elements that are equal by their own `==`, so the steps turn the old list into the new one |
| `shortest` | No other steps that fit have fewer changes |

It also ends and doesn't panic, if the elements' own `==` and `!=` do neither run forever nor panic. It needs nothing else from its caller: no number in it overflows, however long the lists are. If memory runs out, the program ends.

It is the algorithm of [Eugene W. Myers](https://doi.org/10.1007/BF01840446), without the variant that needs only linear memory. The time grows with the length of both lists times the number of changes, and the memory with the square of that number. So it suits texts that have much in common, and two files with 10,000 different lines take some gigabytes.

## To do

- [x] Prove that the steps fit, and that none are shorter ([`Goals`](coildiff/proofs/Goals.antt), and the laws behind it in [`DistanceLaws`](coildiff/proofs/DistanceLaws.antt), [`RowLaws`](coildiff/proofs/RowLaws.antt) and [`WalkLaws`](coildiff/proofs/WalkLaws.antt))
- [x] Plant the bugs of [`bugs.py`](tests/bugs.py), and require that the proofs refuse each ([`refused.py`](tests/refused.py))
- [ ] Use the variant with linear memory
- [ ] Split a text into lines, and write the result as a unified diff

## Checks

`ci/verify.sh` runs the first four. GitHub [runs all five](.github/workflows/ci.yml) where its machine has enough memory for Rattle, and [`prove_locally.sh`](ci/prove_locally.sh) does on your own, and can show the result at the commit. [`logic.py`](tests/logic.py) needs no Rattle: it takes the contracts out, tests what is left as ordinary Rust, and plants bugs that the tests have to find.

1. [`check_policy.py`](ci/check_policy.py) refuses build files that skip proofs, assume axioms or call foreign code, and proofs that nothing checks.
2. `bazel build //...` checks the proofs.
3. `bazel test //...` runs the unit tests.
4. [`differential.py`](tests/differential.py) follows the steps of the executable for all pairs of short texts and for random ones, and compares the number of changes with a table of all longest common subsequences. The proofs don't replace this, since Rattle's front end is trusted and not verified.
5. [`refused.py`](tests/refused.py) plants bugs in the source, and fails unless the proofs refuse each. `prove_locally.sh` and GitHub run it after the others, in their own copy, since it changes files.

## Using it

Rattle itself has no package registry. Copy the folder `coildiff/` to your own Bazel workspace, and add `//coildiff` to the `deps` of your crate. The build then checks the proofs on your side too.

## Building

You need x86-64 Linux with AVX2 and 16 GiB of memory.

```sh
ci/install_toolchain.sh ~/rattle   # gets Rattle, its compiler and Bazel, and writes user.bazelrc
ci/verify.sh
```

Rattle has no releases yet, so the compiler is [our build](https://github.com/iluebbe/coilback/releases/tag/toolchain-3237c14) of the commit in [`toolchain/pin.env`](toolchain/pin.env), which also has its hash. To trust nobody, [bootstrap it](https://github.com/anthropics/rattle/blob/main/rattle/README.md#building-from-source) yourself, in hours and with 32 GiB of memory, put it in `~/rattle/rattle/build/rattle`, and write its hash there.

## License

[Apache License 2.0](LICENSE), the same as Rattle. [`NOTICE`](NOTICE) says whose work this is. This project isn't by Anthropic.
