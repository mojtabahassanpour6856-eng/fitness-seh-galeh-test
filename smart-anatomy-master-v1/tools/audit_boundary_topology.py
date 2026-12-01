#!/usr/bin/env python3
"""Non-destructive classification of mesh boundary-edge graph components."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from collections import Counter, defaultdict, deque
import numpy as np
from vtk.util.numpy_support import vtk_to_numpy
from project_muscle_meshes import load_mesh
from audit_chest_surface_orientation import mesh_arrays, SKIN_ID, CHEST_IDS

def boundary_graph_audit(vertices: np.ndarray, faces: np.ndarray) -> dict:
    v=np.asarray(vertices,dtype=np.float64); f=np.asarray(faces,dtype=np.int64)
    if v.ndim!=2 or v.shape[1]!=3 or not np.isfinite(v).all(): raise ValueError("vertices must be finite Nx3")
    if f.ndim!=2 or f.shape[1]!=3: raise ValueError("faces must be Mx3 triangles")
    if len(f) and (f.min()<0 or f.max()>=len(v)): raise ValueError("face index out of range")
    incidence=defaultdict(int)
    for face in f:
        for a,b in ((face[0],face[1]),(face[1],face[2]),(face[2],face[0])):
            incidence[(int(min(a,b)),int(max(a,b)))]+=1
    boundary=[e for e,n in incidence.items() if n==1]
    graph=defaultdict(set)
    for a,b in boundary:
        graph[a].add(b); graph[b].add(a)
    seen=set(); components=[]
    for root in graph:
        if root in seen: continue
        q=[root]; seen.add(root); nodes=[]
        while q:
            u=q.pop(); nodes.append(u)
            for w in graph[u]:
                if w not in seen: seen.add(w); q.append(w)
        degrees=[len(graph[u]) for u in nodes]
        hist=Counter(degrees)
        edge_count=sum(degrees)//2
        if all(d==2 for d in degrees): kind="closed_loop"
        elif hist[1]==2 and all(d in (1,2) for d in degrees): kind="open_chain"
        else: kind="branched_or_non_simple"
        pts=v[nodes]
        components.append({"vertex_count":len(nodes),"edge_count":edge_count,
          "degree_1_vertices":hist[1],"degree_2_vertices":hist[2],
          "degree_3plus_vertices":sum(n for d,n in hist.items() if d>=3),
          "kind":kind,
          "bounds_min":pts.min(axis=0).tolist(),"bounds_max":pts.max(axis=0).tolist(),
          "centroid":pts.mean(axis=0).tolist()})
    components.sort(key=lambda x:(-x["edge_count"],x["kind"]))
    return {"boundary_edge_count":len(boundary),"boundary_graph_vertex_count":len(graph),
      "boundary_component_count":len(components),
      "closed_loop_component_count":sum(x["kind"]=="closed_loop" for x in components),
      "open_chain_component_count":sum(x["kind"]=="open_chain" for x in components),
      "branched_component_count":sum(x["kind"]=="branched_or_non_simple" for x in components),
      "components":components,
      "interpretation":"Classifies the graph formed by index-based boundary edges only. It does not weld duplicate coordinates, prove surface closure, infer anatomical orientation, or modify source geometry."}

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
        reports[mid]={"source_name":part.get("name",mid),"boundary":boundary_graph_audit(vertices,faces)}
    return {"schema_version":"1.0.0","meshes":reports,
      "preservation":"Diagnostic only. No source coordinates, indices, faces or components were changed."}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--atlas",required=True,type=Path); p.add_argument("--chunks",required=True,type=Path); p.add_argument("--out",required=True,type=Path); a=p.parse_args()
    result=run(json.loads(a.atlas.read_text()),a.chunks); a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(result,indent=2)+"\n"); print(json.dumps(result,indent=2))
if __name__=="__main__": main()
