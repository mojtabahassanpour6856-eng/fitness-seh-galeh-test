#!/usr/bin/env python3
"""Validate actual male integumentary surface mesh binary geometry for silhouette QA.

This is evidence generation only: it never changes the preview or approves muscles.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np


def audit(atlas: dict, chunks_dir: Path) -> dict:
    parts=[p for p in atlas.get("parts",[]) if p.get("system")=="integumentary"]
    if not parts:
        raise ValueError("No integumentary surface meshes in atlas")
    errors=[]; warnings=[]; loaded={}; chunk_report=[]
    ids=[str(p.get("id","")) for p in parts]
    if not all(ids) or len(ids)!=len(set(ids)):
        errors.append("Integumentary mesh IDs are missing or duplicated")
    indexes=sorted({int(p["chunk"]) for p in parts})
    for idx in indexes:
        try:
            info=atlas["chunks"][idx]; filename=Path(info["url"]).name
            data=(chunks_dir/filename).read_bytes()
            expected=int(info["bytes"])
            if len(data)!=expected:
                raise ValueError(f"{filename}: expected {expected} bytes, got {len(data)}")
            loaded[idx]=data
            chunk_report.append({"index":idx,"file":filename,"bytes":len(data)})
        except Exception as exc:
            errors.append(f"Chunk {idx}: {exc}")
    mesh_reports=[]; total_vertices=0; total_triangles=0
    for part in parts:
        label=f'{part.get("id","?")} / {part.get("name","?")}'
        try:
            ci=int(part["chunk"]); data=loaded[ci]
            nv,ni=int(part["vertexCount"]),int(part["indexCount"])
            po,io=int(part["positions"]),int(part["indices"])
            if nv<3 or ni<3 or ni%3: raise ValueError("invalid vertex/index count")
            if min(po,io)<0: raise ValueError("negative binary offset")
            if po+nv*12>len(data) or io+ni*4>len(data): raise ValueError("binary range exceeds chunk")
            vertices=np.frombuffer(data,dtype="<f4",count=nv*3,offset=po).reshape((-1,3))
            indices=np.frombuffer(data,dtype="<u4",count=ni,offset=io).reshape((-1,3))
            if not np.isfinite(vertices).all(): raise ValueError("non-finite vertex coordinates")
            if int(indices.max(initial=0))>=nv: raise ValueError("triangle index outside local vertex range")
            bounds=np.asarray(part["bounds"],dtype=float)
            if bounds.shape!=(2,3) or not np.isfinite(bounds).all() or np.any(bounds[0]>bounds[1]):
                raise ValueError("invalid manifest bounds")
            actual=np.vstack((vertices.min(axis=0),vertices.max(axis=0)))
            if np.any(actual[0]<bounds[0]-2e-4) or np.any(actual[1]>bounds[1]+2e-4):
                raise ValueError("vertex coordinates exceed manifest bounds")
            deg=int(np.count_nonzero((indices[:,0]==indices[:,1])|(indices[:,1]==indices[:,2])|(indices[:,0]==indices[:,2])))
            if deg: raise ValueError(f"{deg} degenerate index-triangles")
            _,counts=np.unique(np.sort(indices,axis=1),axis=0,return_counts=True)
            dup=int(np.sum(counts-1))
            if dup: warnings.append(f"{label}: {dup} duplicate index-triangles")
            tri=vertices[indices]
            area=float((np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*0.5).sum())
            mesh_reports.append({"id":str(part["id"]),"name":str(part.get("name","")),
                "vertices":nv,"triangles":ni//3,"surface_area":area,
                "bounds":actual.tolist(),"centroid":vertices.mean(axis=0).tolist(),
                "duplicate_triangles":dup})
            total_vertices+=nv; total_triangles+=ni//3
        except Exception as exc:
            errors.append(f"{label}: {exc}")
    return {"schema_version":"1.0.0","scope":"male integumentary body-surface meshes",
        "atlas_version":atlas.get("version","unknown"),"selected_meshes":len(parts),
        "checked_meshes":len(mesh_reports),"total_vertices":total_vertices,
        "total_triangles":total_triangles,"required_chunks":chunk_report,
        "meshes":mesh_reports,"warnings":warnings,"errors":errors,
        "passed":not errors and len(mesh_reports)==len(parts),
        "approval_status":"surface_geometry_integrity_only_not_anatomical_or_silhouette_approval"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--atlas",required=True,type=Path)
    p.add_argument("--chunks",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    result=audit(json.loads(a.atlas.read_text(encoding="utf-8")),a.chunks)
    rendered=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(rendered,encoding="utf-8")
    print(rendered)
    raise SystemExit(0 if result["passed"] else 1)

if __name__=="__main__": main()
