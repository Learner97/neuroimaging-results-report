"""Read-only comparison of visible body text, table cells and picture references in two DOCX files."""
import argparse
from difflib import SequenceMatcher
from hashlib import sha256
import json
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn


def snapshot(path):
    doc = Document(path)
    body = doc._element.body
    # Combine runs so a font-only change does not count as a text edit.
    text = []
    for para in body.xpath(".//w:p[not(ancestor::w:tbl)]"):
        value = "".join(para.xpath(".//w:t/text() | .//m:t/text()"))
        if value:
            text.append(value)
    tables = []
    for table in body.xpath(".//w:tbl"):
        rows = []
        for row in table.xpath("./w:tr"):
            rows.append(tuple(tuple("".join(p.xpath(".//w:t/text() | .//m:t/text()"))
                                    for p in cell.xpath("./w:p")) for cell in row.xpath("./w:tc")))
        tables.append(tuple(rows))

    images = []
    for node in body.xpath(".//*[local-name()='blip' or local-name()='imagedata']"):
        rid = node.get(qn("r:embed")) or node.get(qn("r:link")) or node.get(qn("r:id"))
        if not rid:
            raise ValueError("Picture without an identifiable relationship")
        rel = doc.part.rels[rid]
        if rel.is_external:
            # Never fetch a linked image. Only its target can be compared.
            images.append(("link", rel.target_ref))
        else:
            images.append(("embedded", sha256(rel.target_part.blob).digest()))
    return {"text": text, "tables": tables, "images": images}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("revised", type=Path)
    parser.add_argument("--preserve", nargs="+", choices=["text", "tables", "images"], default=[])
    args = parser.parse_args()
    before, after = snapshot(args.original), snapshot(args.revised)
    result = {}
    for key in before:
        old, new = before[key], after[key]
        # Report positions, never participant text. A missing range represents insertion/deletion.
        changes = [{"change": op, "old": [a+1, b] if b > a else None, "new": [c+1, d] if d > c else None}
                   for op, a, b, c, d in SequenceMatcher(None, old, new, autojunk=False).get_opcodes()
                   if op != "equal"]
        result[key] = {"original": len(old), "revised": len(new), "changed": old != new,
                       "ranges_1_based": changes[:20], "total_ranges": len(changes)}
    result["external_links"] = [sum(kind == "link" for kind, _ in x["images"]) for x in (before, after)]
    result["violations"] = [key for key in args.preserve if result[key]["changed"]]
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(1 if result["violations"] else 0)
