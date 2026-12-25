import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import passphrase_generator as pg


def run(*args):
    """Run the tool and return (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = pg.main(list(args))
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


def fake_words(count):
    """Return different made-up words: aaa, aab, aac and so on."""
    letters = "abcdefghijklmnopqrstuvwxyz"
    return [a + b + c for a in letters for b in letters for c in letters][:count]


class WordListTests(unittest.TestCase):
    def load(self, words):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "words.txt"
            path.write_text("\n".join(words), encoding="utf-8")
            return pg.load_words(path)

    def test_supplied_list(self):
        words = pg.load_words()
        self.assertEqual(len(words), 1024)
        self.assertTrue(all(3 <= len(word) <= 8 for word in words))

    def test_good_list_is_accepted(self):
        self.assertEqual(self.load(fake_words(1000)), fake_words(1000))

    def test_weak_or_odd_lists_are_refused(self):
        good = fake_words(1000)
        for name, words in {
            "empty": [],
            "short": good[:-1],
            "repeated": good + ["aaa"],
            "capital": good + ["Word"],
            "digit": good + ["word1"],
            "escape code": good + ["\x1b[31mred"],
            "accent": good + ["caf\u00e9"],
        }.items():
            with self.subTest(name), self.assertRaises(ValueError):
                self.load(words)


class GenerateTests(unittest.TestCase):
    def setUp(self):
        self.words = pg.load_words()

    def test_words_come_from_the_list(self):
        for length in (1, 5, 20):
            parts = pg.generate(self.words, length).split("-")
            self.assertEqual(len(parts), length)
            self.assertLessEqual(set(parts), set(self.words))

    def test_uses_the_secrets_module(self):
        with mock.patch.object(pg.secrets, "choice", side_effect=["red", "fox", "red"]):
            self.assertEqual(pg.generate(["red", "fox"], 3, "."), "red.fox.red")

    def test_capitalize_and_number(self):
        with mock.patch.object(pg.secrets, "choice", side_effect=["red", "fox"]), \
                mock.patch.object(pg.secrets, "randbelow", side_effect=[1, 7]):
            self.assertEqual(pg.generate(["red", "fox"], 2, " ", True, True), "Red Fox7")

    def test_number_adds_exactly_one_digit(self):
        for _ in range(200):
            text = pg.generate(self.words, 5, number=True)
            self.assertEqual(sum(c.isdigit() for c in text), 1)

    def test_passphrases_differ(self):
        self.assertEqual(len({pg.generate(self.words, 7) for _ in range(500)}), 500)

    def test_no_words_is_refused(self):
        with self.assertRaises(ValueError):
            pg.generate(self.words, 0)


class StrengthTests(unittest.TestCase):
    def test_known_values(self):
        self.assertAlmostEqual(pg.strength_bits(1024, 7), 70)
        # Two words from a list of 4, times 10 digits in 2 places: 16 * 20 = 320.
        self.assertAlmostEqual(2 ** pg.strength_bits(4, 2, number=True), 320)


class CommandLineTests(unittest.TestCase):
    def test_default(self):
        code, out, err = run()
        self.assertEqual(code, 0)
        self.assertEqual(len(out.splitlines()), 1)
        self.assertEqual(len(out.strip().split("-")), 7)
        self.assertIn("70 bits", err)

    def test_options(self):
        code, out, _ = run("-w", "5", "-c", "3", "-s", "space", "--capitalize", "--number")
        lines = out.splitlines()
        self.assertEqual(code, 0)
        self.assertEqual([len(line.split(" ")) for line in lines], [5, 5, 5])
        self.assertTrue(all(word[0].isupper() for line in lines for word in line.split(" ")))

    def test_bad_values_are_refused(self):
        for args in (["-w", "4"], ["-w", "21"], ["-w", "x"], ["-c", "0"], ["-c", "101"], ["-s", "comma"]):
            with self.subTest(args=args):
                code, out, _ = run(*args)
                self.assertEqual(code, 2)
                self.assertEqual(out, "")

    def test_missing_word_list(self):
        with mock.patch.object(pg, "load_words", side_effect=FileNotFoundError("words.txt")):
            code, out, err = run()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("word list", err)


if __name__ == "__main__":
    unittest.main()
