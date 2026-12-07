#!/usr/bin/env python3
"""Find bounded, page-linked passages in a local PDF without sending it to a model."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

from pdf import (MIB, PDFError, Poppler, bounded_int, content_identity, file_stat_signature,
                 page_ranges, pdf_info, read_pages)


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def compile_terms(values, chars):
    terms = {}
    if len(values) > 8:
        raise PDFError("use at most 8 search terms")
    for value in values:
        term = normalize(value)
        if not 1 <= len(term) <= min(80, chars // 2):
            raise PDFError("each term must contain 1–80 characters and fit half an excerpt")
        # Han text often has no word separators. Latin words need boundaries:
        # for example, "iron" must not match "environment".
        pattern = re.escape(term)
        if not any("CJK" in unicodedata.name(char, "") for char in term):
            if term[0].isalnum():
                pattern = r"(?<!\w)" + pattern
            if term[-1].isalnum():
                pattern += r"(?!\w)"
        terms.setdefault(term.casefold(), (term, re.compile(pattern, re.IGNORECASE)))
    return list(terms.values())


def best_excerpt(text, patterns, chars):
    """Choose the best half-overlapping window; keep the earliest on a tie."""
    best_score = (0, 0)
    result = None
    for start in range(0, len(text), chars // 2):
        end = min(start + chars, len(text))
        matched = []
        occurrences = 0
        for term, pattern in patterns:
            # The extra character gives the right-hand word boundary valid context.
            hits = sum(m.end() <= end for m in pattern.finditer(text, start, end + 1))
            if hits:
                matched.append(term)
                occurrences += min(hits, 3)
        score = (len(matched), occurrences)
        if score > best_score:
            result = {"terms": matched, "text": text[start:end].strip()}
            best_score = score
        if end == len(text):
            break
    return best_score, result


def search(path, terms, limit, chars, selection):
    patterns = compile_terms(terms, chars)
    signature = file_stat_signature(path.stat())
    identity = content_identity(path, 512 * MIB)
    if identity["status"] != "ok":
        raise PDFError(f"cannot establish PDF identity: {identity['status']}")
    poppler = Poppler(45)
    info = pdf_info(poppler, path)
    count = info["page_count"]
    if selection:
        ranges = page_ranges(selection, count)
    elif count <= 200:
        ranges = [(start, min(count, start + 19)) for start in range(1, count + 1, 20)]
    else:
        raise PDFError("more than 200 pages; supply --pages for focused searches")
    ranked = []
    blank = []
    diagnostics = list(info.get("diagnostics", []))
    for page, raw in read_pages(poppler, path, ranges, diagnostics, layout=False):
        text = normalize(raw)
        if not text:
            blank.append(page)
            continue
        score, excerpt = best_excerpt(text, patterns, chars)
        if excerpt:
            ranked.append((score, page, excerpt))
    if signature != file_stat_signature(path.stat()):
        raise PDFError("PDF changed during search; repeat with a stable copy")
    ranked.sort(key=lambda row: (-row[0][0], -row[0][1], row[1]))
    total = sum(last - first + 1 for first, last in ranges)
    result = {
        "status": "matches" if ranked else ("no_text" if len(blank) == total else "no_match"),
        "file": path.name, "sha256": identity["sha256"], "page_count": count,
        "pages_searched": total, "matching_pages": len(ranked), "pages_without_text": blank,
        "passages": [{"pdf_page": p, **excerpt} for _, p, excerpt in ranked[:limit]],
    }
    if selection:
        result["selected_ranges"] = ranges
    if diagnostics:
        result["warning_count"] = len(diagnostics)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--term", action="append", required=True)
    parser.add_argument("--limit", type=bounded_int(1, 10), default=3)
    parser.add_argument("--chars", type=bounded_int(120, 1200), default=480)
    parser.add_argument("--pages", help="physical pages, e.g. 2,4-6 (at most 20)")
    args = parser.parse_args()
    try:
        path = args.pdf.resolve(strict=True)
        if not path.is_file():
            raise PDFError("expected a local PDF file")
        result = search(path, args.term, args.limit, args.chars, args.pages)
        payload = json.dumps(result, separators=(",", ":"), ensure_ascii=False)
        sys.stdout.buffer.write((payload + "\n").encode("utf-8", "backslashreplace"))
    except (PDFError, OSError, RuntimeError) as error:
        parser.exit(2, f"passages.py: {error}\n")


if __name__ == "__main__":
    main()
