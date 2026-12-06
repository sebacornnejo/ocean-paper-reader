#!/usr/bin/env python3
"""Estimate the source language locally from up to two PDF pages."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from pdf import PDFError, Poppler, pdf_info, read_pages

SAMPLE_CHARS = 1800
MARKERS = {
    "en": "the and of with from between this are these which their was were have has into using",
    "es": "los las del una para que este esta entre mediante datos cuales según como fueron sus",
    "fr": "les des une dans pour avec cette entre sont été ainsi dont aux sur leurs est",
    "pt": "dos das uma para que pelo pela foram entre também são não seus suas essa dados",
    "vi": "của và trong cho được các những này với từ khi theo giữa trên chúng một",
    "ru": "это для как или при что между также данные были который можно после через",
    "hi": "के की का में से और है हैं यह लिए पर तथा एक को भी",
}
WORDS = re.compile(r"[^\W\d_]+")
ABSTRACT = re.compile(r"(?im)^\s*(abstract|resumen|résumé|resumo|tóm tắt|摘要|аннотация|सारांश)(?=[\s.:：]|$)")
MARKER_SETS = {code: set(words.split()) for code, words in MARKERS.items()}
# Python's standard word classes omit combining marks, including Hindi vowel signs.
HINDI_WORD = re.compile(r"[\u0900-\u0963]+")


def classify(sample):
    han = sum("\u4e00" <= char <= "\u9fff" for char in sample)
    kana = sum("\u3040" <= char <= "\u30ff" for char in sample)
    letters = sum(char.isalpha() for char in sample)
    if han >= 24 and han * 2 >= letters and not kana:
        return "zh"
    words = set(WORDS.findall(sample.casefold())) | set(HINDI_WORD.findall(sample))
    scores = sorted(
        ((len(words & markers), code) for code, markers in MARKER_SETS.items()),
        reverse=True,
    )
    best, code = scores[0]
    if best < 4 or best - scores[1][0] < 2:
        return None
    return code


def detect(poppler, source):
    count = min(pdf_info(poppler, source)["page_count"], 2)
    sample_sizes = {}
    votes = Counter()
    for number, page in read_pages(poppler, source, [(1, count)], []):
        heading = ABSTRACT.search(page) if number == 1 else None
        body = page[heading.end():] if heading else page
        sample = body[:SAMPLE_CHARS]
        sample_sizes[str(number)] = len(sample)
        code = classify(sample)
        if code:
            votes[code] += 1
    if len(votes) == 1:
        status, language = "estimated", next(iter(votes))
    elif votes:
        status, language = "mixed_sample", None
    else:
        status, language = "undetermined", None
    return {
        "language": language,
        "status": status,
        "sampled_characters_by_pdf_page": sample_sizes,
        "candidates": sorted(votes),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    try:
        source = args.pdf.resolve(strict=True)
        if not source.is_file():
            raise PDFError("expected a local PDF file")
        print(json.dumps(detect(Poppler(15), source)))
    except (OSError, PDFError, RuntimeError) as error:
        parser.exit(2, f"language.py: {error}\n")


if __name__ == "__main__":
    main()
