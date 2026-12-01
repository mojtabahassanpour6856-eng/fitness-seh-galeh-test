#!/usr/bin/env python3
"""Download only the binary chunks referenced by selected atlas muscle meshes.

Offline preparation only. No browser/runtime request is added to the preview.
"""
from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse
from urllib.request import Request, urlopen

EXTRA_MALE_FMA = {"FMA32519", "FMA22532"}
DEFAULT_BASES = {
    "male": "https://raw.githubusercontent.com/mostischmidbauer/human-atlas/main/public/models/",
    "female": "https://raw.githubusercontent.com/slorksmo/Human-Atlas/main/public/models/",
}
ALLOWED_HOSTS = {"raw.githubusercontent.com"}


def selected_parts(atlas: dict, kind: str,
                   concept_ids: set[str] | None = None) -> list[dict]:
    if concept_ids:
        available = {str(p.get("conceptId", "")) for p in atlas["parts"]}
        missing = sorted(concept_ids - available)
        if missing:
            raise ValueError("Requested conceptId(s) absent from manifest: " + ", ".join(missing))
        return [p for p in atlas["parts"] if str(p.get("conceptId", "")) in concept_ids]
    if kind == "male":
        return [
            p for p in atlas["parts"]
            if p.get("system") == "muscular"
            or p.get("conceptId") in EXTRA_MALE_FMA
        ]
    return [p for p in atlas["parts"] if p.get("system") == "donor-muscle"]


def required_chunks(atlas: dict, kind: str,
                    concept_ids: set[str] | None = None) -> list[dict]:
    if not isinstance(atlas.get("parts"), list) or not isinstance(atlas.get("chunks"), list):
        raise ValueError("Manifest must contain parts and chunks arrays.")
    parts = selected_parts(atlas, kind, concept_ids)
    if not parts:
        raise ValueError(f"No muscle meshes selected for kind={kind}.")
    indexes = sorted({int(part["chunk"]) for part in parts})
    result = []
    for index in indexes:
        if index < 0 or index >= len(atlas["chunks"]):
            raise ValueError(f"Chunk index {index} is outside the manifest chunk table.")
        info = atlas["chunks"][index]
        filename = Path(urlparse(str(info.get("url", ""))).path).name
        expected = int(info.get("bytes", 0))
        if not filename or expected <= 0:
            raise ValueError(f"Chunk {index} has an invalid filename or byte size.")
        result.append({"index": index, "filename": filename, "bytes": expected})
    return result


def download_chunk(base_url: str, filename: str, expected_bytes: int,
                   output_dir: Path, timeout: int = 90) -> Path:
    parsed = urlparse(base_url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError("Downloads are restricted to HTTPS raw.githubusercontent.com URLs.")
    url = urljoin(base_url.rstrip("/") + "/", quote(filename))
    request = Request(url, headers={
        "User-Agent": "Smart-Anatomy-Master-V1-offline-asset-preparer",
        "Accept": "application/octet-stream",
    })
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / filename
    payload = bytearray()
    with urlopen(request, timeout=timeout) as response:
        while True:
            block = response.read(1024 * 1024)
            if not block:
                break
            payload.extend(block)
    if len(payload) != expected_bytes:
        raise ValueError(
            f"{filename}: manifest expects {expected_bytes} bytes, received {len(payload)}."
        )

    fd, temporary_name = tempfile.mkstemp(
        prefix=filename + ".", suffix=".part", dir=output_dir
    )
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        Path(temporary_name).replace(destination)
    except Exception:
        Path(temporary_name).unlink(missing_ok=True)
        raise
    return destination


def fetch_chunks(atlas_path: Path, output_dir: Path, kind: str,
                 base_url: str | None = None,
                 concept_ids: set[str] | None = None) -> dict:
    atlas = json.loads(atlas_path.read_text(encoding="utf-8"))
    base = base_url or DEFAULT_BASES[kind]
    report = {"kind": kind, "manifest": str(atlas_path), "downloaded": [], "errors": []}
    for item in required_chunks(atlas, kind, concept_ids):
        try:
            path = download_chunk(base, item["filename"], item["bytes"], output_dir)
            report["downloaded"].append({
                "index": item["index"], "file": str(path), "bytes": path.stat().st_size
            })
        except Exception as exc:
            report["errors"].append(f"{item['filename']}: {exc}")
            break
    report["ok"] = not report["errors"] and len(report["downloaded"]) == len(required_chunks(atlas, kind, concept_ids))
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("male", "female"), required=True)
    parser.add_argument("--atlas", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--base-url", help="Optional HTTPS raw.githubusercontent.com models directory.")
    parser.add_argument("--concept-id", action="append", dest="concept_ids", help="Select only this atlas conceptId; repeat for multiple structures.")
    args = parser.parse_args()
    try:
        report = fetch_chunks(args.atlas, args.out, args.kind, args.base_url, set(args.concept_ids or []))
    except Exception as exc:
        report = {"ok": False, "errors": [str(exc)]}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
