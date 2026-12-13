import json, subprocess, tempfile, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

BASE = "https://wger.de/api/v2/"
IDS = [367, 630, 1690, 1691, 1513]
HEADERS = {"User-Agent": "fitness-seh-galeh-research/1.0", "Accept": "application/json"}

def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def collect(endpoint, params):
    import urllib.parse
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    rows=[]
    while url:
        d=get(url); rows.extend(d.get("results", [])); url=d.get("next")
    return rows

videos=collect("video", {"limit":250})
exinfo=collect("exerciseinfo", {"limit":100,"language":2})
names={}
for item in exinfo:
    ex=item.get("exercise") or {}
    eid=ex.get("id")
    tr=next((t.get("name") for t in item.get("translations",[]) if t.get("language")==2 and t.get("name")),None)
    if eid: names[eid]=tr or f"Exercise {eid}"

out=Path("wger-focused-hold-review"); out.mkdir(exist_ok=True)
manifest=[]
with tempfile.TemporaryDirectory() as td:
    cards=[]
    for eid in IDS:
        matches=[v for v in videos if v.get("exercise")==eid]
        chosen=next((v for v in matches if v.get("is_main")), matches[0] if matches else None)
        if not chosen or not chosen.get("video"):
            manifest.append({"exercise_id":eid,"name":names.get(eid),"status":"not_found"})
            continue
        item={"exercise_id":eid,"name":names.get(eid),"video_id":chosen.get("id"),"license":chosen.get("license"),"author":chosen.get("license_author")}
        local=Path(td)/f"{eid}.mp4"
        req=urllib.request.Request(chosen["video"],headers={"User-Agent":HEADERS["User-Agent"]})
        with urllib.request.urlopen(req,timeout=120) as r, open(local,"wb") as f: f.write(r.read())
        duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(local)],text=True).strip())
        frames=[]
        for i in range(9):
            t=max(0.05,duration*(i+0.5)/9)
            p=Path(td)/f"{eid}_{i}.jpg"
            subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(t),"-i",str(local),"-frames:v","1","-vf","scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2",str(p)],check=True)
            frames.append(Image.open(p).convert("RGB"))
        card=Image.new("RGB",(1000,650),"white"); d=ImageDraw.Draw(card)
        d.text((10,8),f'{eid} | {item["name"]} | {duration:.1f}s',fill="black")
        for i,im in enumerate(frames):
            x=10+(i%3)*330; y=35+(i//3)*202
            card.paste(im,(x,y)); d.text((x,y+181),f'{(i+0.5)/9:.0%}',fill="black")
        cards.append(card); item["duration_seconds"]=round(duration,2); item["file_bytes"]=local.stat().st_size; item["status"]="nine_frames_extracted"
        manifest.append(item)
    if cards:
        sheet=Image.new("RGB",(1000,650*len(cards)),"white")
        for i,card in enumerate(cards): sheet.paste(card,(0,i*650))
        sheet.save(out/"focused-five-review.jpg",quality=90)
(out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print(f"Focused review: {sum(x.get('status')=='nine_frames_extracted' for x in manifest)}/{len(IDS)} videos")

# Trigger focused hold-review workflow after workflow registration.
