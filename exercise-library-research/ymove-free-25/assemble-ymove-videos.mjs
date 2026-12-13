import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
const root = "exercise-library-research/ymove-free-25";
const names = ["seated-machine-chest-press.mp4","cable-lateral-raise.mp4","leg-extension.mp4"];
await mkdir(path.join(root,"videos"),{recursive:true});
for (const name of names) {
  const dir=path.join(root,".source-parts");
  const parts=[];
  for(let i=1;;i++){
    const suffix=String(i).padStart(3,"0");
    try { parts.push(await readFile(path.join(dir, name+".b64."+suffix),"utf8")); }
    catch { break; }
  }
  if(!parts.length) throw new Error("Missing source parts for "+name);
  const b64=parts.join("");
  const bytes=Buffer.from(b64,"base64");
  if(bytes.subarray(4,8).toString("ascii")!=="ftyp") throw new Error("Invalid MP4 signature: "+name);
  await writeFile(path.join(root,"videos",name),bytes);
  console.log(name+": "+bytes.length+" bytes");
}
