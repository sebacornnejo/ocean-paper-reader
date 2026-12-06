#!/usr/bin/env python3
"""Check a reading graph and render it locally without inferring relationships."""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

IDENTIFIER = re.compile(r"[a-z][a-z0-9_-]{0,63}")
PAPER_NODES = {
    "question", "method", "data", "evidence", "claim",
    "assumption", "limitation", "open_question",
}
PAPER_RELATIONS = {
    "addresses", "uses", "produces", "supports", "qualifies", "assumes",
    "limits", "motivates", "challenges",
}
LITERATURE_RELATIONS = {"cites", "agrees_with", "extends", "contradicts", "related_to"}
STATUSES = {"verified", "provisional", "unverified"}
SUBSTANTIVE_BASES = {"full_text", "visual"}
BASES = SUBSTANTIVE_BASES | {"abstract", "metadata", "secondary"}


class GraphError(ValueError):
    """The input does not satisfy the graph contract."""


def fields(value, expected, path):
    if not isinstance(value, dict):
        raise GraphError(f"{path}: expected an object")
    missing = expected - value.keys()
    extra = value.keys() - expected
    if missing or extra:
        raise GraphError(f"{path}: missing {sorted(missing)}, unexpected {sorted(extra)}")


def entries(value, path):
    if not isinstance(value, list):
        raise GraphError(f"{path}: expected an array")
    return enumerate(value)


def option(value, allowed, path):
    if not isinstance(value, str) or value not in allowed:
        raise GraphError(f"{path}: expected one of {', '.join(sorted(allowed))}")
    return value


def identifier(value, path):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise GraphError(f"{path}: expected an identifier matching {IDENTIFIER.pattern}")
    return value


def endpoint(value, nodes, path):
    node_id = identifier(value, path)
    if node_id not in nodes:
        raise GraphError(f"{path}: unknown node {node_id!r}")
    return node_id


def text(value, path):
    if not isinstance(value, str) or not value.strip():
        raise GraphError(f"{path}: expected nonempty text")
    for char in value:
        category = unicodedata.category(char)
        if category in {"Cc", "Cs", "Zl", "Zp"} or (
            category == "Cf" and char not in "\u200c\u200d"
        ):
            raise GraphError(f"{path}: text must fit on one line without control characters")
    return value.strip()


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise GraphError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def validate(data):
    if not isinstance(data, dict):
        raise GraphError("graph: expected an object")
    kind = option(data.get("kind"), {"paper", "literature"}, "graph.kind")
    is_paper = kind == "paper"
    required = {"version", "kind", "nodes", "edges"} | ({"paper"} if is_paper else set())
    fields(data, required, "graph")
    if type(data["version"]) is not int or data["version"] != 1:
        raise GraphError("graph.version: expected integer 1")
    paper = identifier(data["paper"], "graph.paper") if is_paper else None

    nodes = {}
    for index, node in entries(data["nodes"], "graph.nodes"):
        path = f"nodes[{index}]"
        fields(node, {"id", "type", "label"}, path)
        node_id = identifier(node["id"], f"{path}.id")
        if node_id in nodes:
            raise GraphError(f"{path}.id: duplicate node {node_id!r}")
        node_type = option(node["type"], PAPER_NODES if is_paper else {"paper"}, f"{path}.type")
        nodes[node_id] = {
            "id": node_id,
            "type": node_type,
            "label": text(node["label"], f"{path}.label"),
        }

    edges = {}
    for index, edge in entries(data["edges"], "graph.edges"):
        path = f"edges[{index}]"
        fields(edge, {"source", "target", "relation", "status", "anchors"}, path)
        source = endpoint(edge["source"], nodes, f"{path}.source")
        target = endpoint(edge["target"], nodes, f"{path}.target")
        if source == target:
            raise GraphError(f"{path}: source and target must differ")
        relation = option(
            edge["relation"], PAPER_RELATIONS if is_paper else LITERATURE_RELATIONS,
            f"{path}.relation",
        )
        key = (source, target, relation)
        if key in edges:
            raise GraphError(f"{path}: duplicate edge {key!r}")
        status = option(edge["status"], STATUSES, f"{path}.status")
        anchors = read_anchors(edge["anchors"], {paper} if is_paper else {source, target}, path)
        if status == "verified":
            required_papers = {paper} if is_paper else {source, target}
            if relation == "cites":
                required_papers = {source}
            substantive = {a["paper"] for a in anchors if a["basis"] in SUBSTANTIVE_BASES}
            if required_papers - substantive:
                raise GraphError(
                    f"{path}.anchors: verified {relation} needs full_text or visual "
                    f"from {', '.join(sorted(required_papers - substantive))}"
                )
        edges[key] = {
            "source": source, "target": target, "relation": relation,
            "status": status, "anchors": anchors,
        }

    graph = {"version": 1, "kind": kind}
    if is_paper:
        graph["paper"] = paper
    graph["nodes"] = [nodes[key] for key in sorted(nodes)]
    graph["edges"] = [edges[key] for key in sorted(edges)]
    return graph


