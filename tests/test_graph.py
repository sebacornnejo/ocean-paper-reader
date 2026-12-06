import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/read-marine-papers/scripts/graph.py"
REFERENCE = ROOT / "skills/read-marine-papers/references/graphs.md"


class GraphTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.input = Path(work.name) / "input.json"
        contents = REFERENCE.read_text(encoding="utf-8")
        self.internal, self.literature = [
            json.loads(block) for block in re.findall(r"```json\n(.*?)\n```", contents, re.S)
        ]

    def run_graph(self, data, *arguments):
        self.input.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return self.run_cli(*arguments)

    def run_cli(self, *arguments):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPT), str(self.input), *arguments],
            capture_output=True, encoding="utf-8", check=False,
        )

    def test_documented_examples_and_deterministic_order(self):
        for example in (self.internal, self.literature):
            first = self.run_graph(example, "--format", "json")
            self.assertEqual(first.returncode, 0, first.stderr)
            example["nodes"].reverse()
            example["edges"].reverse()
            for edge in example["edges"]:
                edge["anchors"].reverse()
            second = self.run_graph(example, "--format", "json")
            self.assertEqual(first.stdout, second.stdout)
            self.assertEqual(len(json.loads(second.stdout)["edges"]), len(example["edges"]))

    def test_comparison_requires_both_primary_papers(self):
        comparison = self.literature["edges"][1]
        comparison["status"] = "verified"
        failure = self.run_graph(self.literature, "--check")
        self.assertEqual(failure.returncode, 2)
        self.assertIn("needs full_text or visual from frente-b", failure.stderr)

        comparison["anchors"][1]["basis"] = "full_text"
        valid = self.run_graph(self.literature, "--check")
        self.assertEqual(valid.returncode, 0, valid.stderr)
        self.assertEqual(valid.stdout, "")

    def test_reference_at_target_cannot_prove_outgoing_citation(self):
        edge = self.literature["edges"][0]
        edge["anchors"][0]["paper"] = edge["target"]
        result = self.run_graph(self.literature)
        self.assertEqual(result.returncode, 2)
        self.assertIn("verified cites needs full_text", result.stderr)

    def test_every_edge_needs_an_anchor_even_if_unverified(self):
        edge = self.internal["edges"][0]
        edge.update(status="unverified", anchors=[])
        result = self.run_graph(self.internal)
        self.assertEqual(result.returncode, 2)
        self.assertIn("at least one source anchor", result.stderr)

    def test_unsafe_label_cannot_add_mermaid_syntax(self):
        label = '" ``` %%{init}%% <img src=x> #34; 绘图'
        self.internal["nodes"][0]["label"] = label
        result = self.run_graph(self.internal)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("<img", result.stdout)
        self.assertNotIn("#34;", result.stdout)
        self.assertNotIn("```", result.stdout)
        self.assertNotIn("%%{", result.stdout)
        self.assertIn("绘图", result.stdout)
        self.assertIn('-->|"addresses (verified)"|', result.stdout)
        literature = self.run_graph(self.literature)
        self.assertIn('-.->|"extends (provisional)"|', literature.stdout)
        original_id = self.internal["nodes"][0]["id"]
        canonical = json.loads(self.run_graph(self.internal, "--format", "json").stdout)
        original = next(node for node in canonical["nodes"] if node["id"] == original_id)
        self.assertEqual(original["label"], label)

    @unittest.skipUnless(shutil.which("dot"), "Graphviz is optional")
    def test_dot_accepts_quotes_brackets_and_backslashes_in_labels(self):
        self.internal["nodes"][0]["label"] = 'Clorofila "a" \\N ] <tag>'
        result = self.run_graph(self.internal, "--format", "dot")
        svg = subprocess.run(
            ["dot", "-Tsvg"], input=result.stdout, capture_output=True,
            encoding="utf-8", check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(svg.returncode, 0, svg.stderr)
        self.assertIn("Clorofila", svg.stdout)
        self.assertIn("Fig. 2b", svg.stdout)

    def test_rejects_duplicates_and_unknown_endpoints(self):
        self.input.write_text('{"kind":"paper","kind":"literature"}', encoding="utf-8")
        result = self.run_cli("--check")
        self.assertEqual(result.returncode, 2)
        self.assertIn("duplicate JSON key", result.stderr)
        self.internal["edges"][0]["source"] = "no-existe"
        result = self.run_graph(self.internal)
        self.assertEqual(result.returncode, 2)
        self.assertIn("edges[0].source", result.stderr)

    def test_stdout_is_utf8_even_under_ascii_stdio(self):
        self.input.write_text(json.dumps(self.internal), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.input)],
            env={**os.environ, "PYTHONIOENCODING": "ascii"},
            capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("¿Cambia", result.stdout.decode("utf-8"))

    def test_named_output_is_utf8_and_does_not_overwrite(self):
        dest = self.input.with_name("lectura.mmd")
        result = self.run_graph(self.internal, "--output", str(dest))
        self.assertEqual(result.returncode, 0, result.stderr)
        original = dest.read_bytes()
        self.assertIn("¿Cambia".encode("utf-8"), original)
        replacement = self.run_graph(self.literature, "--output", str(dest))
        self.assertEqual(replacement.returncode, 2)
        self.assertEqual(dest.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
