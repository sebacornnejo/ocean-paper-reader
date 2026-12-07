#!/usr/bin/env python3
"""Inventory local PDFs and retrieve bounded text or image evidence with Poppler."""

import argparse
import hashlib
import json
import os
import re
import stat
import struct
import subprocess
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

MIB = 1024 * 1024
MAX_TEXT_BYTES = 8 * MIB
MAX_SELECTED_PAGES = 20
CAPTION_CUE = re.compile(
    r"^\s*(?:fig(?:ure|ura)?|tab(?:le|la|leau)?|cuadro|рисунок|рис|таблица|图|圖|表|hình|bảng|चित्र|तालिका)"
    r"\.?\s*(?P<number>S?[0-9]{1,4}[a-z]?)(?=[\s.:,–—-]|$)",
    re.IGNORECASE,
)


class PDFError(Exception):
    """An actionable error without a Python traceback."""


def bounded_int(low, high):
    def parse(value):
        number = int(value)
        if not low <= number <= high:
            raise argparse.ArgumentTypeError(f"expected an integer from {low} to {high}")
        return number

    return parse


def note_id(relative_path):
    stem = Path(relative_path).stem.casefold()
    ascii_stem = unicodedata.normalize("NFKD", stem).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_stem).strip("-")[:40] or "paper"
    # Path and content identities are independent, so an edited source keeps its note path.
    suffix = hashlib.sha256(relative_path.encode("utf-8", "surrogateescape")).hexdigest()[:16]
    return f"{slug}-{suffix}"


def file_stat_signature(file_stat):
    return (
        file_stat.st_dev,
        file_stat.st_ino,
        file_stat.st_size,
        file_stat.st_mtime_ns,
    )


def content_identity(path, max_bytes):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        before = os.fstat(source.fileno())
        if before.st_size > max_bytes:
            return {"status": "too_large", "size_bytes": before.st_size}
        total = 0
        for block in iter(lambda: source.read(MIB), b""):
            total += len(block)
            if total > max_bytes:
                return {"status": "too_large", "size_bytes": total}
            digest.update(block)
        after = os.fstat(source.fileno())
    try:
        current = path.lstat()
    except FileNotFoundError:
        return {"status": "changed_during_read"}
    if not (
        file_stat_signature(before) == file_stat_signature(after) == file_stat_signature(current)
        and total == after.st_size
    ):
        return {"status": "changed_during_read"}
    return {"status": "ok", "size_bytes": total, "sha256": digest.hexdigest()}


def inventory(root, max_files, max_bytes):
    if not root.is_dir():
        raise PDFError(f"not a directory: {root}")

    paths = []
    skipped = []

    def on_error(error):
        # Preserve partial inventories and report inaccessible directories.
        location = Path(error.filename).relative_to(root).as_posix()
        skipped.append({"path": location, "reason": "unreadable_directory"})

    for directory, dirs, names in os.walk(root, onerror=on_error, followlinks=False):
        parent = Path(directory)
        dirs[:] = sorted(name for name in dirs if not (parent / name).is_symlink())
        for name in names:
            path = parent / name
            if path.suffix.lower() != ".pdf" or path.is_symlink():
                continue
            try:
                is_regular = stat.S_ISREG(path.stat().st_mode)
            except OSError:
                skipped.append({"path": path.relative_to(root).as_posix(), "reason": "unreadable"})
                continue
            if is_regular:
                paths.append(path)
                if len(paths) > max_files:
                    raise PDFError(f"more than {max_files} PDFs; narrow the folder or raise --max-files")

    records = []
    seen_digests = {}
    seen_note_ids = set()
    for path in sorted(paths, key=lambda item: item.relative_to(root).as_posix()):
        relative = path.relative_to(root).as_posix()
        identifier = note_id(relative)
        if identifier in seen_note_ids:
            raise PDFError(f"note identifier collision for {relative}")
        seen_note_ids.add(identifier)
        record = {"path": relative, "note_id": identifier}
        try:
            record.update(content_identity(path, max_bytes))
        except OSError:
            record["status"] = "unreadable"
        if record["status"] == "ok":
            canonical = seen_digests.setdefault(record["sha256"], relative)
            if canonical != relative:
                record["duplicate_of"] = canonical
        records.append(record)
    return {"root": str(root), "papers": records, "skipped": sorted(skipped, key=lambda item: item["path"])}


