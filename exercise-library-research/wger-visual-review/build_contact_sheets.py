#!/usr/bin/env python3
"""Read-only visual triage for the 63 wger exercise IDs not included in the first 30."""
import csv, json, subprocess, tempfile, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TARGETS = [[12,"Seated Hip Adduction"],[46,"Barbell Lunges Standing"],[73,"Bench Press"],[75,"Benchpress Dumbbells"],[81,"Bent Over Dumbbell Rows (Single Arm)"],[82,"Bent-over Lateral Raises"],[83,"Bent Over Rowing"],[91,"Biceps Curls With Barbell"],[92,"Biceps Curls With Dumbbell"],[95,"Biceps Curl With Cable"],[184,"Deadlifts"],[194,"Dips"],[205,"Dumbbell Lunges Standing"],[211,"Dumbbell Triceps Extension"],[222,"Facepull"],[238,"Fly With Dumbbells"],[245,"Skullcrusher Dumbbells"],[246,"Skullcrusher SZ-bar"],[256,"Front Raises"],[272,"Hammer Curls"],[275,"Hammercurls on Cable"],[294,"Hip Thrust"],[341,"Squats on Multipress"],[348,"Lateral Raises"],[349,"Lateral Rows on Cable, One Armed"],[355,"Lat Pull Down (Straight Back)"],[365,"Leg Curls (laying)"],[366,"Leg Curls (sitting)"],[371,"Leg Press"],[374,"Leg Presses (wide)"],[375,"Leg Press on Hackenschmidt Machine"],[379,"Leverage Machine Chest Press"],[465,"Preacher Curls"],[477,"Pull Ups on Machine"],[512,"Rowing seated, narrow grip"],[538,"Incline Bench Press - Barbell"],[566,"Shoulder Press, Barbell"],[567,"Shoulder Press, Dumbbells"],[570,"Shoulder Shrug"],[572,"Shrugs, Dumbbells"],[575,"Shrugs on Multipress"],[590,"Sitting Calf Raises"],[615,"Squats"],[622,"Standing Calf Raises"],[655,"Tricep Dumbbell Kickback"],[659,"Triceps Extensions on Cable"],[660,"Triceps Extensions on Cable With Bar"],[687,"Overhead Press"],[693,"Upright Row, SZ-bar"],[803,"One Arm Triceps Extensions on Cable"],[1192,"Alternating Biceps Curls With Dumbbell"],[1270,"Low Pulley Cable Fly"],[1414,"Hack Squats"],[1480,"Lying Triceps Extensions"],[1509,"Cable Tricep Kickback"],[1725,"Seated Row (Machine)"],[1747,"Smith machine squat"],[1773,"Legend Incline Bench Press"],[1900,"Tricep Rope Pushdowns"],[1922,"Seated Cable chest fly"],[1928,"Seated V-Grip Row"],[1969,"Single-arm cable pushdown"],[2669,"Bent Over Dumbbell Rows (Two Arms)"]]
API = "https://wger.de/api/v2/video/?limit=250"
OUT = Path("wger-63-visual-review")
OUT.mkdir(exist_ok=True)
def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"fitness-seh-galeh-research-audit/1.0"})
    with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)

payload=fetch(API); records=payload.get("results",[])
while payload.get("next"):
    payload=fetch(payload["next"]); records.extend(payload.get("results",[]))

font=ImageFont.load_default(); manifest=[]; cards=[]
with tempfile.TemporaryDirectory() as td:
    for eid,title in TARGETS:
        matches=[r for r in records if r.get("exercise")==eid]
        if not matches:
            manifest.append({"exercise_id":eid,"exercise_name":title,"status":"not_found"}); continue
        mains=[r for r in matches if r.get("is_main")]
        chosen=(mains or matches)[0]
        item={"exercise_id":eid,"exercise_name":title,"video_id":chosen.get("id"),
              "video_url":chosen.get("video"),"is_main":chosen.get("is_main"),
              "license_id":chosen.get("license"),"license_author":chosen.get("license_author"),
              "other_video_count":len(matches)-1,"status":"pending"}
        try:
            local=Path(td)/f"{eid}.mp4"
            req=urllib.request.Request(item["video_url"],headers={"User-Agent":"fitness-seh-galeh-research-audit/1.0"})
            with urllib.request.urlopen(req,timeout=120) as r, open(local,"wb") as f:
                while True:
                    chunk=r.read(1024*1024)
                    if not chunk: break
                    f.write(chunk)
            probe=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(local)],text=True).strip()
            duration=float(probe); frames=[]
            for i,fraction in enumerate((0.18,0.50,0.82)):
                out=Path(td)/f"{eid}_{i}.jpg"; stamp=max(0.05,duration*fraction)
                subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(stamp),"-i",str(local),"-frames:v","1","-vf","scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2",str(out)],check=True)
                frames.append(Image.open(out).convert("RGB"))
            card=Image.new("RGB",(1000,245),"white"); draw=ImageDraw.Draw(card)
            draw.text((12,8),f"{eid} | {title}"[:130],fill="black",font=font)
            for i,frame in enumerate(frames):
                card.paste(frame,(12+i*330,35)); draw.text((12+i*330,218),("18%","50%","82%")[i],fill="black",font=font)
            cards.append((eid,card)); item.update({"status":"frames_extracted","duration_seconds":round(duration,2),"file_bytes":local.stat().st_size})
        except Exception as exc:
            item.update({"status":"download_or_decode_failed","error":str(exc)[:300]})
        manifest.append(item)

for start in range(0,len(cards),6):
    group=cards[start:start+6]; sheet=Image.new("RGB",(1000,245*len(group)),"white")
    for i,(_,card) in enumerate(group): sheet.paste(card,(0,i*245))
    sheet.save(OUT/f"wger-63-contact-sheet-{start//6+1:02d}.jpg",quality=88)
with open(OUT/"manifest.json","w",encoding="utf-8") as f: json.dump(manifest,f,ensure_ascii=False,indent=2)
with open(OUT/"manifest.csv","w",newline="",encoding="utf-8-sig") as f:
    fields=sorted({k for row in manifest for k in row}); w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(manifest)
ok=sum(x.get("status")=="frames_extracted" for x in manifest)
print(f"Selected {len(TARGETS)} remaining exercise IDs; extracted {ok}; sheets {len(cards)//6+(1 if len(cards)%6 else 0)}")
if ok==0: raise SystemExit("No videos could be sampled")
