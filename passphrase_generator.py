"""Passphrase generator: makes strong passphrases from random common words.

Words are picked with the secrets module. Passphrases are printed to the
screen and never saved or sent anywhere.
"""

import argparse
import math
import secrets
import sys
from pathlib import Path

WORD_FILE = Path(__file__).with_name("words.txt")
MIN_LIST_SIZE = 1000
MIN_WORDS = 5
MAX_WORDS = 20
MAX_COUNT = 100
SEPARATORS = {"hyphen": "-", "dot": ".", "underscore": "_", "space": " "}


def load_words(path=WORD_FILE):
    """Return the word list, or raise ValueError if it is not safe to use."""
    words = Path(path).read_text(encoding="utf-8").split()
    # A short list, or one with repeats, would make passphrases weaker than
    # the strength shown to the user.
    if len(set(words)) != len(words):
        raise ValueError("the word list has repeated words")
    if len(words) < MIN_LIST_SIZE:
        raise ValueError(f"the word list needs at least {MIN_LIST_SIZE} words")
    if not all(word.isascii() and word.isalpha() and word.islower() for word in words):
        raise ValueError("the word list may only have the letters a to z")
    return words


def generate(words, length, separator="-", capitalize=False, number=False):
    """Return a passphrase of randomly picked words."""
    if length < 1:
        raise ValueError("a passphrase needs at least one word")
    # A word may be picked twice. Banning that would add nothing useful.
    picked = [secrets.choice(words) for _ in range(length)]
    if capitalize:
        picked = [word.capitalize() for word in picked]
    if number:
        # One random digit goes after one randomly chosen word.
        picked[secrets.randbelow(length)] += str(secrets.randbelow(10))
    return separator.join(picked)


def strength_bits(list_size, length, number=False):
    """Return the strength: each extra bit doubles the guesses needed."""
    bits = length * math.log2(list_size)
    if number:
        bits += math.log2(10 * length)  # 10 digits, in any of the positions
    return bits


def whole_number(low, high):
    """Return an argparse type that accepts whole numbers from low to high."""
    def check(text):
        try:
            number = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"{text!r} is not a whole number") from None
        if not low <= number <= high:
            raise argparse.ArgumentTypeError(f"must be from {low} to {high}")
        return number
    return check


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate strong passphrases from random words.")
    parser.add_argument("-w", "--words", type=whole_number(MIN_WORDS, MAX_WORDS), default=7,
                        help=f"words in each passphrase, {MIN_WORDS} to {MAX_WORDS} (default 7)")
    parser.add_argument("-c", "--count", type=whole_number(1, MAX_COUNT), default=1,
                        help=f"how many passphrases to make, 1 to {MAX_COUNT} (default 1)")
    parser.add_argument("-s", "--separator", choices=SEPARATORS, default="hyphen",
                        help="what goes between the words (default hyphen)")
    parser.add_argument("--capitalize", action="store_true",
                        help="start every word with a capital letter")
    parser.add_argument("--number", action="store_true",
                        help="add a random digit after one of the words")
    args = parser.parse_args(argv)

    try:
        words = load_words()
    except (OSError, ValueError) as error:
        print(f"Cannot use the word list: {error}", file=sys.stderr)
        return 1

    for _ in range(args.count):
        print(generate(words, args.words, SEPARATORS[args.separator], args.capitalize, args.number))
    # Sent to stderr so that only passphrases reach a pipe.
    bits = strength_bits(len(words), args.words, args.number)
    print(f"Strength: about {bits:.0f} bits each", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
