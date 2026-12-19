//! Runs many cases in one process, for tests/differential.py.
//!
//! A case is two texts, each after its length of four bytes, lowest first. An answer is the length of the edits and one
//! letter for each.

use std::io::{self, Read, Write};

use coildiff::{Edit, diff};

fn text<'a>(input: &'a [u8], at: &mut usize) -> &'a [u8] {
    let size = [input[*at], input[*at + 1], input[*at + 2], input[*at + 3]];
    let start = *at + 4;
    *at = start + u32::from_le_bytes(size) as usize;
    &input[start..*at]
}

fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();

    let mut output: Vec<u8> = Vec::new();
    let mut at = 0;
    while at < input.len() {
        let old = text(&input, &mut at);
        let new = text(&input, &mut at);
        let edits = diff(old, new);
        output.extend_from_slice(&(edits.len() as u32).to_le_bytes());
        for edit in edits {
            output.push(match edit {
                Edit::Keep => b'=',
                Edit::Remove => b'-',
                Edit::Insert => b'+',
            });
        }
    }
    io::stdout().write_all(&output).unwrap();
}
