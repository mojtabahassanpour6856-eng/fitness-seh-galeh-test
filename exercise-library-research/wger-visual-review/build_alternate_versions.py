#!/usr/bin/env python3
"""Download and compare every wger video version for the 12 carry-forward exercise IDs.
Read-only research. Preserves each source video and its API license/author metadata.
"""
import csv, json, shutil, subprocess, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TARGETS = {
 12:"Seated Hip Adduction",46:"Barbell Lunges Standing",
 82:"Bent-over Lateral Raises",92:"Biceps Curls With Dumbbell",
 211:"Dumbbell Triceps Extension",238:"Fly With Dumbbells",
 275:"Hammercurls on Cable",567:"Shoulder Press, Dumbbells",
 803:"One Arm Triceps Extensions on Cable",
 1509:"Cable Tricep Kickback",1969:"Single-arm cable pushdown",
 2669:"Bent Over Dumbbell Rows (Two Arms)"
}
API="https://wger.de/api/v2/video/?limit=250"
OUT=Path("wger-alternate-versions"); VIDEOS=OUT/"videos"
VIDEOS.mkdir(parents=True,exist_ok=True)
HEADERS={"User-Agent":"fitness-seh-galeh-research-audit/1.0"}
def get_json(url):
 req=urllib.request.Request(url,headers=HEADERS)
 with urllib.request.urlopen(req,timeout=90) as r: return json.load(r)
payload=get_json(API); all_rows=payload.get("results",[])
while payload.get("next"):
 payload=get_json(payload["next"]); all_rows.extend(payload.get("results",[]))
rows=[]; cards=[]; font=ImageFont.load_default()
for eid,name in TARGETS.items():
 versions=sorted([v for v in all_rows if v.get("exercise")==eid],key=lambda x:x.get("id",0))
 if not versions:
  rows.append({"exercise_id":eid,"exercise_name":name,"status":"no_video_records"})
  continue
 main_id=next((v.get("id") for v in versions if v.get("is_main")),None)
 for rank,v in enumerate(versions,1):
  vid=v.get("id"); url=v.get("video")
  row={"exercise_id":eid,"exercise_name":name,"version_number":rank,
       "version_count":len(versions),"video_id":vid,"is_main":v.get("is_main"),
       "selected_main_video_id":main_id,"source_url":url,
       "license_id":v.get("license"),"license_author":v.get("license_author"),
       "license_author_url":v.get("license_author_url"),
       "license_object_url":v.get("license_object_url")}
  try:
   safe="".join(c.lower() if c.isalnum() else "-" for c in name).strip("-")
   dest=VIDEOS/f"{eid}-{safe}-video-{vid}.mp4"
   req=urllib.request.Request(url,headers=HEADERS)
   with urllib.request.urlopen(req,timeout=180) as src, open(dest,"wb") as out: shutil.copyfileobj(src,out)
   probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(dest)],text=True))
   stream=next(s for s in probe["streams"] if s.get("codec_type")=="video")
   duration=float(probe["format"].get("duration",0))
   subprocess.run(["ffmpeg","-v","error","-i",str(dest),"-f","null","-"],check=True)
   frames=[]
   for j,fraction in enumerate((.08,.20,.32,.44,.56,.68,.80,.92)):
    p=OUT/f"tmp-{eid}-{vid}-{j}.jpg"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(max(.05,duration*fraction)),"-i",str(dest),
                    "-frames:v","1","-vf","scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2",str(p)],check=True)
    frames.append(Image.open(p).convert("RGB")); p.unlink(missing_ok=True)
   card=Image.new("RGB",(1000,430),"white"); d=ImageDraw.Draw(card)
   d.text((10,5),f"{eid} | {name} | video {vid} | version {rank}/{len(versions)} | {'MAIN' if v.get('is_main') else 'alternate'} | {duration:.1f}s | {stream.get('width')}x{stream.get('height')}",fill="black",font=font)
   for j,im in enumerate(frames):
    x=10+(j%4)*247; y=30+(j//4)*195
    card.paste(im,(x,y)); d.text((x,y+181),f"{int((j+1)*100/9)}%",fill="black",font=font)
   cards.append((eid,vid,card))
   row.update({"status":"full_decode_ok","duration_seconds":round(duration,3),
    "width":stream.get("width"),"height":stream.get("height"),"codec":stream.get("codec_name"),
    "pixel_format":stream.get("pix_fmt"),"fps":stream.get("r_frame_rate"),
    "file_bytes":dest.stat().st_size,"local_file":str(dest)})
  except Exception as e: row.update({"status":"download_or_decode_failed","error":str(e)[:500]})
  rows.append(row)
# One contact sheet per exercise, showing every available version side-by-side by rows.
for eid in TARGETS:
 group=[c for c in cards if c[0]==eid]
 if not group: continue
 sheet=Image.new("RGB",(1000,430*len(group)),"white")
 for i,(_,_,card) in enumerate(group): sheet.paste(card,(0,i*430))
 sheet.save(OUT/f"exercise-{eid}-versions.jpg",quality=90)
with open(OUT/"manifest.json","w",encoding="utf-8") as f: json.dump(rows,f,ensure_ascii=False,indent=2)
with open(OUT/"manifest.csv","w",newline="",encoding="utf-8-sig") as f:
 fields=sorted({k for r in rows for k in r}); w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
ok=sum(r.get("status")=="full_decode_ok" for r in rows)
alts=sum(1 for r in rows if r.get("status")=="full_decode_ok" and not r.get("is_main"))
print(f"Alternate-version review: {ok}/{len(rows)} files fully decoded; {alts} non-main alternatives; {len(TARGETS)} target exercises.")
if not ok: raise SystemExit("No versions passed full decode")
