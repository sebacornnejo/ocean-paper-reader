import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/read-marine-papers/scripts/cards.py"


class CardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.src, self.out = self.root / "input", self.root / "output"
        self.src.mkdir()

    def command(self, *options):
        return subprocess.run([sys.executable, str(SCRIPT), str(self.src), "--out", str(self.out), *options],
                              capture_output=True, text=True, check=False)

    def run_cards(self, *options):
        result = self.command(*options)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_versioned_resume_with_annotated_file_and_duplicate(self):
        first = self.src / "a.pdf"
        first.write_bytes(b"version one")
        (self.src / "b.pdf").write_bytes(first.read_bytes())
        info = self.run_cards()
        self.assertEqual((info["sources"], info["duplicates"], info["new_cards"]), (2, 1, 2))
        card = next(self.out.glob("a-*.md"))
        card.write_text("Mi anotación", encoding="utf-8")
        repeated = self.run_cards()
        self.assertEqual(info["index"], repeated["index"])
        self.assertEqual(repeated["existing_cards"], 2)
        first.write_bytes(b"version two")
        changed = self.run_cards()
        self.assertNotEqual(info["index"], changed["index"])
        self.assertEqual((changed["duplicates"], changed["new_cards"]), (0, 1))
        self.assertNotIn(card.name, Path(changed["index"]).read_text())
        self.assertEqual(card.read_text(), "Mi anotación")

    def test_two_languages_can_share_an_output_directory(self):
        (self.src / "a.pdf").touch()
        spanish = self.run_cards()
        original = next(self.out.glob("a-*.md"))
        original.write_text("Mi anotación", encoding="utf-8")
        english = self.run_cards("--language", "en")
        index = Path(english["index"]).read_text(encoding="utf-8")
        card = next(self.out.glob("a-*.en.md"))
        self.assertIn("Reading status: pending", card.read_text(encoding="utf-8"))
        self.assertIn(f"[Card]({card.name})", index)
        self.assertIn("Source index", index)
        self.assertNotEqual(english["index"], spanish["index"])
        self.assertEqual(original.read_text(encoding="utf-8"), "Mi anotación")
        self.assertEqual(self.run_cards("--language", "es")["index"], spanish["index"])
        self.assertEqual(self.run_cards("--language", "en")["new_cards"], 0)

    def test_source_names_cannot_inject_markdown(self):
        (self.src / "a[click](url)#.pdf").touch()
        index = Path(self.run_cards()["index"]).read_text()
        self.assertNotIn("[click](url)", index)
        self.assertIn("a%5Bclick%5D%28url%29%23.pdf", index)

    def test_output_inside_input_rejected(self):
        self.out = self.src / "out"
        self.assertNotEqual(self.command().returncode, 0)
        self.assertFalse(self.out.exists())

    def test_card_symlink_rejected(self):
        (self.src / "a.pdf").touch()
        self.run_cards()
        card = next(self.out.glob("a-*.md"))
        card.unlink()
        destination = self.root / "outside"
        destination.write_text("private")
        try:
            card.symlink_to(destination)
        except OSError:
            self.skipTest("symbolic links unavailable")
        self.assertNotEqual(self.command().returncode, 0)
        self.assertEqual(destination.read_text(), "private")
