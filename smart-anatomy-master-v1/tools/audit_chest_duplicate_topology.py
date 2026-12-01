#!/usr/bin/env python3
"""Classify exact coincident source vertices by mesh topology; diagnostic only.

No welding, deletion, filtering, or geometry mutation is performed.
"""
from __future__ import annotations
import argparse, json
from collections import defaultdict
from pathlib import Path
import numpy as np
from vtk.util.numpy_support import vtk_to_numpy
from project_muscle_meshes import load_mesh

CHEST_IDS=("FJ1447","FJ1447M","FJ1464","FJ1464M","FJ1446","FJ1446M")

def classify(points: np.ndarray, faces: np.ndarray) -> dict:
    points=np.asarray(points,dtype=np.float64)
    faces=np.asarray(faces,dtype=np.int64)
    if points.ndim!=2 or points.shape[1]!=3 or not np.isfinite(points).all():
        raise ValueError("points must be finite Nx3")
    if faces.ndim!=2 or faces.shape[1]!=3 or (faces.size and (faces.min()<0 or faces.max()>=len(points))):
        raise ValueError("faces must be valid Mx3 triangle indices")
    parent=list(range(len(points)))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        a,b=find(int(a)),find(int(b))
        if a!=b: parent[b]=a
    for tri in faces:
        union(tri[0],tri[1]); union(tri[1],tri[2])
    roots=[find(i) for i in range(len(points))]
    groups=defaultdict(list)
    for i,p in enumerate(points):
        groups[tuple(float(v) for v in p)].append(i)
    dup=[ids for ids in groups.values() if len(ids)>1]
    same=across=coface=0
    component_ids={root:min(i for i,r in enumerate(roots) if r==root) for root in set(roots)}
    duplicate_details=[]
    face_sets=[set(map(int,f)) for f in faces]
    duplicate_face_keys=defaultdict(int)
    degenerate=0
    for f in faces:
        if len(set(map(int,f)))<3: degenerate+=1
        key=tuple(sorted(tuple(float(v) for v in points[i]) for i in f))
        duplicate_face_keys[key]+=1
    duplicate_face_groups=sum(1 for n in duplicate_face_keys.values() if n>1)
    for ids in dup:
        comps=sorted({component_ids[roots[i]] for i in ids})
        if len(comps)==1: same+=1; classification="same_connected_component"
        else: across+=1; classification="multiple_connected_components"
        duplicate_details.append({"coordinate":list(groups_key) if False else [float(v) for v in points[ids[0]]],"vertex_ids":sorted(ids),"component_representatives":comps,"classification":classification})
        s=set(ids)
        if any(len(s.intersection(face))>1 for face in face_sets): coface+=1
    return {
      "vertex_count":len(points),"triangle_count":len(faces),
      "exact_duplicate_coordinate_group_count":len(dup),
      "groups_with_all_vertices_in_same_connected_component":same,
      "groups_spanning_multiple_connected_components":across,
      "groups_with_two_or_more_duplicate_ids_in_one_triangle":coface,
      "duplicate_geometric_triangle_group_count":duplicate_face_groups,
      "index_degenerate_triangle_count":degenerate,
      "largest_duplicate_group_size":max((len(x) for x in dup),default=0),
      "duplicate_groups_detail":duplicate_details,
      "interpretation":"Same-component duplicates may be seam/split-vertex topology; cross-component duplicates may be coincident independent shells. Neither is automatically an error.",
      "preservation":"source point and triangle arrays unchanged"
    }

def audit(atlas:dict,chunks_dir:Path)->dict:
    by_id={str(p.get("id")):p for p in atlas["parts"]}
    result={}
    chunk_data={}
    for mid in CHEST_IDS:
        if mid not in by_id: raise ValueError("Missing "+mid)
        part=by_id[mid]; ci=int(part["chunk"])
        if ci not in chunk_data:
            info=atlas["chunks"][ci]; name=Path(info["url"]).name
            data=(chunks_dir/name).read_bytes()
            if len(data)!=int(info["bytes"]): raise ValueError(name+": byte count mismatch")
            chunk_data[ci]=data
        mesh=load_mesh(part,chunk_data[ci])
        pts=vtk_to_numpy(mesh.GetPoints().GetData()).astype(np.float64,copy=False)
        faces=[]
        ids=__import__("vtk").vtkIdList()
        for cell in range(mesh.GetNumberOfPolys()):
            mesh.GetCellPoints(cell,ids)
            row=[ids.GetId(i) for i in range(ids.GetNumberOfIds())]
            if len(row)==3: faces.append(row)
            else:
                for k in range(1,len(row)-1): faces.append([row[0],row[k],row[k+1]])
        result[mid]=classify(pts,np.asarray(faces,dtype=np.int64))
    return {"schema_version":"1.0.0","scope":"exact duplicate-coordinate topology classification for six pectoralis meshes","meshes":result,"approval_status":"diagnostic_only_no_vertex_welding_or_anatomical_approval"}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--atlas",required=True,type=Path); p.add_argument("--chunks",required=True,type=Path); p.add_argument("--out",required=True,type=Path); a=p.parse_args()
    data=audit(json.loads(a.atlas.read_text()),a.chunks); a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps(data,indent=2))
if __name__=="__main__": main()
