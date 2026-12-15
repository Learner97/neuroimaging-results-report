"""Report precomputed whole-brain clusters. No statistics or map writes."""
import csv
from decimal import Decimal, ROUND_HALF_UP


def cutoff(k):
    if type(k) is not int or k < 1:
        raise ValueError("K must be a positive voxel count")
    for boundary, minimum in ((2000, 150), (500, 50), (100, 30), (50, 20)):
        if k > boundary:
            return minimum
    return 15


def aal_counts(cluster_img, atlas_img, labels):
    """Optional. Same-space, same-grid 3D label images. Zero is background."""
    import numpy as np
    if (len(cluster_img.shape) != 3 or cluster_img.shape != atlas_img.shape or
            not np.allclose(cluster_img.affine, atlas_img.affine, rtol=0, atol=1e-4)):
        raise ValueError("Verify spaces and align the atlas to the original cluster grid")
    ids = np.asanyarray(cluster_img.dataobj)
    if not np.isfinite(ids).all() or not np.equal(ids, np.rint(ids)).all():
        raise ValueError("Use a cluster ID map, not a statistic map")
    mask = ids != 0
    ids = ids[mask]
    atlas = np.asanyarray(atlas_img.dataobj)[mask]
    if not np.isfinite(atlas).all() or not np.equal(atlas, np.rint(atlas)).all():
        raise ValueError("Expected discrete atlas IDs")
    pairs, counts = np.unique(np.column_stack((ids, atlas)), axis=0, return_counts=True)
    out = {}
    for (cid, label), n in zip(pairs, counts):
        row = out.setdefault(int(cid), {"k": 0, "regions": {}})
        row["k"] += int(n)
        if label != 0:
            name = labels[int(label)]  # missing LUT entries must be resolved
            if name in row["regions"]:
                raise ValueError(f"Ambiguous atlas label: {name}")
            row["regions"][name] = int(n)
    return out


def number(x):
    d = Decimal(str(x))
    if not d.is_finite():
        raise ValueError(f"Invalid numeric value: {x}")
    return d


def corrected_p(value):
    if value is None:
        return "—"
    s = str(value).strip()
    prefix = next((x for x in ("<=", "<", "≤") if s.startswith(x)), "")
    p = number(s[len(prefix):])
    if not 0 < p <= 1:
        raise ValueError("Check corrected p and its precision; zero is not a bound")
    if prefix:
        return prefix + format(p, "f").lstrip("0")
    if p < Decimal(".0001"):
        return "<.0001"
    return format(p.quantize(Decimal(".0001"), ROUND_HALF_UP), "f").lstrip("0")


def prepare(records, *, multi=None, empty_stats=()):
    """Return flat headers, formatted rows and an internal source-ID crosswalk."""
    groups = {}
    seen = set()
    for r in records:
        index = r.get("index", "").strip()
        contrast = r["contrast"].strip()
        source = str(r["cluster"]).strip()
        key = index, contrast, source
        if not contrast or r["cluster"] is None or not source or key in seen:
            raise ValueError(f"Missing or repeated cluster key: {key}")
        seen.add(key)
        groups.setdefault(index, {}).setdefault(contrast, []).append((source, r))
    if multi is None:
        multi = len(groups) > 1
    if (multi and "" in groups) or (not multi and len(groups) > 1):
        raise ValueError("Multi-index tables require Index for every record")
    retained, trace = [], []
    source_stats = set()
    for index, contrasts in groups.items():
        for contrast, items in contrasts.items():
            serial = 0
            for source, r in items:
                stat = r["stat"].strip().upper()
                if stat not in ("F", "T"):
                    raise ValueError("Expected F or T")
                source_stats.add(stat)
                k, regions = r["k"], r["regions"]
                limit = cutoff(k)
                if not isinstance(regions, dict):
                    raise ValueError("Missing overlap counts cannot be treated as zero")
                for name, n in regions.items():
                    if (not isinstance(name, str) or name != name.strip() or not name
                            or name.lower() in {"background", "unknown", "unlabeled", "0"}
                            or type(n) is not int or n < 0):
                        raise ValueError(f"Verify AAL name and count: {name}, {n}")
                if sum(regions.values()) > k:
                    raise ValueError(f"Overlap total exceeds K: {index}, {contrast}, {source}")
                kept = sorted(((name, n) for name, n in regions.items() if n > limit),
                              key=lambda pair: (-pair[1], pair[0]))
                audit = dict(index=index, contrast=contrast, original=source, k=k,
                             cutoff=limit, displayed=None)
                trace.append(audit)
                if not kept:
                    continue
                serial += 1
                audit["displayed"] = serial
                peak = number(r["peak"])
                if stat == "F" and peak < 0:
                    raise ValueError("Check statistic type and sign")
                if len(r["mni"]) != 3:
                    raise ValueError("Expected peak MNI X, Y, Z in mm")
                xyz = [format(number(x).normalize(), "f") for x in r["mni"]]
                region = ", ".join(f"{name} ({n})" for name, n in kept)
                value = peak.quantize(Decimal(".01"), ROUND_HALF_UP)
                prefix = ([index] if multi else []) + [contrast, str(serial), region, str(k)]
                retained.append((prefix, stat, f"{value:.2f}", [*xyz, corrected_p(r["p"])]))

    # Only create columns used by retained clusters. Preserve known tests for an empty CSV.
    stats = {row[1] for row in retained} or source_stats or set(empty_stats)
    if not stats <= {"F", "T"}:
        raise ValueError("empty_stats must contain F or T")
    stats = sorted(stats)
    headers = (["Index"] if multi else []) + [
        "Contrast", "Cluster", "Brain region", "K",
        *(f"Peak {s}" for s in stats), "X", "Y", "Z", "Corrected p"]
    rows = [prefix + [value if s == stat else "" for s in stats] + suffix
            for prefix, stat, value, suffix in retained]
    return headers, rows, trace


