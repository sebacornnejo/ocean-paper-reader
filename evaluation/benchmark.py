#!/usr/bin/env python3
"""Measure local text payloads and physical-page retrieval on two published PDFs."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

PASSAGES = Path(__file__).resolve().parents[1] / "skills/read-marine-papers/scripts/passages.py"
CASES = {
    "forecast": (
        "108d61b65e511ab3229089aca0a3223cfc0ec979edbf191b003a9bb97047645c",
        ["double-penalty", "mean absolute error"],
        [25],
    ),
    "iron": (
        "8e26ad852c2ea922f9bd0f836174f1d4a44cb1658afd139e8c23d5c3e86a7b4c",
        ["Chl a", "Fe addition", "Weddell Sea"],
        [10, 11, 14],
    ),
}


def page_text(pdf, page=None):
    span = [] if page is None else ["-f", str(page), "-l", str(page)]
    return subprocess.check_output(
        ["pdftotext", *span, "-enc", "UTF-8", "-eol", "unix", str(pdf), "-"],
        timeout=60,
    )


def payload_size(data, encoding):
    result = {"utf8_bytes": len(data)}
    if encoding is not None:
        result["tokens"] = len(encoding.encode_ordinary(data.decode("utf-8")))
    return result


def measure(name, pdf, encoding):
    digest, terms, expected = CASES[name]
    pdf = pdf.resolve(strict=True)
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{name}: unexpected PDF edition (SHA-256 mismatch)")
    cmd = [sys.executable, str(PASSAGES), str(pdf), "--limit", "3", "--chars", "480"]
    for term in terms:
        cmd.extend(["--term", term])
    payload = subprocess.check_output(cmd, timeout=60)
    search = json.loads(payload)
    returned = [passage["pdf_page"] for passage in search["passages"]]
    missing = sorted(set(expected) - set(returned))
    relevant_pages = b"".join(page_text(pdf, page) for page in expected)
    return {
        "case": name, "file": pdf.name, "sha256": digest, "terms": terms,
        "reference_pages": expected, "returned_pages": returned,
        "missed_reference_pages": missing,
        "full_pdf_text": payload_size(page_text(pdf), encoding),
        "reference_pages_text": payload_size(relevant_pages, encoding),
        "retrieval_stdout": payload_size(payload, encoding),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forecast", required=True, type=Path)
    parser.add_argument("--iron", required=True, type=Path)
    parser.add_argument("--tokens", action="store_true", help="also count o200k_base tokens with tiktoken")
    args = parser.parse_args()
    encoding = None
    tokenizer = None
    if args.tokens:
        try:
            import tiktoken
        except ImportError:
            parser.error("--tokens requires tiktoken; install the optional benchmark dependency")
        encoding = tiktoken.get_encoding("o200k_base")
        tokenizer = f"tiktoken {tiktoken.__version__} / {encoding.name}"
    try:
        version = subprocess.run(["pdftotext", "-v"], capture_output=True, check=True)
        results = [measure(name, getattr(args, name), encoding) for name in CASES]
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(2, f"benchmark: {error}\n")
    print(json.dumps({
        "pdftotext": version.stderr.decode().splitlines()[0],
        "tokenizer": tokenizer, "results": results,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