class Poppler:
    def __init__(self, timeout):
        self.deadline = time.monotonic() + timeout

    def run(self, tool, arguments, output_limit=MAX_TEXT_BYTES):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise PDFError("PDF operation exceeded its time limit; select fewer pages or raise --timeout")
        environment = {**os.environ, "LC_ALL": "C"}
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            try:
                result = subprocess.run(
                    [tool, *map(str, arguments)],
                    stdin=subprocess.DEVNULL,
                    stdout=stdout,
                    stderr=stderr,
                    env=environment,
                    timeout=remaining,
                    check=False,
                )
            except FileNotFoundError as error:
                raise PDFError(f"{tool} is unavailable; use a PDF reader or provide the relevant pages") from error
            except subprocess.TimeoutExpired as error:
                raise PDFError(f"{tool} timed out; select fewer pages or raise --timeout") from error
            stderr.seek(0)
            diagnostic = stderr.read(800).decode("utf-8", "replace").strip()
            if result.returncode != 0:
                raise PDFError(f"{tool} exited with code {result.returncode}: {diagnostic or 'no diagnostic'}")
            if stdout.tell() > output_limit:
                raise PDFError("extracted data exceeded the byte limit; select fewer pages or use a PDF viewer")
            stdout.seek(0)
            return stdout.read(output_limit + 1), diagnostic


def pdf_info(poppler, path):
    raw, diagnostic = poppler.run("pdfinfo", [path], output_limit=MIB)
    fields = dict(
        line.split(":", 1)
        for line in raw.decode("utf-8", "replace").splitlines()
        if ":" in line and line.split(":", 1)[0] in {"Pages", "Encrypted", "PDF version"}
    )
    pages = fields.get("Pages", "").strip()
    if not pages.isascii() or not pages.isdigit() or int(pages) < 1:
        raise PDFError("pdfinfo returned no valid page count")
    info = {"file": str(path), "page_count": int(pages)}
    if "Encrypted" in fields:
        info["encrypted"] = fields["Encrypted"].strip().split(" ", 1)[0] == "yes"
    if "PDF version" in fields:
        info["pdf_version"] = fields["PDF version"].strip()
    if diagnostic:
        info["diagnostics"] = [diagnostic]
    return info


def page_ranges(selection, page_count):
    pages = set()
    for element in selection.split(","):
        match = re.fullmatch(r"([1-9][0-9]{0,8})(?:\s*-\s*([1-9][0-9]{0,8}))?", element.strip())
        if not match:
            raise PDFError("invalid --pages; use 1,3-5 with physical page numbers")
        first = int(match[1])
        last = int(match[2] or match[1])
        if not first <= last <= page_count:
            raise PDFError(f"page selection outside 1-{page_count} or reversed: {element}")
        if last - first + 1 > MAX_SELECTED_PAGES:
            raise PDFError(f"select no more than {MAX_SELECTED_PAGES} pages per extraction")
        pages.update(range(first, last + 1))
        if len(pages) > MAX_SELECTED_PAGES:
            raise PDFError(f"select no more than {MAX_SELECTED_PAGES} pages per extraction")

    ranges = []
    for page in sorted(pages):
        if ranges and page == ranges[-1][1] + 1:
            ranges[-1] = ranges[-1][0], page
        else:
            ranges.append((page, page))
    return ranges


def read_pages(poppler, path, ranges, diagnostics, *, layout=True):
    for first, last in ranges:
        raw, diagnostic = poppler.run(
            "pdftotext",
            ["-f", first, "-l", last, *(["-layout"] if layout else []),
             "-enc", "UTF-8", "-eol", "unix", path, "-"],
        )
        if diagnostic and diagnostic not in diagnostics:
            diagnostics.append(diagnostic)
        pages = raw.decode("utf-8", "replace").split("\f")
        if len(pages) != last - first + 2 or pages[-1].strip():
            raise PDFError(f"unexpected page breaks for PDF pp. {first}-{last}; use a PDF viewer to locate text")
        for number, page in enumerate(pages[:-1], first):
            yield number, page.strip()


def extract(poppler, path, info, selection, max_chars, offset):
    diagnostics = list(info.get("diagnostics", []))
    ranges = page_ranges(selection, info["page_count"])
    records = [
        {
            "pdf_page": number,
            "locator": f"PDF p. {number}",
            "status": "text_layer" if page else "no_extractable_text",
            "offset": offset,
            "total_chars": len(page),
            "has_more": len(page) > offset + max_chars,
            "text": page[offset : offset + max_chars],
        }
        for number, page in read_pages(poppler, path, ranges, diagnostics)
    ]
    result = {**info, "pages": records}
    if diagnostics:
        result["diagnostics"] = diagnostics
    return result


def candidates(poppler, path, info, selection):
    diagnostics = list(info.get("diagnostics", []))
    ranges = page_ranges(selection, info["page_count"])
    records = []
    no_extractable_text = []
    omitted = 0
    for number, page in read_pages(poppler, path, ranges, diagnostics):
        if not page:
            no_extractable_text.append(number)
        for line in page.splitlines():
            if CAPTION_CUE.match(line):
                if len(records) == 80:
                    omitted += 1
                    continue
                records.append({"pdf_page": number, "locator": f"PDF p. {number}", "cue": line.strip()[:180]})
    result = {
        **info,
        "status": "text_candidates_only",
        "candidates": records,
        "no_extractable_text": no_extractable_text,
        "omitted_candidates": omitted,
    }
    if diagnostics:
        result["diagnostics"] = diagnostics
    return result


