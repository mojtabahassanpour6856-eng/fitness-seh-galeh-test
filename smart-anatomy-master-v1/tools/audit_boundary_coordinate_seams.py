#!/usr/bin/env python3
"""Non-destructive audit of exact-coordinate seams along mesh boundary edges."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from collections import defaultdict
import numpy as np
from project_muscle_meshes import load_mesh
from audit_chest_surface_orientation import mesh_arrays, SKIN_ID, CHEST_IDS

def audit_boundary_coordinate_seams(vertices, faces):
    v=np.asarray(vertices,dtype=np.float64); f=np.asarray(faces,dtype=np.int64)
    if v.ndim!=2 or v.shape[1]!=3 or not np.isfinite(v).all():
        raise ValueError("vertices must be finite Nx3")
    if f.ndim!=2 or f.shape[1]!=3:
        raise ValueError("faces must be Mx3 triangles")
    if len(f) and (f.min()<0 or f.max()>=len(v)):
        raise ValueError("face index out of range")
    incidence=defaultdict(int); parent=list(range(len(v)))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra!=rb: parent[rb]=ra
    for tri in f:
        a,b,c=map(int,tri)
        union(a,b); union(b,c)
        for x,y in ((a,b),(b,c),(c,a)):
            incidence[(min(x,y),max(x,y))]+=1
    boundary=[e for e,n in incidence.items() if n==1]
    boundary_vertices={x for e in boundary for x in e}
    coord_groups=defaultdict(list)
    for idx in boundary_vertices:
        coord_groups[tuple(float(x) for x in v[idx])].append(idx)
    duplicate_groups=[ids for ids in coord_groups.values() if len(ids)>1]
    cross_component=sum(len({find(i) for i in ids})>1 for ids in duplicate_groups)
    geometric_edges=defaultdict(list)
    for a,b in boundary:
        ca=tuple(float(x) for x in v[a]); cb=tuple(float(x) for x in v[b])
        key=tuple(sorted((ca,cb)))
        geometric_edges[key].append((a,b))
    coincident=[items for items in geometric_edges.values() if len(items)>1]
    return {
      "boundary_edge_count":len(boundary),
      "boundary_vertex_count":len(boundary_vertices),
      "boundary_exact_duplicate_coordinate_group_count":len(duplicate_groups),
      "boundary_exact_duplicate_vertex_count":sum(len(x) for x in duplicate_groups),
      "duplicate_groups_spanning_multiple_face_components":cross_component,
      "exact_coincident_boundary_edge_group_count":len(coincident),
      "boundary_edges_in_coincident_groups":sum(len(x) for x in coincident),
      "coincident_edge_groups_detail":[{"edge_instances":len(items),"vertex_pairs":[list(p) for p in items]} for items in coincident[:100]],
      "interpretation":"Exact-coordinate comparison only. Coincident coordinates/edges are diagnostic evidence, not proof that vertices should be welded. No tolerance-based matching or geometry modification is performed."
    }

def run(atlas,chunks_dir):
    by_id={str(p.get("id")):p for p in atlas.get("parts",[])}
    ids=(SKIN_ID,*CHEST_IDS)
    missing=[x for x in ids if x not in by_id]
    if missing: raise ValueError("Missing meshes: "+", ".join(missing))
    chunks={}
    for ci in sorted({int(by_id[x]["chunk"]) for x in ids}):
        info=atlas["chunks"][ci]; filename=Path(info["url"]).name
        data=(chunks_dir/filename).read_bytes()
        if len(data)!=int(info["bytes"]): raise ValueError(f"{filename}: byte-count mismatch")
        chunks[ci]=data
    reports={}
    for mid in ids:
        part=by_id[mid]; mesh=load_mesh(part,chunks[int(part["chunk"])])
        vertices,faces=mesh_arrays(mesh)
        reports[mid]={"source_name":part.get("name",mid),
                      "seams":audit_boundary_coordinate_seams(vertices,faces)}
    return {"schema_version":"1.0.0","meshes":reports,
            "preservation":"Diagnostic only. Original coordinates, indices, faces and components are unchanged."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--atlas",required=True,type=Path); p.add_argument("--chunks",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path); a=p.parse_args()
    result=run(json.loads(a.atlas.read_text()),a.chunks)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2)+"\\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