def write_csv(path, headers, rows):
    """Write a new report CSV. Keep the input result files unchanged."""
    with open(path, "x", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def add_table(doc, headers, rows, *, size=10, width_cm=None):
    """Append an editable two-level table to a python-docx Document."""
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    if not rows:
        return None
    def tag(parent, name, **attrs):
        e = OxmlElement("w:" + name)
        for key, value in attrs.items():
            e.set(qn("w:" + key), str(value))
        parent.append(e)
        return e

    section = doc.sections[-1]
    width = Cm(width_cm) if width_cm else section.page_width - section.left_margin - section.right_margin
    multi = headers[0] == "Index"
    weights = ([8, 13, 7.5, 27.2, 5.5, 9, 6.6, 6.6, 6.6, 10] if multi else
               [14.5, 7.5, 33.7, 5.5, 9, 6.6, 6.6, 6.6, 10])
    if "Peak F" in headers and "Peak T" in headers:
        weights[headers.index("Brain region")] -= 6
        peak = headers.index("Peak F")
        weights[peak:peak + 1] = [7.5, 7.5]
    if len(headers) != len(weights) or any(len(r) != len(headers) for r in rows):
        raise ValueError("Check column count")
    table = doc.add_table(rows=2, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    props = table._tbl.tblPr
    borders = tag(props, "tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if edge in ("top", "bottom"):
            tag(borders, edge, val="single", sz=12, color="000000")
        else:
            tag(borders, edge, val="nil")
    margins = tag(props, "tblCellMar")
    for edge in ("top", "bottom", "left", "right"):
        tag(margins, edge, w=65 if edge in ("top", "bottom") else 42, type="dxa")
    for i, w in enumerate(weights):
        col = table.columns[i]
        col.width = int(width * w / sum(weights))
        for cell in col.cells:
            cell.width = col.width

    def put(cell, text, *, heading=False, left=False, region=False):
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if left else WD_ALIGN_PARAGRAPH.CENTER
        fmt = p.paragraph_format
        fmt.space_before = fmt.space_after = fmt.first_line_indent = Pt(0)
        fmt.keep_together = True
        fmt.keep_with_next = heading
        fmt.line_spacing = 1.05
        tag(p._p.get_or_add_pPr(), "snapToGrid", val=0)
        # Keep each region and count together at a line break.
        parts = text.replace(" (", "\u00a0(").split(", ", 1) if region else [text]
        for i, part in enumerate(parts):
            run = p.add_run((", " if i else "") + part)
            run.bold = heading or (region and i == 0)
            run.font.name = "Times New Roman"
            run.font.size = Pt(size)
            run.font.color.rgb = RGBColor(0, 0, 0)
            run._r.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
            tag(run._r.rPr, "noProof")

    x = headers.index("X")
    for j, title in enumerate(headers):
        if j in range(x, x + 3):
            put(table.cell(1, j), title, heading=True)
        else:
            cell = table.cell(0, j).merge(table.cell(1, j))
            put(cell, "Corrected\np" if title == "Corrected p" else title, heading=True)
    span = table.cell(0, x).merge(table.cell(0, x + 2))
    put(span, "Peak MNI coordinates", heading=True)
    tag(tag(span._tc.get_or_add_tcPr(), "tcBorders"), "bottom", val="single", sz=4, color="000000")
    for i, row in enumerate(table.rows):
        tr = row._tr.get_or_add_trPr()
        tag(tr, "tblHeader")
        tag(tr, "cantSplit")
        if i == 1:
            for tc in row._tr.tc_lst:
                tag(tag(tc.get_or_add_tcPr(), "tcBorders"), "bottom", val="single", sz=6, color="000000")
    for values in rows:
        row = table.add_row()
        tag(row._tr.get_or_add_trPr(), "cantSplit")
        for cell, field, value in zip(row.cells, headers, values):
            put(cell, value, left=field in ("Contrast", "Brain region"), region=field == "Brain region")
    return table
