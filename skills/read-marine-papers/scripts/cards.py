#!/usr/bin/env python3
"""Make local, versioned Markdown reading cards and a linked inventory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
import unicodedata
from urllib.parse import quote_from_bytes

from pdf import MIB, PDFError, bounded_int, inventory


LABELS = {
    "es": {
        "index": "Índice de fuentes",
        "guide": "Cada entrada identifica una versión del archivo. El estado de lectura se registra en la ficha.",
        "card": "Ficha de lectura", "source": "Fuente relativa al corpus",
        "hash": "Huella SHA-256", "pending": "Identidad pendiente. Motivo",
        "state": "Estado de lectura: pendiente", "question": "Pregunta de lectura",
        "evidence": "Afirmaciones y evidencia",
        "instructions": "Registra cada afirmación con su página física, sección y panel si corresponde.",
        "limits": "Supuestos, límites y próxima lectura",
        "note_link": "Ficha", "file_link": "Archivo", "duplicate": "Copia binaria de",
        "empty": "No se encontraron archivos PDF.",
        "too_large": "supera el límite de tamaño", "unreadable": "archivo ilegible",
        "unreadable_directory": "directorio ilegible",
        "changed_during_read": "el archivo cambió durante el inventario",
        "index_prefix": "indice", "suffix": "",
    },
    "en": {
        "index": "Source index",
        "guide": "Each entry identifies one file version. See the card for its reading status.",
        "card": "Reading card", "source": "Path relative to the corpus",
        "hash": "SHA-256 fingerprint", "pending": "File identity pending. Reason",
        "state": "Reading status: pending", "question": "Reading question",
        "evidence": "Claims and evidence",
        "instructions": "Record each claim with its PDF page, section, and figure panel where applicable.",
        "limits": "Assumptions, limitations, and further reading",
        "note_link": "Card", "file_link": "File", "duplicate": "Byte-for-byte copy of",
        "empty": "No PDF files found.",
        "too_large": "exceeds the size limit", "unreadable": "unreadable file",
        "unreadable_directory": "unreadable directory",
        "changed_during_read": "file changed during inventory",
        "index_prefix": "index", "suffix": ".en",
    },
}


def label(value):
    """Display untrusted names as text, including Markdown and HTML punctuation."""
    pieces = []
    for char in value:
        if unicodedata.category(char).startswith("C"):
            pieces.append(f"U+{ord(char):04X}")
        elif char.isalnum() or char in " /.-":
            pieces.append(char)
        else:
            pieces.append(f"&#{ord(char)};")
    return "".join(pieces)


def create_once(path, content):
    """Publish complete files in one step, including during concurrent retries."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        staging = Path(temp.name)
    try:
        staging.write_bytes(content.encode("utf-8"))
        try:
            os.link(staging, path)
            return True
        except FileExistsError:
            if not stat.S_ISREG(path.lstat().st_mode):
                raise PDFError(f"destination is not a regular file: {path.name}")
            return False
    finally:
        staging.unlink(missing_ok=True)


def source_link(source, destination):
    try:
        relative = os.path.relpath(source, destination).replace(os.sep, "/")
    except ValueError:  # Windows volumes have no relative path between them.
        return None
    return quote_from_bytes(os.fsencode(relative), safe="/")


def build(root, out, max_files, max_bytes, language="es"):
    if out.is_symlink():
        raise PDFError("output must be a directory, not a symbolic link")
    root = root.resolve(strict=True)
    out = out.resolve()
    if out == root or root in out.parents or out in root.parents:
        raise PDFError("input and output directories must be separate and non-nested")
    records = inventory(root, max_files, max_bytes)
    out.mkdir(parents=True, exist_ok=True)
    labels = LABELS[language]
    index = [f"# {labels['index']}", "", labels["guide"], ""]
    counts = {"sources": 0, "new_cards": 0, "existing_cards": 0, "duplicates": 0, "incomplete": 0}
    for item in records["papers"]:
        relative = item["path"]
        name = label(relative)
        status = item["status"]
        version = item.get("sha256", status)
        note = f'{item["note_id"]}-{version}{labels["suffix"]}.md'
        identity = (f"{labels['hash']}: `{version}`" if status == "ok"
                    else f"{labels['pending']}: {labels.get(status, status)}")
        card = "\n\n".join((
            f"# {labels['card']}", f"{labels['source']}: {name}", identity, labels["state"],
            f"## {labels['question']}", f"## {labels['evidence']}", labels["instructions"],
            f"## {labels['limits']}",
        )) + "\n"
        created = create_once(out / note, card)
        counts["sources"] += 1
        counts["new_cards" if created else "existing_cards"] += 1
        entry = f"- {name} · [{labels['note_link']}]({note})"
        link = source_link(root / relative, out)
        if link:
            entry += f" · [{labels['file_link']}]({link})"
        if "duplicate_of" in item:
            entry += f' · {labels["duplicate"]} {label(item["duplicate_of"])}'
            counts["duplicates"] += 1
        if status != "ok":
            entry += f' · {labels.get(status, status)}'
            counts["incomplete"] += 1
        index.append(entry)
    for skipped in records["skipped"]:
        index.append(f'- {label(skipped["path"])} · {labels.get(skipped["reason"], skipped["reason"])}')
        counts["incomplete"] += 1
    if not records["papers"] and not records["skipped"]:
        index.append(labels["empty"])
    text = "\n".join(index) + "\n"
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    target = out / f"{labels['index_prefix']}-{digest}.md"
    create_once(target, text)
    return {**counts, "index": str(target)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--language", choices=sorted(LABELS), default="es", help="language of cards and index (default: es)")
    parser.add_argument("--max-files", type=bounded_int(1, 100000), default=1000)
    parser.add_argument("--max-file-mib", type=bounded_int(1, 4096), default=512)
    args = parser.parse_args()
    try:
        result = build(args.source, args.out, args.max_files, args.max_file_mib * MIB, args.language)
        print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    except (OSError, RuntimeError, PDFError) as error:
        parser.exit(2, f"cards.py: {error}\n")


if __name__ == "__main__":
    main()
