"""Local integration tests for the PDF helper (no external PDF fixtures)."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "read-marine-papers" / "scripts" / "pdf.py"
POPPLER_PRESENT = all(shutil.which(tool) for tool in ("pdfinfo", "pdftotext", "pdftoppm"))


def make_pdf(path):
    """Write three pages with a vector-only page between two text pages."""
    page_streams = (
        b"BT /F1 10 Tf 12 180 Td (SURFACE CURRENT) Tj ET "
        b"BT /F1 10 Tf 12 150 Td (Fig. 1. Currents.) Tj ET",
        b"0 0 1 RG 15 15 m 75 120 l S",
        b"BT /F1 10 Tf 12 180 Td (DEEP CURRENT) Tj ET",
    )
    page_numbers = [4, 6, 8]
    children = " ".join(f"{number} 0 R" for number in page_numbers)
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{children}] /Count {len(page_numbers)} >>".encode(),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    for number, content in zip(page_numbers, page_streams):
        objects.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 120 200] "
                f"/Resources << /Font << /F1 3 0 R >> >> /Contents {number + 1} 0 R >>"
            ).encode()
        )
        objects.append(f"<< /Length {len(content)} >>\nstream\n".encode() + content + b"\nendstream")
    result = bytearray(b"%PDF-1.4\n")
    offsets = []
    for index, obj in enumerate(objects, 1):
        offsets.append(len(result))
        result.extend(f"{index} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref = len(result)
    result.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for offset in offsets:
        result.extend(f"{offset:010} 00000 n \n".encode())
    result.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    path.write_bytes(result)


class PDFTestCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def command(self, *arguments, env=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, arguments)],
            capture_output=True,
            text=True,
            check=False,
            timeout=20,
            env=env,
        )

    def read_json(self, *arguments, env=None):
        result = self.command(*arguments, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def assert_cli_error(self, message, *arguments, env=None):
        result = self.command(*arguments, env=env)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(message, result.stderr)
        self.assertEqual(result.stdout, "")


class InventoryTest(PDFTestCase):
    def test_nested_case_and_unicode_collisions_duplicate_content_and_source_edit(self):
        (self.root / "charlas").mkdir()
        first = self.root / "Cúmulo.PDF"
        first.write_bytes(b"first")
        duplicate = self.root / "charlas" / "Cumulo.pdf"
        duplicate.write_bytes(b"first")
        other = self.root / "charlas" / "cumuló.pdf"
        other.write_bytes(b"another")
        (self.root / "ignore.txt").touch()

        records = self.read_json("inventory", self.root)["papers"]
        self.assertEqual([item["path"] for item in records], ["Cúmulo.PDF", "charlas/Cumulo.pdf", "charlas/cumuló.pdf"])
        self.assertEqual(len({item["note_id"].casefold() for item in records}), 3)
        self.assertEqual(records[1]["duplicate_of"], "Cúmulo.PDF")
        self.assertEqual(records[0]["sha256"], hashlib.sha256(b"first").hexdigest())
        self.assertNotIn("duplicate_of", records[2])

        first.write_bytes(b"new first")
        updated = self.read_json("inventory", self.root)["papers"]
        self.assertEqual(updated[0]["note_id"], records[0]["note_id"])
        self.assertNotEqual(updated[0]["sha256"], records[0]["sha256"])
        self.assertNotIn("duplicate_of", updated[1])
        self.assert_cli_error("more than 1 PDFs", "inventory", self.root, "--max-files", "1")

    def test_large_files_have_a_record_without_an_unverified_fingerprint(self):
        (self.root / "large.pdf").write_bytes(b"x" * (1024 * 1024 + 1))
        records = self.read_json("inventory", self.root, "--max-file-mib", 1)["papers"]
        self.assertEqual(records[0]["status"], "too_large")
        self.assertNotIn("sha256", records[0])

    def test_symlink_is_not_followed(self):
        actual = self.root / "real.pdf"
        actual.touch()
        try:
            (self.root / "link.pdf").symlink_to(actual)
            (self.root / "loop").symlink_to(self.root, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        self.assertEqual([item["path"] for item in self.read_json("inventory", self.root)["papers"]], ["real.pdf"])

    def test_missing_poppler_has_actionable_error(self):
        pdf = self.root / "empty.pdf"
        pdf.touch()
        env = {**os.environ, "PATH": str(self.root)}
        self.assert_cli_error("pdfinfo is unavailable", "info", pdf, env=env)


@unittest.skipUnless(POPPLER_PRESENT, "requires pdfinfo, pdftotext and pdftoppm")
class PopplerTest(PDFTestCase):
    def setUp(self):
        super().setUp()
        self.pdf = self.root / "-Corrientes en español.pdf"
        make_pdf(self.pdf)

    def test_metadata_text_boundaries_noncontiguous_pages_and_no_text(self):
        self.assertEqual(self.read_json("info", self.pdf)["page_count"], 3)
        result = self.read_json("text", self.pdf, "--pages", "3,1,1")
        self.assertEqual([page["locator"] for page in result["pages"]], ["PDF p. 1", "PDF p. 3"])
        self.assertEqual(
            [page["text"].splitlines()[0] for page in result["pages"]],
            ["SURFACE CURRENT", "DEEP CURRENT"],
        )
        clipped = self.read_json("text", self.pdf, "--pages", "1-2", "--offset", 2, "--max-chars", 4)["pages"]
        self.assertEqual(clipped[0]["text"], "RFAC")
        self.assertTrue(clipped[0]["has_more"])
        self.assertEqual(clipped[1]["status"], "no_extractable_text")
        self.assertEqual(clipped[1]["text"], "")
        self.assert_cli_error("outside 1-3", "text", self.pdf, "--pages", "4")
        self.assert_cli_error("invalid --pages", "text", self.pdf, "--pages", "1,")

    def test_caption_cue_is_a_text_locator_and_reports_vector_only_page(self):
        result = self.read_json("candidates", self.pdf, "--pages", "1-3")
        self.assertEqual(result["status"], "text_candidates_only")
        self.assertEqual(result["no_extractable_text"], [2])
        self.assertEqual(
            result["candidates"],
            [{"pdf_page": 1, "locator": "PDF p. 1", "cue": "Fig. 1. Currents."}],
        )

    def test_render_preview_crop_bounds_and_no_overwrite(self):
        original = self.pdf.read_bytes()
        preview = self.root / "preview.png"
        result = self.read_json("render", self.pdf, "--page", 2, "--size", 300, "--out", preview)
        self.assertEqual((result["width_px"], result["height_px"]), (180, 300))
        self.assertTrue(preview.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        cropped = self.root / "cropped.png"
        crop = self.read_json(
            "render", self.pdf, "--page", 2, "--size", 300, "--crop", 10, 20, 50, 80, "--out", cropped,
        )
        self.assertEqual((crop["width_px"], crop["height_px"]), (50, 80))
        self.assert_cli_error("output already exists", "render", self.pdf, "--page", 2, "--out", cropped)
        outside = self.root / "outside.png"
        self.assert_cli_error(
            "crop exceeded the visible page",
            "render", self.pdf, "--page", 2, "--size", 300, "--crop", 170, 10, 20, 30, "--out", outside,
        )
        self.assertFalse(outside.exists())
        self.assertEqual(self.pdf.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