def read_anchors(value, allowed_papers, edge_path):
    if not value:
        raise GraphError(f"{edge_path}.anchors: at least one source anchor is required")
    anchors = {}
    for index, anchor in entries(value, f"{edge_path}.anchors"):
        path = f"{edge_path}.anchors[{index}]"
        fields(anchor, {"paper", "location", "basis"}, path)
        paper = option(anchor["paper"], allowed_papers, f"{path}.paper")
        location = text(anchor["location"], f"{path}.location")
        basis = option(anchor["basis"], BASES, f"{path}.basis")
        key = (paper, location, basis)
        if key in anchors:
            raise GraphError(f"{path}: duplicate anchor {key!r}")
        anchors[key] = {"paper": paper, "location": location, "basis": basis}
    return [anchors[key] for key in sorted(anchors)]


# Full-width characters keep display labels legible and disable Markdown, HTML,
# Mermaid entities and directives. JSON and DOT retain the original characters.
MERMAID_CHARACTERS = str.maketrans({
    '"': "＂", "#": "＃", "%": "％", "&": "＆", "'": "＇", "*": "＊",
    "/": "／", "<": "＜", ">": "＞", "[": "［", "\\": "＼", "]": "］",
    "`": "｀", "{": "｛", "|": "｜", "}": "｝", "_": "＿", "~": "～",
    "$": "＄", "!": "！", "=": "＝", "@": "＠",
})


def relation_label(edge):
    return f"{edge['relation'].replace('_', ' ')} ({edge['status']})"


def render_mermaid(graph):
    aliases = {node["id"]: "n" + node["id"].encode("ascii").hex() for node in graph["nodes"]}
    lines = ["flowchart TD"]
    for node in graph["nodes"]:
        label = node["label"].translate(MERMAID_CHARACTERS)
        lines.append(f'  {aliases[node["id"]]}["{label}"]')
    for edge in graph["edges"]:
        arrow = "-->" if edge["status"] == "verified" else "-.->"
        lines.append(
            f'  {aliases[edge["source"]]} {arrow}|"{relation_label(edge)}"| '
            f"{aliases[edge['target']]}"
        )
    return "\n".join(lines)


def quoted(value):
    return json.dumps(value, ensure_ascii=False)


def render_dot(graph):
    lines = ["digraph reading {", '  node [shape="box"];']
    for node in graph["nodes"]:
        lines.append(f'  {quoted(node["id"])} [label={quoted(node["label"])}];')
    for edge in graph["edges"]:
        tooltip = "\n".join(
            f"{anchor['paper']} · {anchor['location']} ({anchor['basis']})"
            for anchor in edge["anchors"]
        )
        style = "solid" if edge["status"] == "verified" else "dashed"
        lines.append(
            f'  {quoted(edge["source"])} -> {quoted(edge["target"])} '
            f'[label={quoted(relation_label(edge))}, style="{style}", tooltip={quoted(tooltip)}];'
        )
    lines.append("}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 graph JSON")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--check", action="store_true", help="validate without rendering")
    output.add_argument("--format", choices=("mermaid", "dot", "json"), default="mermaid")
    parser.add_argument("--output", type=Path, help="write to a new UTF-8 file")
    args = parser.parse_args(argv)
    if args.check and args.output:
        parser.error("--check and --output cannot be combined")

    try:
        raw = json.loads(args.input.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
        graph = validate(raw)
    except (ValueError, OSError, RecursionError) as error:
        parser.exit(2, f"graph: {error}\n")

    if args.check:
        return
    if args.format == "mermaid":
        result = render_mermaid(graph)
    elif args.format == "dot":
        result = render_dot(graph)
    else:
        result = json.dumps(graph, ensure_ascii=False, indent=2)
    if args.output is None:
        sys.stdout.buffer.write((result + "\n").encode("utf-8"))
        return
    try:
        with args.output.open("x", encoding="utf-8", newline="\n") as file:
            file.write(result + "\n")
    except OSError as error:
        parser.exit(2, f"graph: {error}\n")


if __name__ == "__main__":
    main()
