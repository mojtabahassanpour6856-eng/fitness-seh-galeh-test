#!/usr/bin/env python3
"""Fetch only binary chunks referenced by selected muscle meshes.

This script is an offline asset-preparation tool. It never edits preview HTML,
SVG assets, application data, or the production repository.
"""
from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

SOURCES = {
    "male": {
        "manifest": "https://raw.githubusercontent.com/mostischmidbauer/human-atlas/main/public/models/atlas.json",
        "prefix": "body-",
        "system": "muscular",
        "extra_concepts": {"FMA32519", "FMA22532"},
        "manifest_name": "atlas.json",
        "base_url": "https://raw.githubusercontent.com/mostischmidbauer/human-atlas/main/public/models/",
    },
    "female": {
        "manifest": "https://raw.githubusercontent.com/slorksmo/Human-Atlas/main/public/models/atlas-female.json",
        "prefix": "female-",
        "system": "donor-muscle",
        "extra_concepts": set(),
        "manifest_name": "atlas-female.json",
        "base_url": "https://raw.githubusercontent.com/slorksmo/Human-Atlas/main/public/models/",
    },
}
ALLOWED_HOST = "raw.githubusercontent.com"


def fetch(url: str, timeout: int = 120) -> bytes:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != ALLOWED_HOST:
        raise ValueError(f"Refusing non-approved source URL: {url}")
    request = Request(url, headers={"User-Agent": "SmartAnatomyMasterV1/1.0"})
    with urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status} for {url}")
        return response.read()


def selected_parts(atlas: dict, kind: str, include_integumentary: bool = False) -> list[dict]:
    if include_integumentary and kind != "male":
        raise ValueError("Integumentary surface acquisition is supported only for male atlas.")
    cfg = SOURCES[kind]
    parts = atlas.get("parts")
    chunks = atlas.get("chunks")
    if not isinstance(parts, list) or not isinstance(chunks, list):
        raise ValueError("Manifest must contain parts and chunks arrays.")
    chosen = [
        p for p in parts
        if p.get("system") == cfg["system"]
        or p.get("conceptId") in cfg["extra_concepts"]
        or (include_integumentary and kind == "male" and p.get("system") == "integumentary")
    ]
    if not chosen:
        raise ValueError(f"No muscle meshes selected for {kind}.")
    ids = [str(p.get("id", "")) for p in chosen]
    if not all(ids) or len(ids) != len(set(ids)):
        raise ValueError("Selected mesh IDs are missing or duplicated.")
    return chosen


def required_chunks(atlas: dict, kind: str, include_integumentary: bool = False) -> list[dict]:
    chunks = atlas["chunks"]
    indexes = sorted({int(p["chunk"]) for p in selected_parts(atlas, kind, include_integumentary)})
    result = []
    for index in indexes:
        if index < 0 or index >= len(chunks):
            raise ValueError(f"Chunk index {index} outside manifest chunk table.")
        item = chunks[index]
        filename = Path(urlparse(str(item.get("url", ""))).path).name
        expected = int(item.get("bytes", 0))
        if not filename or not filename.startswith(SOURCES[kind]["prefix"]):
            raise ValueError(f"Unexpected chunk filename at index {index}: {filename}")
        if expected <= 0:
            raise ValueError(f"Invalid byte count for {filename}: {expected}")
        result.append({"index": index, "filename": filename, "bytes": expected})
    return result


def atomic_download(url: str, destination: Path, expected_bytes: int) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    data = fetch(url)
    if len(data) != expected_bytes:
        raise ValueError(
            f"{destination.name}: expected {expected_bytes} bytes, received {len(data)}"
        )
    fd, temp_name = tempfile.mkstemp(prefix=destination.name + ".", dir=destination.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, destination)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=tuple(SOURCES), required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, help="Use a previously downloaded manifest.")
    parser.add_argument("--include-integumentary", action="store_true", help="Fetch actual male integumentary surface meshes for silhouette QA.")
    args = parser.parse_args()
    if args.include_integumentary and args.kind != "male":
        parser.error("--include-integumentary is supported only for --kind male")

    cfg = SOURCES[args.kind]
    args.out.mkdir(parents=True, exist_ok=True)
    manifest_path = args.manifest or (args.out / cfg["manifest_name"])
    if args.manifest is None:
        manifest_bytes = fetch(cfg["manifest"])
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_bytes(manifest_bytes)
    atlas = json.loads(manifest_path.read_text(encoding="utf-8"))
    meshes = selected_parts(atlas, args.kind, args.include_integumentary)
    chunks = required_chunks(atlas, args.kind, args.include_integumentary)

    downloaded = []
    for chunk in chunks:
        url = cfg["base_url"] + chunk["filename"]
        target = args.out / chunk["filename"]
        if target.exists() and target.stat().st_size == chunk["bytes"]:
            status = "reused-size-only"
        else:
            atomic_download(url, target, chunk["bytes"])
            status = "downloaded"
        downloaded.append({**chunk, "status": status})

    report = {
        "kind": args.kind,
        "manifest": str(manifest_path),
        "selectedMeshes": len(meshes),
        "includedIntegumentary": bool(args.include_integumentary),
        "selectedIntegumentaryMeshes": sum(p.get("system") == "integumentary" for p in meshes),
        "requiredChunkCount": len(chunks),
        "requiredBytes": sum(c["bytes"] for c in chunks),
        "chunks": downloaded,
        "complete": all((args.out / c["filename"]).stat().st_size == c["bytes"] for c in chunks),
        "note": "Byte completeness only; reused-size-only files are not cryptographically verified. Run validate_muscle_atlas.py before projection.",
    }
    report_name = "surface-download-report.json" if args.include_integumentary else "download-report.json"
    report_path = args.out / report_name
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["complete"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
