"""Regression tests for page-linked lexical search in marine papers."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_pdf import POPPLER_PRESENT, make_pdf

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/read-marine-papers/scripts"
sys.path.insert(0, str(SCRIPTS))
from passages import best_excerpt, compile_terms, normalize


class WindowTests(unittest.TestCase):
    def test_phrase_matches_across_whitespace_and_canonical_unicode(self):
        text = normalize("El oxi\u0301geno\n disuelto y la salinidad.")
        patterns = compile_terms(["Oxígeno disuelto", "oxígeno  disuelto"], 120)
        score, excerpt = best_excerpt(text, patterns, 120)
        self.assertEqual(score, (1, 1))
        self.assertEqual(excerpt["terms"], ["Oxígeno disuelto"])
        self.assertEqual(excerpt["text"], "El oxígeno disuelto y la salinidad.")

    def test_preserves_word_boundaries_at_window_end(self):
        patterns = compile_terms(["iron"], 120)
        text = ("x" * 115) + " ironstone and environment"
        self.assertEqual(best_excerpt(text, patterns, 120), ((0, 0), None))

    def test_phrase_across_window_edge_and_han_without_spaces(self):
        text = "x" * 115 + " surface current"
        self.assertEqual(best_excerpt(text, compile_terms(["surface current"], 120), 120)[0], (1, 1))
        self.assertEqual(best_excerpt("研究海洋温度变化", compile_terms(["海洋温度"], 120), 120)[0], (1, 1))


@unittest.skipUnless(POPPLER_PRESENT, "local Poppler executables required")
class PassageCLITests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.pdf = Path(temporary.name) / "océano.pdf"
        make_pdf(self.pdf)

    def command(self, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / "passages.py"), str(self.pdf), *args],
                              capture_output=True, text=True, timeout=20)

    def read(self, *args):
        result = self.command(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_no_match_with_blank_page(self):
        result = self.read("--term", "salinity")
        self.assertEqual(result["status"], "no_match")
        self.assertEqual(result["pages_without_text"], [2])
        self.assertEqual(result["passages"], [])
        self.assertEqual(result["pages_searched"], 3)

    def test_entire_selection_without_extractable_text(self):
        result = self.read("--term", "current", "--pages", "2")
        self.assertEqual(result["status"], "no_text")
        self.assertEqual(result["selected_ranges"], [[2, 2]])
        self.assertEqual(result["pages_without_text"], [2])

    def test_physical_page_tie_break_hash_and_return_limit(self):
        result = self.read("--term", "CURRENT", "--limit", "1")
        self.assertEqual(result["sha256"], hashlib.sha256(self.pdf.read_bytes()).hexdigest())
        self.assertEqual(result["matching_pages"], 2)
        self.assertEqual([p["pdf_page"] for p in result["passages"]], [1])
        self.assertEqual(result["passages"][0]["terms"], ["CURRENT"])
        reranked = self.read("--term", "CURRENT", "--term", "deep current", "--pages", "3,1")
        self.assertEqual([p["pdf_page"] for p in reranked["passages"]], [3, 1])

    def test_limits_do_not_silently_truncate_invalid_requests(self):
        for args in [("--limit", "11"), ("--chars", "119"), ("--pages", "4"),
                     ("--term", "x" * 81), ("--term", "x") * 8]:
            with self.subTest(args=args):
                result = self.command("--term", "current", *args)
                self.assertEqual(result.returncode, 2)
                self.assertTrue(result.stderr.strip())
                self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
