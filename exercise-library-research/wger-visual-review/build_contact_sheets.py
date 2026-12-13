#!/usr/bin/env python3
"""Create visual review contact sheets for selected wger exercise videos.
Read-only with respect to the source API; downloads are temporary CI files only.
"""
import csv, json, os, subprocess, tempfile, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

API = "https://wger.de/api/v2/video/?limit=250"
# 30 deliberately varied candidates from the audited 93 exercise IDs.
TARGETS = [
    257, 1706, 1593, 909, 802, 206, 1748, 367, 507, 630,
    1304, 448, 1726, 1138, 380, 475, 2623, 1117, 1690, 1691,
    1660, 537, 1694, 161, 1775, 1744, 1731, 543, 584, 1513
]
OUT = Path("wger-visual-review")
OUT.mkdir(exist_ok=True)

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "fitness-seh-galeh-research-audit/1.0"})
    with urllib.request.urlopen(req, timeout=45) as response:
        return json.load(response)

payload = fetch_json(API)
records = payload.get("results", [])
while payload.get("next"):
    payload = fetch_json(payload["next"])
    records.extend(payload.get("results", []))

selected = []
for exercise_id in TARGETS:
    matches = [r for r in records if r.get("exercise") == exercise_id]
    if not matches:
        selected.append({"exercise_id": exercise_id, "status": "not_found"})
        continue
    main = [r for r in matches if r.get("is_main")]
    chosen = (main or matches)[0]
    selected.append({
        "exercise_id": exercise_id,
        "video_id": chosen.get("id"),
        "name": chosen.get("exercise_name") or chosen.get("name") or f"Exercise {exercise_id}",
        "url": chosen.get("video"),
        "license_id": chosen.get("license"),
        "license_author": chosen.get("license_author"),
        "is_main": chosen.get("is_main"),
        "status": "pending"
    })

font = ImageFont.load_default()
manifest_rows = []
cards = []
with tempfile.TemporaryDirectory() as td:
    for item in selected:
        if item["status"] != "pending" or not item.get("url"):
            manifest_rows.append(item)
            continue
        local = Path(td) / f'{item["exercise_id"]}.mp4'
        try:
            req = urllib.request.Request(item["url"], headers={"User-Agent": "fitness-seh-galeh-research-audit/1.0"})
            with urllib.request.urlopen(req, timeout=90) as response, open(local, "wb") as f:
                f.write(response.read())
            frames = []
            for idx, fraction in enumerate((0.18, 0.50, 0.82)):
                out = Path(td) / f'{item["exercise_id"]}_{idx}.jpg'
                # Read duration from ffprobe, then extract one representative frame.
                probe = subprocess.check_output([
                    "ffprobe", "-v", "error", "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1", str(local)
                ], text=True).strip()
                duration = float(probe)
                stamp = max(0.05, duration * fraction)
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "error", "-ss", str(stamp),
                    "-i", str(local), "-frames:v", "1", "-vf", "scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2",
                    str(out)
                ], check=True)
                frames.append(Image.open(out).convert("RGB"))
            card = Image.new("RGB", (1000, 245), "white")
            draw = ImageDraw.Draw(card)
            title = f'{item["exercise_id"]} | {item["name"]}'
            draw.text((12, 8), title[:130], fill="black", font=font)
            for i, frame in enumerate(frames):
                card.paste(frame, (12 + i * 330, 35))
                draw.text((12 + i * 330, 218), ("18%", "50%", "82%")[i], fill="black", font=font)
            cards.append((item["exercise_id"], card))
            item["status"] = "frames_extracted"
            item["duration_seconds"] = round(duration, 2)
            item["file_bytes"] = local.stat().st_size
        except Exception as exc:
            item["status"] = "download_or_decode_failed"
            item["error"] = str(exc)[:300]
        manifest_rows.append(item)

# Six exercises per sheet, five sheets total.
for start in range(0, len(cards), 6):
    group = cards[start:start+6]
    sheet = Image.new("RGB", (1000, 245 * len(group)), "white")
    for i, (_, card) in enumerate(group):
        sheet.paste(card, (0, i * 245))
    sheet.save(OUT / f"wger-contact-sheet-{start//6+1:02d}.jpg", quality=88)

with open(OUT / "visual-review-manifest.json", "w", encoding="utf-8") as f:
    json.dump(manifest_rows, f, ensure_ascii=False, indent=2)
with open(OUT / "visual-review-manifest.csv", "w", newline="", encoding="utf-8-sig") as f:
    fields = sorted({k for row in manifest_rows for k in row})
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(manifest_rows)

ok = sum(x.get("status") == "frames_extracted" for x in manifest_rows)
print(f"Selected {len(TARGETS)} candidates; extracted frames for {ok}; contact sheets: {len(cards)//6 + (1 if len(cards)%6 else 0)}")
if ok == 0:
    raise SystemExit("No videos could be visually sampled")

# Trigger visual-review workflow after workflow file registration.
