#!/usr/bin/env python3
"""Audit projected SVG candidates without modifying the preview or SVG geometry.

This is a structural/coordinate audit, not an anatomical-accuracy certificate.
The projector currently emits only M/L/Z path commands, so this parser is
intentionally strict and fails closed if another command appears.
"""
from __future__ import annotations

import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

SVG_NS = "{http://www.w3.org/2000/svg}"
TOKEN = re.compile(r"[MLZ]|-?\d+(?:\.\d+)?")
NUMBER = re.compile(r"^-?\d+(?:\.\d+)?$")


def inspect_svg(path: Path) -> dict:
    root = ET.parse(path).getroot()
    view_box = [float(x) for x in root.attrib.get("viewBox", "").split()]
    if len(view_box) != 4 or view_box[2] <= 0 or view_box[3] <= 0:
        raise ValueError(f"{path}: missing/invalid viewBox")

    paths = root.findall(f".//{SVG_NS}path")
    source_ids = [p.attrib.get("data-source-id", "") for p in paths]
    missing_ids = sum(not value for value in source_ids)
    duplicate_ids = len(source_ids) - len(set(source_ids))
    all_points = []
    tiny_subpaths = 0
    subpath_count = 0
    command_errors = []

    for index, element in enumerate(paths):
        data = element.attrib.get("d", "")
        tokens = TOKEN.findall(data)
        if "".join(tokens).replace(" ", "") != re.sub(r"\s+", "", data):
            command_errors.append(index)
            continue
        i = 0
        current = []
        while i < len(tokens):
            token = tokens[i]
            if token == "M":
                if current:
                    subpath_count += 1
                    if polygon_area(current) < 3.0:
                        tiny_subpaths += 1
                current = []
                i += 1
                if i + 1 >= len(tokens) or not NUMBER.match(tokens[i]) or not NUMBER.match(tokens[i + 1]):
                    command_errors.append(index)
                    break
                current.append((float(tokens[i]), float(tokens[i + 1])))
                i += 2
            elif token == "L":
                i += 1
                if i + 1 >= len(tokens) or not NUMBER.match(tokens[i]) or not NUMBER.match(tokens[i + 1]):
                    command_errors.append(index)
                    break
                current.append((float(tokens[i]), float(tokens[i + 1])))
                i += 2
            elif token == "Z":
                subpath_count += 1
                if polygon_area(current) < 3.0:
                    tiny_subpaths += 1
                current = []
                i += 1
            else:
                command_errors.append(index)
                break
        for match in re.finditer(r"M\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)|L\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)", data):
            x = match.group(1) or match.group(3)
            y = match.group(2) or match.group(4)
            all_points.append((float(x), float(y)))

    x0, y0, width, height = view_box
    outside_points = [(x, y) for x, y in all_points
                      if x < x0 or y < y0 or x > x0 + width or y > y0 + height]
    bounds = None if not all_points else [
        min(x for x, _ in all_points), min(y for _, y in all_points),
        max(x for x, _ in all_points), max(y for _, y in all_points)
    ]
    return {
        "file": str(path),
        "viewBox": view_box,
        "pathCount": len(paths),
        "uniqueSourceIds": len(set(source_ids) - {""}),
        "missingSourceIds": missing_ids,
        "duplicateSourceIds": duplicate_ids,
        "subpathCount": subpath_count,
        "tinySubpathsUnder3px2": tiny_subpaths,
        "pointCount": len(all_points),
        "outOfViewBoxPointCount": len(outside_points),
        "coordinateBounds": bounds,
        "unsupportedPathCommandIndices": sorted(set(command_errors)),
        "structuralPass": not (missing_ids or duplicate_ids or outside_points or command_errors),
        "warning": "Structural pass does not certify anatomical correctness, silhouette containment, bilateral correspondence, or visual quality."
    }


def polygon_area(points: list[tuple[float, float]]) -> float:
    if len(points) < 3:
        return 0.0
    return abs(sum(points[i][0] * points[(i + 1) % len(points)][1]
                   - points[(i + 1) % len(points)][0] * points[i][1]
                   for i in range(len(points))) / 2.0)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svgs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    reports = [inspect_svg(path) for path in args.svgs]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"reports": reports}, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    print(json.dumps(reports, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