def read_png_size(path):
    with path.open("rb") as image:
        header = image.read(24)
    if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise PDFError("pdftoppm did not produce a PNG")
    return struct.unpack(">II", header[16:24])


def render(poppler, path, info, page, size, output, crop):
    if page > info["page_count"]:
        raise PDFError(f"PDF p. {page} does not exist; PDF has {info['page_count']} pages")
    if output.suffix.lower() != ".png":
        raise PDFError("render output must have a .png suffix")
    if output.exists() or output.is_symlink():
        raise PDFError(f"render output already exists: {output}")
    if not output.parent.is_dir():
        raise PDFError(f"output directory does not exist: {output.parent}")

    options = [
        "-f", page, "-l", page, "-cropbox", "-hide-annotations", "-scale-to", size, "-singlefile", "-png",
    ]
    if crop:
        x, y, width, height = crop
        if x < 0 or y < 0 or width < 1 or height < 1 or x + width > size or y + height > size:
            raise PDFError("crop is outside the scaled pixel envelope")
        options.extend(["-x", x, "-y", y, "-W", width, "-H", height])

    with tempfile.TemporaryDirectory(prefix=".pdf-render-", dir=output.parent) as temp_dir:
        prefix = Path(temp_dir) / "page"
        _, diagnostic = poppler.run("pdftoppm", [*options, path, prefix])
        image_path = prefix.with_suffix(".png")
        if not image_path.is_file():
            raise PDFError("pdftoppm produced no image; try opening the page in a PDF viewer")
        width, height = read_png_size(image_path)
        if crop and (width, height) != tuple(crop[2:]):
            raise PDFError("crop exceeded the visible page; use coordinates from its full preview")
        # Publish a complete file without racing to overwrite an existing artifact.
        os.link(image_path, output)
    result = {
        "file": str(path),
        "pdf_page": page,
        "locator": f"PDF p. {page}",
        "output": str(output),
        "width_px": width,
        "height_px": height,
        "scale_to_px": size,
        "crop_px": crop,
    }
    diagnostics = list(info.get("diagnostics", []))
    if diagnostic and diagnostic not in diagnostics:
        diagnostics.append(diagnostic)
    if diagnostics:
        result["diagnostics"] = diagnostics
    return result


def make_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("inventory", help="list nested PDFs and group byte-identical duplicates")
    scan.add_argument("directory", type=Path)
    scan.add_argument("--max-files", type=bounded_int(1, 10000), default=1000)
    scan.add_argument("--max-file-mib", type=bounded_int(1, 4096), default=512)

    for name, help_text in (
        ("info", "read the page count and basic PDF metadata"),
        ("text", "extract bounded text from selected PDF pages"),
        ("candidates", "find candidate figure/table captions without displaying all page text"),
        ("render", "render one PDF page or crop as PNG"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("pdf", type=Path)
        command.add_argument("--timeout", type=bounded_int(1, 180), default=45)
        if name in {"text", "candidates"}:
            command.add_argument("--pages", required=True, help="physical pages, e.g. 1,3-5")
        if name == "text":
            command.add_argument("--max-chars", type=bounded_int(1, 30000), default=4500)
            command.add_argument("--offset", type=bounded_int(0, MAX_TEXT_BYTES), default=0)
        elif name == "render":
            command.add_argument("--page", type=bounded_int(1, 999999999), required=True)
            command.add_argument("--out", type=Path, required=True)
            command.add_argument("--size", type=bounded_int(100, 4000), default=1600)
            command.add_argument("--crop", type=int, nargs=4, metavar=("X", "Y", "W", "H"))
    return parser


def run(args):
    if args.command == "inventory":
        return inventory(args.directory.resolve(), args.max_files, args.max_file_mib * MIB)

    path = args.pdf.resolve(strict=True)
    if not path.is_file():
        raise PDFError(f"not a PDF file: {path}")
    poppler = Poppler(args.timeout)
    info = pdf_info(poppler, path)
    if args.command == "info":
        return info
    if args.command == "text":
        return extract(poppler, path, info, args.pages, args.max_chars, args.offset)
    if args.command == "candidates":
        return candidates(poppler, path, info, args.pages)
    return render(poppler, path, info, args.page, args.size, args.out.absolute(), args.crop)


def main():
    parser = make_parser()
    args = parser.parse_args()
    try:
        result = run(args)
    except (PDFError, OSError, RuntimeError) as error:
        parser.exit(2, f"pdf.py: {error}\n")
    # Keep multilingual text compact and escape any filesystem surrogate characters.
    serialized = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    sys.stdout.buffer.write(serialized.encode("utf-8", "backslashreplace"))


if __name__ == "__main__":
    main()
