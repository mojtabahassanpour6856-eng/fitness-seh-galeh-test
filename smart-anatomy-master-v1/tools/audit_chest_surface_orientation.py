#!/usr/bin/env python3
"""Non-destructive triangle-normal, winding, and edge-closure audit."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
from vtk.util.numpy_support import vtk_to_numpy
from project_muscle_meshes import load_mesh

SKIN_ID = "FJ2810"
CHEST_IDS = ("FJ1447", "FJ1447M", "FJ1464", "FJ1464M", "FJ1446", "FJ1446M")

def audit_triangles(vertices: np.ndarray, faces: np.ndarray) -> dict:
    v=np.asarray(vertices,dtype=np.float64); f=np.asarray(faces,dtype=np.int64)
    if v.ndim!=2 or v.shape[1]!=3 or not np.isfinite(v).all(): raise ValueError("vertices must be finite Nx3")
    if f.ndim!=2 or f.shape[1]!=3: raise ValueError("faces must be Mx3 triangles")
    if len(f) and (f.min()<0 or f.max()>=len(v)): raise ValueError("face index out of range")
    tri=v[f] if len(f) else np.empty((0,3,3))
    cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]) if len(f) else np.empty((0,3))
    twice_area=np.linalg.norm(cross,axis=1)
    scale=max(float(np.ptp(v,axis=0).max()) if len(v) else 0.0,1.0)
    area_eps=np.finfo(float).eps*scale*scale*32
    degenerate=twice_area<=area_eps
    normals=np.zeros_like(cross); good=~degenerate
    normals[good]=cross[good]/twice_area[good,None]
    # An undirected edge must occur twice for a closed 2-manifold. Opposite
    # directed uses indicate locally consistent winding across that edge.
    edges={}
    for fi,face in enumerate(f):
        for a,b in ((face[0],face[1]),(face[1],face[2]),(face[2],face[0])):
            key=(int(min(a,b)),int(max(a,b)))
            direction=1 if a<b else -1
            edges.setdefault(key,[]).append((fi,direction))
    boundary=sum(len(x)==1 for x in edges.values())
    nonmanifold=sum(len(x)>2 for x in edges.values())
    conflicts=sum(len(x)==2 and x[0][1]==x[1][1] for x in edges.values())
    closed=bool(len(f)>0 and edges and boundary==0 and nonmanifold==0)
    signed_volume=float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6.0) if len(f) else 0.0
    return {
      "vertex_count":int(len(v)),"triangle_count":int(len(f)),
      "degenerate_triangle_count":int(degenerate.sum()),
      "valid_face_normal_count":int(good.sum()),
      "face_normal_length_min":float(np.linalg.norm(normals[good],axis=1).min()) if good.any() else None,
      "face_normal_length_max":float(np.linalg.norm(normals[good],axis=1).max()) if good.any() else None,
      "unique_undirected_edge_count":int(len(edges)),
      "boundary_edge_count":int(boundary),"nonmanifold_edge_count":int(nonmanifold),
      "shared_edge_winding_conflict_count":int(conflicts),
      "closed_by_edge_incidence":closed,
      "consistent_local_winding":bool(conflicts==0 and len(f)>0),
      "signed_volume":signed_volume if closed and conflicts==0 and not degenerate.any() else None,
      "signed_volume_note":"Meaningful only for a closed, consistently wound, non-degenerate surface; sign depends on global winding.",
      "interpretation":"Winding/closure diagnostics only. They do not determine anatomical inside/outside, muscle-skin penetration, or triangle intersection."
    }

def mesh_arrays(mesh):
    points=vtk_to_numpy(mesh.GetPoints().GetData()).astype(np.float64,copy=False)
    faces=[]
    ids=__import__("vtk").vtkIdList()
    for i in range(mesh.GetNumberOfPolys()):
        mesh.GetCellPoints(i,ids)
        if ids.GetNumberOfIds()!=3: raise ValueError("non-triangle polygon encountered")
        faces.append([ids.GetId(j) for j in range(3)])
    return points,np.asarray(faces,dtype=np.int64).reshape((-1,3))

def run(atlas,chunks_dir):
    by_id={str(p.get("id")):p for p in atlas.get("parts",[])}
    missing=[x for x in (SKIN_ID,*CHEST_IDS) if x not in by_id]
    if missing: raise ValueError("Missing meshes: "+", ".join(missing))
    chunks={}
    for ci in sorted({int(by_id[x]["chunk"]) for x in (SKIN_ID,*CHEST_IDS)}):
        info=atlas["chunks"][ci]; filename=Path(info["url"]).name
        data=(chunks_dir/filename).read_bytes()
        if len(data)!=int(info["bytes"]): raise ValueError(f"{filename}: byte-count mismatch")
        chunks[ci]=data
    reports={}
    for mid in (SKIN_ID,*CHEST_IDS):
        part=by_id[mid]; mesh=load_mesh(part,chunks[int(part["chunk"])])
        vertices,faces=mesh_arrays(mesh)
        reports[mid]={"source_name":part.get("name",mid),"audit":audit_triangles(vertices,faces)}
    return {"schema_version":"1.0.0","scope":"non-destructive face normals, local winding, edge incidence and conditional signed volume","meshes":reports,"preservation":"No source coordinates, indices, faces or components were changed.","approval_status":"diagnostic_only_not_intersection_or_anatomical_approval"}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--atlas",required=True,type=Path); p.add_argument("--chunks",required=True,type=Path); p.add_argument("--out",required=True,type=Path); a=p.parse_args()
    result=run(json.loads(a.atlas.read_text()),a.chunks); a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(result,indent=2)+"\n"); print(json.dumps(result,indent=2))
if __name__=="__main__": main()
