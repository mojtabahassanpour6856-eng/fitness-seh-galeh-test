#!/usr/bin/env python3
"""Read-only near-coordinate audit for boundary vertices and boundary edges."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree
from project_muscle_meshes import load_mesh
from audit_chest_surface_orientation import mesh_arrays, SKIN_ID, CHEST_IDS

TOLERANCES=(1e-6,1e-5,1e-4)

def validate(vertices, edges, component_ids=None):
    v=np.asarray(vertices,dtype=np.float64); e=np.asarray(edges,dtype=np.int64)
    if v.ndim!=2 or v.shape[1]!=3 or not np.isfinite(v).all():
        raise ValueError("vertices must be finite Nx3")
    if e.ndim!=2 or e.shape[1]!=2:
        raise ValueError("boundary_edges must be Ex2")
    if len(e) and (e.min()<0 or e.max()>=len(v)):
        raise ValueError("boundary edge index out of range")
    if component_ids is not None and len(component_ids)!=len(v):
        raise ValueError("component_ids must have one value per vertex")
    return v,e

def near_match_audit(vertices, boundary_edges, component_ids=None, tolerances=TOLERANCES, example_limit=25):
    v,e=validate(vertices,boundary_edges,component_ids)
    if any((not np.isfinite(t) or t<=0) for t in tolerances):
        raise ValueError("tolerances must be finite positive values")
    ids=np.unique(e.reshape(-1)) if len(e) else np.array([],dtype=int)
    pts=v[ids]
    comp=np.asarray(component_ids) if component_ids is not None else None
    reports=[]
    if not len(ids):
        return {"boundary_vertex_count":0,"tolerance_reports":[],"interpretation":"No boundary vertices."}
    tree=cKDTree(pts)
    for tol in tolerances:
        neighborhoods=tree.query_ball_point(pts,r=float(tol))
        nearest=[]
        for i,neighbors in enumerate(neighborhoods):
            candidates=[j for j in neighbors if j!=i]
            candidates=[j for j in candidates if np.linalg.norm(pts[i]-pts[j])>0.0]
            if not candidates:
                nearest.append(None); continue
            distances=[float(np.linalg.norm(pts[i]-pts[j])) for j in candidates]
            best=min(distances)
            winners=[j for j,d in zip(candidates,distances) if abs(d-best)<=max(1e-15,tol*1e-12)]
            nearest.append((winners,best))
        # Confirm only reciprocal, unique nearest-neighbour pairs. Everything else stays ambiguous.
        confirmed=[]; ambiguous=[]; seen=set()
        ambiguous_relation_counts={"same-component":0,"cross-component":0,"unknown":0}
        ambiguous_candidate_pair_count=0
        def record_ambiguous(vertex_a, candidate_indices, distance):
            nonlocal ambiguous_candidate_pair_count
            candidate_vertices=[int(ids[j]) for j in candidate_indices]
            relations=[]
            for vertex_b in candidate_vertices:
                relation=("unknown" if comp is None else
                          ("same-component" if comp[int(vertex_a)]==comp[vertex_b] else "cross-component"))
                ambiguous_relation_counts[relation]+=1
                ambiguous_candidate_pair_count+=1
                relations.append({"vertex_b":vertex_b,"component_relation":relation})
            ambiguous.append({"vertex_a":int(vertex_a),"candidate_vertices":candidate_vertices,
                              "distance":float(distance),"candidate_relations":relations})
        for i,item in enumerate(nearest):
            if item is None: continue
            winners,d=item
            if len(winners)!=1:
                record_ambiguous(ids[i], winners, d); continue
            j=winners[0]
            if nearest[j] is None: continue
            back,back_d=nearest[j]
            if len(back)!=1 or back[0]!=i:
                if i<j: record_ambiguous(ids[i], [j], d)
                continue
            pair=tuple(sorted((int(ids[i]),int(ids[j]))))
            if pair in seen: continue
            seen.add(pair)
            cross=(comp is not None and comp[pair[0]]!=comp[pair[1]])
            confirmed.append({"vertices":list(pair),"distance":d,"component_relation":"cross-component" if cross else ("same-component" if comp is not None else "unknown")})
        # Edge pairs are derived only from confirmed endpoint pairs; check both orientations.
        endpoint_map={a:b for item in confirmed for a,b in [item["vertices"]]}
        edge_lookup=defaultdict(list)
        for a,b in e:
            edge_lookup[tuple(sorted((int(a),int(b))))].append((int(a),int(b)))
        edge_matches=[]; edge_ambiguous=[]
        for (a,b),instances in edge_lookup.items():
            ma,mb=endpoint_map.get(a),endpoint_map.get(b)
            if ma is None or mb is None: continue
            candidates=edge_lookup.get(tuple(sorted((ma,mb))),[])
            if not candidates: continue
            if len(instances)!=1 or len(candidates)!=1:
                edge_ambiguous.append({"edge_a":[a,b],"candidate_edges":[list(x) for x in candidates]})
                continue
            target=candidates[0]
            if {a,b}=={target[0],target[1]}: continue
            # One canonical report per reciprocal pair, orientation-independent.
            key=tuple(sorted((tuple(sorted((a,b))),tuple(sorted(target)))))
            if not edge_matches or key not in {x["pair_key"] for x in edge_matches}:
                edge_matches.append({"pair_key":key,"edges":[[a,b],list(target)],"orientation":"same" if (ma==target[0] and mb==target[1]) else "reversed"})
        reports.append({
          "tolerance":float(tol),"confirmed_mutual_unique_vertex_pairs":len(confirmed),
          "same_component_pairs":sum(x["component_relation"]=="same-component" for x in confirmed),
          "cross_component_pairs":sum(x["component_relation"]=="cross-component" for x in confirmed),
          "unknown_component_pairs":sum(x["component_relation"]=="unknown" for x in confirmed),
          "ambiguous_vertex_candidates":len(ambiguous),"ambiguous_candidate_pair_count":ambiguous_candidate_pair_count,"ambiguous_same_component_candidates":ambiguous_relation_counts["same-component"],"ambiguous_cross_component_candidates":ambiguous_relation_counts["cross-component"],"ambiguous_unknown_component_candidates":ambiguous_relation_counts["unknown"],"confirmed_edge_pair_candidates":len(edge_matches),
          "ambiguous_edge_candidates":len(edge_ambiguous),
          "vertex_examples":confirmed[:example_limit],"ambiguous_examples":ambiguous[:example_limit],
          "edge_examples":[{"edges":x["edges"],"orientation":x["orientation"]} for x in edge_matches[:example_limit]],
          "edge_ambiguous_examples":edge_ambiguous[:example_limit]
        })
    return {"boundary_vertex_count":len(ids),"tolerance_reports":reports,
            "interpretation":"Read-only proximity candidates only. Reciprocal unique nearest-neighbour matching is required for confirmation; ambiguous matches are excluded. Edge endpoints are checked in either orientation. Component relation is computed from original polygon shared-point connectivity, with unreferenced points retained as singleton components. Ambiguous candidates also carry same/cross/unknown component relations and are counted separately; cross-component proximity is not proof of an anatomical seam. No coordinates, indices, faces, or components are changed."}

def boundary_edges_from_faces(faces):
    counts=defaultdict(int)
    for tri in np.asarray(faces,dtype=np.int64):
        a,b,c=map(int,tri)
        for x,y in ((a,b),(b,c),(c,a)): counts[tuple(sorted((x,y)))]+=1
    return np.asarray([edge for edge,n in counts.items() if n==1],dtype=np.int64).reshape((-1,2))

def point_component_ids(vertex_count, faces):
    """Return deterministic point-connected component labels without modifying source indices."""
    f=np.asarray(faces,dtype=np.int64)
    if vertex_count < 0: raise ValueError("vertex_count must be non-negative")
    if f.ndim!=2 or f.shape[1]!=3: raise ValueError("faces must be Mx3 triangles")
    if len(f) and (f.min()<0 or f.max()>=vertex_count): raise ValueError("face index out of range")
    parent=list(range(vertex_count)); rank=[0]*vertex_count
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra==rb:return
        if rank[ra]<rank[rb]:ra,rb=rb,ra
        parent[rb]=ra
        if rank[ra]==rank[rb]:rank[ra]+=1
    for a,b,c in f:
        union(int(a),int(b)); union(int(a),int(c))
    roots=[find(i) for i in range(vertex_count)]
    first_index={}
    for point_id,root in enumerate(roots):
        if root not in first_index:first_index[root]=point_id
    ordered={root:index for index,root in enumerate(sorted(first_index,key=first_index.get))}
    return np.asarray([ordered[root] for root in roots],dtype=np.int64)


def run(atlas,chunks_dir):
    by_id={str(p.get("id")):p for p in atlas.get("parts",[])}
    ids=(SKIN_ID,*CHEST_IDS); missing=[x for x in ids if x not in by_id]
    if missing: raise ValueError("Missing meshes: "+", ".join(missing))
    chunks={}
    for ci in sorted({int(by_id[x]["chunk"]) for x in ids}):
        info=atlas["chunks"][ci]; filename=Path(info["url"]).name; data=(chunks_dir/filename).read_bytes()
        if len(data)!=int(info["bytes"]): raise ValueError(f"{filename}: byte-count mismatch")
        chunks[ci]=data
    reports={}
    for mid in ids:
        part=by_id[mid]; mesh=load_mesh(part,chunks[int(part["chunk"])])
        vertices,faces=mesh_arrays(mesh); edges=boundary_edges_from_faces(faces)
        component_ids=point_component_ids(len(vertices),faces)
        reports[mid]={"source_name":part.get("name",mid),"connected_component_count":int(len(np.unique(component_ids))),"near_matches":near_match_audit(vertices,edges,component_ids=component_ids)}
    return {"schema_version":"1.2.0","tolerances":list(TOLERANCES),"meshes":reports,
            "preservation":"Diagnostic only; no source geometry is modified."}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--atlas",required=True,type=Path)
    p.add_argument("--chunks",required=True,type=Path); p.add_argument("--out",required=True,type=Path); a=p.parse_args()
    result=run(json.loads(a.atlas.read_text()),a.chunks); a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2)+"\n"); print(json.dumps(result,indent=2))
if __name__=="__main__": main()
