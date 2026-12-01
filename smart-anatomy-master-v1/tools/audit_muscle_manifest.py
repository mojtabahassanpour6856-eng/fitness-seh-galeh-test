#!/usr/bin/env python3
"""Create a reviewable inventory of atlas entries without guessing anatomy.

Region and side values are search hints only. No pair is auto-approved and
no geometry or preview asset is modified.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

# Match complete words with any punctuation/spacing around them. This handles
# atlas conventions such as "Left muscle", "muscle (left)", and "left-Muscle".
SIDE_PATTERNS = [
    ("left", re.compile(r"(?<![A-Za-z])(left|sinister)(?![A-Za-z])", re.I)),
    ("right", re.compile(r"(?<![A-Za-z])(right|dexter)(?![A-Za-z])", re.I)),
]

# Ordered, conservative anatomical search hints. These are never approvals.
REGION_RULES = [
    ("ocular", ("inferior rectus", "superior rectus", "lateral rectus",
                "medial rectus", "superior oblique", "inferior oblique",
                "levator palpebrae")),
    ("hand", ("adductor pollicis", "opponens pollicis", "lumbrical of hand",
              "palmar interosseous", "dorsal interosseous", "hand")),
    ("foot", ("lumbrical", "plantar interosseous", "adductor hallucis",
              "flexor hallucis brevis", "opponens digiti minimi",
              "abductor hallucis", "flexor digiti minimi", "foot")),
    ("lower_leg", ("gastrocnemius", "soleus", "tibialis", "fibularis",
                   "peroneus", "plantaris", "popliteus",
                   "extensor digitorum longus", "extensor hallucis longus",
                   "flexor digitorum longus", "flexor hallucis longus")),
    ("thigh", ("biceps femoris", "rectus femoris", "vastus", "sartorius",
               "gracilis", "semimembranosus", "semitendinosus",
               "adductor brevis", "adductor longus", "adductor magnus",
               "adductor minimus", "pectineus")),
    ("gluteal_hip", ("gluteus", "gemellus", "obturator", "piriformis",
                     "quadratus femoris", "iliacus", "psoas",
                     "tensor fasciae latae")),
    ("chest", ("pectoralis", "intercostal", "serratus", "subclavius")),
    ("abdomen", ("rectus abdominis", "external oblique", "internal oblique",
                 "transversus abdominis", "abdominal")),
    ("deltoid_shoulder", ("deltoid", "shoulder")),
    ("arm", ("biceps brachii", "triceps brachii", "brachialis",
             "brachioradialis", "forearm", "wrist")),
    ("back", ("latissimus", "trapezius", "rhomboid", "erector",
              "spinalis", "multifidus")),
    ("neck_head", ("masseter", "temporalis", "sternocleidomastoid",
                   "longus colli", "thyrohyoid", "genioglossus",
                   "hyoglossus", "arytenoid", "cricothyroid",
                   "vocalis", "platysma")),
    ("pelvic_floor", ("coccygeus", "pubococcygeus", "puborectalis",
                      "iliococcygeus", "anal sphincter", "perineal")),
]


def side_candidate(name: str, concept_id: str = "") -> str:
    """Return a side candidate; prefer the female atlas's explicit concept-ID token.

    HRA female IDs use the form VHF:left-ConceptName / VHF:right-ConceptName.
    Only this anchored, explicit syntax is accepted from concept IDs; ambiguous
    single-letter abbreviations remain unresolved.
    """
    concept_match = re.match(r"^VHF:(left|right)-", concept_id.strip(), re.I)
    if concept_match:
        return concept_match.group(1).casefold()

    matches = [side for side, pattern in SIDE_PATTERNS if pattern.search(name)]
    return matches[0] if len(matches) == 1 else "unresolved"


def region_hint(name: str) -> str:
    low = re.sub(r"[_-]+", " ", name.casefold())
    for region, terms in REGION_RULES:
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
                "side_candidate": side_candidate(name, str(part.get("conceptId") or "")),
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
        stem = row["name_source"]
        for _, pattern in SIDE_PATTERNS:
            stem = pattern.sub(" ", stem)
        stem = re.sub(r"[_\s()-]+", " ", stem).strip().casefold()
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

    from collections import Counter
    return {
        "kind": kind,
        "atlas_version": atlas.get("version", "unknown"),
        "selected_mesh_count": len(selected),
        "region_hint_counts": dict(sorted(Counter(r["region_hint"] for r in selected).items())),
        "side_candidate_counts": dict(sorted(Counter(r["side_candidate"] for r in selected).items())),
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
    fields = list(report["entries"][0]) if report["entries"] else [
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
