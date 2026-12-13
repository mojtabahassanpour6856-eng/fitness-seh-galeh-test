#!/usr/bin/env python3
"""Deep technical review pack: 13 promising additions + 8 held wger candidates.
Read-only with respect to source records; preserves original MP4s and metadata.
"""
import csv, json, subprocess, tempfile, urllib.request, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TARGETS = [
 (12,"Seated Hip Adduction","priority"),(46,"Barbell Lunges Standing","priority"),
 (82,"Bent-over Lateral Raises","priority"),(92,"Biceps Curls With Dumbbell","priority"),
 (211,"Dumbbell Triceps Extension","priority"),(238,"Fly With Dumbbells","priority"),
 (275,"Hammercurls on Cable","priority"),(567,"Shoulder Press, Dumbbells","priority"),
 (655,"Tricep Dumbbell Kickback","priority"),(803,"One Arm Triceps Extensions on Cable","priority"),
 (1509,"Cable Tricep Kickback","priority"),(1969,"Single-arm cable pushdown","priority"),
 (2669,"Bent Over Dumbbell Rows (Two Arms)","priority"),
 (367,"Leg Curls (standing)","hold"),(630,"Sumo Deadlift","hold"),
 (222,"Facepull","hold"),(349,"Lateral Rows on Cable, One Armed","hold"),
 (374,"Leg Presses (wide)","hold"),(570,"Shoulder Shrug","hold"),
 (615,"Squats","hold"),(1773,"Legend Incline Bench Press","hold")
]
API="https://wger.de/api/v2/video/?limit=250"
OUT=Path("wger-21-deep-review"); VIDEOS=OUT/"videos"; VIDEOS.mkdir(parents=True,exist_ok=True)
def fetch(url):
 req=urllib.request.Request(url,headers={"User-Agent":"fitness-seh-galeh-research-audit/1.0"})
 with urllib.request.urlopen(req,timeout=90) as r: return json.load(r)
payload=fetch(API); records=payload.get("results",[])
while payload.get("next"):
 payload=fetch(payload["next"]); records.extend(payload.get("results",[]))
manifest=[]; cards=[]; font=ImageFont.load_default()
with tempfile.TemporaryDirectory() as td:
 for eid,title,group in TARGETS:
  matches=[x for x in records if x.get("exercise")==eid]
  if not matches:
   manifest.append({"exercise_id":eid,"name":title,"group":group,"status":"not_found"}); continue
  chosen=next((x for x in matches if x.get("is_main")),matches[0])
  row={"exercise_id":eid,"name":title,"group":group,"video_id":chosen.get("id"),
       "source_url":chosen.get("video"),"is_main":chosen.get("is_main"),
       "license_id":chosen.get("license"),"license_author":chosen.get("license_author"),
       "license_title":chosen.get("license_title"),"license_object_url":chosen.get("license_object_url"),
       "author_url":chosen.get("license_author_url"),"alternate_video_count":len(matches)-1}
  try:
   dest=VIDEOS/f"{eid}-{title.lower().replace(' ','-').replace(',','')}.mp4"
   req=urllib.request.Request(row["source_url"],headers={"User-Agent":"fitness-seh-galeh-research-audit/1.0"})
   with urllib.request.urlopen(req,timeout=180) as r, open(dest,"wb") as f: shutil.copyfileobj(r,f)
   probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(dest)],text=True))
   stream=next(s for s in probe["streams"] if s.get("codec_type")=="video")
   duration=float(probe["format"].get("duration",0))
   # Full decode check (not just frame sampling).
   subprocess.run(["ffmpeg","-v","error","-i",str(dest),"-f","null","-"],check=True)
   frames=[]
   for i,fraction in enumerate((.08,.20,.32,.44,.56,.68,.80,.92)):
    out=Path(td)/f"{eid}_{i}.jpg"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(max(.05,duration*fraction)),"-i",str(dest),"-frames:v","1","-vf","scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2",str(out)],check=True)
    frames.append(Image.open(out).convert("RGB"))
   card=Image.new("RGB",(1000,430),"white"); d=ImageDraw.Draw(card)
   d.text((10,5),f"{eid} | {title} | {group} | {duration:.1f}s | {stream.get('width')}x{stream.get('height')} | {stream.get('codec_name')}",fill="black",font=font)
   for j,im in enumerate(frames):
    x=10+(j%4)*247; y=30+(j//4)*195
    card.paste(im,(x,y)); d.text((x,y+181),f"{(j+1)*100//9}%",fill="black",font=font)
   cards.append((eid,card))
   row.update({"status":"full_decode_ok","duration_seconds":round(duration,3),"width":stream.get("width"),
    "height":stream.get("height"),"codec":stream.get("codec_name"),"pixel_format":stream.get("pix_fmt"),
    "fps":stream.get("r_frame_rate"),"file_bytes":dest.stat().st_size,"local_file":str(dest)})
  except Exception as e: row.update({"status":"download_or_decode_failed","error":str(e)[:500]})
  manifest.append(row)
for start in range(0,len(cards),3):
 group=cards[start:start+3]; sheet=Image.new("RGB",(1000,430*len(group)),"white")
 for i,(_,card) in enumerate(group): sheet.paste(card,(0,i*430))
 sheet.save(OUT/f"deep-contact-sheet-{start//3+1:02d}.jpg",quality=90)
with open(OUT/"manifest.json","w",encoding="utf-8") as f: json.dump(manifest,f,ensure_ascii=False,indent=2)
with open(OUT/"manifest.csv","w",newline="",encoding="utf-8-sig") as f:
 fields=sorted({k for r in manifest for k in r}); w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(manifest)
ok=sum(r.get("status")=="full_decode_ok" for r in manifest)
print(f"Deep review complete: {ok}/{len(TARGETS)} videos fully decoded; MP4s and 8-frame sheets packaged.")
if not ok: raise SystemExit("No videos passed full decode")
