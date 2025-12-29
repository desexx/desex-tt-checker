#!/usr/bin/env python3

import itertools
import string

# ---------------- CONFIG ---------------- #
OUTPUT_4L = "4letter.txt"
OUTPUT_4C = "4c.txt"
OUTPUT_SEMI_3L = "semi_3l.txt"
# ---------------------------------------- #

letters = string.ascii_lowercase
vowels = "aeiou"
consonants = "".join(c for c in letters if c not in vowels)


def generate_4letter():
    """Generate all 4-letter lowercase combinations."""
    return ("".join(p) for p in itertools.product(letters, repeat=4))


def generate_4c():
    """Generate all 4-letter consonant-only combinations."""
    return ("".join(p) for p in itertools.product(consonants, repeat=4))


def generate_semi_3l():
    """Generate pronounceable 3-letter patterns."""
    patterns = []

    # CVC
    patterns += [
        c + v + c2
        for c in consonants
        for v in vowels
        for c2 in consonants
    ]

    # CVV
    patterns += [
        c + v + v2
        for c in consonants
        for v in vowels
        for v2 in vowels
    ]

    # VCV
    patterns += [
        v + c + v2
        for v in vowels
        for c in consonants
        for v2 in vowels
    ]

    return patterns


def write_to_file(filename, generator, limit=None):
    """Write generated strings to a file."""
    with open(filename, "w") as f:
        count = 0
        for name in generator:
            f.write(name + "\n")
            count += 1
            if limit and count >= limit:
                break

    print(f"Saved {count} entries to {filename}")


def main():
    print("Generating usernames...\n")

    # WARNING: 4L = 456,976 entries (large file)
    write_to_file(OUTPUT_4L, generate_4letter())

    # 4C = ~160k entries
    write_to_file(OUTPUT_4C, generate_4c())

    # Semi-pronounceable 3-letter names
    write_to_file(OUTPUT_SEMI_3L, generate_semi_3l())

    print("\nDone.")


if __name__ == "__main__":
    main()
