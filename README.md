# Passphrase Generator

[![tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)

A small Python tool that makes **strong passphrases from random words**, such as `lotus-adapt-cougar`. A passphrase is easier to remember and type than a random password, so it suits the few secrets you must know by heart, like the one that opens your password manager.

## How it works

- Words are picked with Python's `secrets` module, which is made for security. The better-known `random` module is predictable and should not be used for this.
- The words come from [words.txt](words.txt), a list of 1,024 common English words. Each word picked adds 10 bits of strength.
- The strength comes from the random picking, not from keeping the list secret. The figure shown assumes the attacker already has the list.
- The tool checks the list each time it runs. It stops if the list is too short or has repeated words, because the strength shown would then be wrong.

## How to run

Python 3.10 or newer, no extra packages. Keep `words.txt` next to the script.

```
python passphrase_generator.py
python passphrase_generator.py --words 5 --count 3 --separator space
python passphrase_generator.py --capitalize --number
```

On Windows, use `py` in place of `python`.

| Option | Effect |
| --- | --- |
| `-w`, `--words N` | Words in each passphrase, 5 to 20 (default 7) |
| `-c`, `--count N` | How many passphrases to make, 1 to 100 (default 1) |
| `-s`, `--separator NAME` | What goes between words: `hyphen` (default), `dot`, `underscore` or `space` |
| `--capitalize` | Start every word with a capital letter |
| `--number` | Add a random digit after one of the words |

The exit code is `0` on success, `1` if the word list cannot be used and `2` if an option is not valid.

## Example output

Real output. Never use a passphrase you have seen published, including these.

```
$ python passphrase_generator.py
lotus-adapt-cougar-pelican-mattress-opera-neon
Strength: about 70 bits each

$ python passphrase_generator.py --words 5 --count 3 --separator space
oatmeal attic valley prism pumpkin
clarinet fog acorn knot tongue
lantern stream expert pumpkin pilot
Strength: about 50 bits each

$ python passphrase_generator.py --capitalize --number
Rose5-Coach-Uniform-Motor-Cherry-Cucumber-Hawk
Strength: about 76 bits each
```

Strength is shown in **bits**: each extra bit doubles the number of guesses an attacker needs. The strength line goes to standard error, so a pipe or file receives only the passphrases.

Capital letters add no strength, because every word gets one. `--capitalize` and `--number` are there for websites that ask for them. Adding a word is the better way to make a passphrase stronger.

## Limits

- The strength only holds if you use a passphrase as it was made. Changing words, or making many and keeping the one you like, makes it weaker.
- Passphrases are shown on the screen, so they stay in the terminal's history until you clear it. Anyone who can see your screen can read them.
- The tool does not save passphrases. Use a different one for each account and keep them in a password manager.
- Some websites limit the length of a password, and a passphrase may not fit. Use a random password there.
- A strong passphrase does not protect you from phishing.

## Run the tests

```
python -m unittest -v
```

The same tests run on GitHub Actions for Python 3.10 and 3.13.
