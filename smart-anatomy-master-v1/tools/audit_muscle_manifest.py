#!/usr/bin/env python3
"""Create a reviewable inventory of muscle atlas entries without guessing anatomy.

The report preserves source IDs and names. Side/name matches are candidates only;
no pair is auto-approved and no geometry or preview asset is modified.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

SIDE_PATTERNS = [
    ("left", re.compile(r"(?:^|[ _-])(left|sinister|l)(?:$|[ _-])", re.I)),
    ("right", re.compile(r"(?:^|[ _-])(right|dexter|r)(?:$|[ _-])", re.I)),
]
# Broad search buckets only; the bucket is a review hint, not an anatomical claim.
REGION_HINTS = {
    "chest": ("pectoralis", "pectoral", "chest"),
    "deltoid_shoulder": ("deltoid", "shoulder"),
    "arm": ("biceps", "triceps", "brachialis", "forearm", "wrist"),
    "back": ("latissimus", "trapezius", "rhomboid", "erector", "spinal"),
    "abdomen": ("rectus abdominis", "oblique", "abdominal"),
    "gluteal_hip": ("gluteus", "gluteal", "adductor", "iliopsoas", "tensor fascia"),
    "thigh": ("quadriceps", "hamstring", "vastus", "rectus femoris", "sartorius"),
    "lower_leg": ("gastrocnemius", "soleus", "tibialis", "fibularis", "peroneus"),
}


def side_candidate(name: str) -> str:
    for side, pattern in SIDE_PATTERNS:
        if pattern.search(name):
            return side
    return "unresolved"


def region_hint(name: str) -> str:
    low = name.casefold()
    for region, terms in REGION_HINTS.items():
        if any(term in low for term in terms):
            return region
    return "unclassified"


def build_report(atlas: dict, kind: str) -> dict:
    parts = atlas.get("parts")
    if not isinstance(parts, list):
        raise ValueError("Manifest must contain a parts array.")

    selected = []
    for part in parts:
        system = part.get("system")
        if (kind == "male" and (system == "muscular" or part.get("conceptId") in {"FMA32519", "FMA22532"})) or (
            kind == "female" and system == "donor-muscle"
        ):
            name = str(part.get("name") or "")
            selected.append({
                "mesh_id": str(part.get("id") or ""),
                "concept_id": str(part.get("conceptId") or ""),
                "name_source": name,
                "system": str(system or ""),
                "side_candidate": side_candidate(name),
                "region_hint": region_hint(name),
                "layer": "unresolved",
                "chunk": part.get("chunk"),
                "vertex_count": part.get("vertexCount"),
                "index_count": part.get("indexCount"),
                "bounds_source": part.get("bounds"),
                "pair_candidate": "",
                "review_status": "candidate_only",
            })

    by_normalized = defaultdict(list)
    for row in selected:
        # A pair candidate requires same normalized name stem and opposite side
        # words; it is deliberately not auto-approved.
        stem = row["name_source"]
        for _, pattern in SIDE_PATTERNS:
            stem = pattern.sub(" ", stem)
        stem = re.sub(r"[_\s-]+", " ", stem).strip().casefold()
        if stem and row["side_candidate"] in {"left", "right"}:
            by_normalized[stem].append(row)

    candidate_pairs = []
    for stem, rows in by_normalized.items():
        sides = {r["side_candidate"] for r in rows}
        if sides == {"left", "right"}:
            for row in rows:
                row["pair_candidate"] = stem
            candidate_pairs.append({
                "normalized_name_candidate": stem,
                "left_mesh_ids": [r["mesh_id"] for r in rows if r["side_candidate"] == "left"],
                "right_mesh_ids": [r["mesh_id"] for r in rows if r["side_candidate"] == "right"],
                "status": "needs_source_id_and_geometry_review",
            })

    return {
        "kind": kind,
        "atlas_version": atlas.get("version", "unknown"),
        "selected_mesh_count": len(selected),
        "region_hint_counts": dict(sorted(__import__("collections").Counter(r["region_hint"] for r in selected).items())),
        "side_candidate_counts": dict(sorted(__import__("collections").Counter(r["side_candidate"] for r in selected).items())),
        "candidate_pair_count": len(candidate_pairs),
        "candidate_pairs": candidate_pairs,
        "entries": selected,
        "warning": "Name-based region and side fields are search hints only. They are not validated anatomical labels or approved left/right pairs.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("male", "female"), required=True)
    parser.add_argument("--atlas", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    atlas = json.loads(args.atlas.read_text(encoding="utf-8"))
    report = build_report(atlas, args.kind)
    args.out.mkdir(parents=True, exist_ok=True)
    json_path = args.out / f"{args.kind}-muscle-inventory.json"
    csv_path = args.out / f"{args.kind}-muscle-inventory.csv"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = [k for k in report["entries"][0]] if report["entries"] else [
        "mesh_id", "concept_id", "name_source", "system", "side_candidate",
        "region_hint", "layer", "chunk", "vertex_count", "index_count",
        "bounds_source", "pair_candidate", "review_status"
    ]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(report["entries"])
    print(json.dumps({k: report[k] for k in (
        "kind", "selected_mesh_count", "region_hint_counts",
        "side_candidate_counts", "candidate_pair_count"
    )}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
