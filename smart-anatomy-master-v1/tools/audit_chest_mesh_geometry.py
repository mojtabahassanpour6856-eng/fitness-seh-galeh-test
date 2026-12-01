#!/usr/bin/env python3
"""Source-binary topology and bilateral metrics for the six pectoralis-major candidates.

This is evidence generation only. It never approves anatomy or edits preview assets.
Requires Python 3 and NumPy.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np

TARGETS = {
    "pectoralis_major_clavicular": ("FJ1447", "FJ1447M"),
    "pectoralis_major_sternocostal": ("FJ1464", "FJ1464M"),
    "pectoralis_major_abdominal": ("FJ1446", "FJ1446M"),
}

def load_arrays(part, chunks_dir: Path, atlas: dict):
    chunk_index = int(part["chunk"])
    chunk_name = Path(atlas["chunks"][chunk_index]["url"]).name
    data = (chunks_dir / chunk_name).read_bytes()
    if len(data) != int(atlas["chunks"][chunk_index]["bytes"]):
        raise ValueError(f"{chunk_name}: byte count mismatch")
    nv, ni = int(part["vertexCount"]), int(part["indexCount"])
    vertices = np.frombuffer(data, dtype="<f4", count=nv*3,
                             offset=int(part["positions"])).reshape((-1,3)).astype(np.float64)
    indices = np.frombuffer(data, dtype="<u4", count=ni,
                             offset=int(part["indices"])).reshape((-1,3)).astype(np.int64)
    if not np.isfinite(vertices).all() or int(indices.max(initial=0)) >= nv:
        raise ValueError(f"{part['id']}: invalid coordinates or index")
    return vertices, indices

def analyze_mesh(part, vertices, faces):
    # Union-find over vertices connected by triangle edges.
    parent = np.arange(len(vertices), dtype=np.int64)
    rank = np.zeros(len(vertices), dtype=np.uint8)
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return int(x)
    def union(a,b):
        ra, rb = find(int(a)), find(int(b))
        if ra == rb: return
        if rank[ra] < rank[rb]: ra,rb=rb,ra
        parent[rb]=ra
        if rank[ra] == rank[rb]: rank[ra]+=1
    for tri in faces:
        union(tri[0],tri[1]); union(tri[1],tri[2]); union(tri[2],tri[0])
    used = np.unique(faces)
    roots, counts = np.unique(np.array([find(v) for v in used]), return_counts=True)
    # Retain every component's spatial footprint and area for fragment review.
    face_indices_by_root = {}
    for face_index, tri in enumerate(faces):
        root=find(int(tri[0]))
        face_indices_by_root.setdefault(root, []).append(face_index)
    tri_pts = vertices[faces]
    cross = np.cross(tri_pts[:,1]-tri_pts[:,0], tri_pts[:,2]-tri_pts[:,0])
    face_areas = np.linalg.norm(cross,axis=1)*0.5
    component_details = []
    for i, root in enumerate(roots):
        face_ids = np.asarray(face_indices_by_root.get(int(root), []), dtype=np.int64)
        if not len(face_ids):
            continue
        component_faces = faces[face_ids]
        component_vertex_ids = np.unique(component_faces)
        component_vertices = vertices[component_vertex_ids]
        component_details.append({
            "vertices":int(len(component_vertex_ids)),
            "triangles":int(len(face_ids)),
            "surface_area":float(face_areas[face_ids].sum()),
            "bounds":np.vstack((component_vertices.min(axis=0),component_vertices.max(axis=0))).tolist(),
            "centroid":component_vertices.mean(axis=0).tolist()
        })
    component_details.sort(key=lambda x:(-x["triangles"],-x["vertices"]))
    area = float(face_areas.sum())
    bounds = np.vstack((vertices.min(axis=0),vertices.max(axis=0)))
    return {
        "mesh_id":str(part["id"]), "concept_id":str(part.get("conceptId","")),
        "source_name":str(part.get("name","")), "vertices":int(len(vertices)),
        "triangles":int(len(faces)), "connected_components":len(component_details),
        "component_sizes":component_details[:20], "component_details":component_details,
        "surface_area":area, "bounds":bounds.tolist(),
        "centroid":vertices.mean(axis=0).tolist(),
        "status":"measured_not_anatomically_approved"
    }

def audit(atlas: dict, chunks_dir: Path):
    by_id={str(p.get("id")):p for p in atlas["parts"]}
    frame=[p for p in atlas["parts"] if p.get("system")=="integumentary"]
    if not frame: raise ValueError("No integumentary framing metadata")
    x_mid=float((min(p["bounds"][0][0] for p in frame)+max(p["bounds"][1][0] for p in frame))/2)
    meshes={}
    for group, pair in TARGETS.items():
        for mesh_id in pair:
            if mesh_id not in by_id: raise ValueError(f"Missing target mesh {mesh_id}")
            part=by_id[mesh_id]
            vertices,faces=load_arrays(part,chunks_dir,atlas)
            meshes[mesh_id]=analyze_mesh(part,vertices,faces)
    pair_reports={}
    for group,(right_id,left_id) in TARGETS.items():
        r,l=meshes[right_id],meshes[left_id]
        rb=np.asarray(r["bounds"]); lb=np.asarray(l["bounds"])
        reflected=np.array([[2*x_mid-rb[1,0],rb[0,1],rb[0,2]],
                            [2*x_mid-rb[0,0],rb[1,1],rb[1,2]]])
        delta=np.abs(reflected-lb)
        ra,la=r["surface_area"],l["surface_area"]
        pair_reports[group]={
            "right_mesh":right_id,"left_mesh":left_id,
            "reflected_bounds_absolute_delta":delta.tolist(),
            "max_reflected_bound_delta":float(delta.max()),
            "surface_area_ratio_right_over_left":float(ra/la) if la else None,
            "vertex_count_ratio_right_over_left":float(r["vertices"]/l["vertices"]) if l["vertices"] else None,
            "component_count_right_left":[r["connected_components"],l["connected_components"]],
            "note":"Bounding-box, area and topology comparison only; not a contour correspondence or anatomical validation."
        }
    return {
        "schema_version":"1.0.0","scope":"six pectoralis-major subdivision candidates",
        "source_atlas_version":atlas.get("version","unknown"),
        "body_midline_x":x_mid,"meshes":meshes,"bilateral_comparisons":pair_reports,
        "approval_status":"all_candidate_only_no_coloring_or_exercise_linking",
        "limitations":[
            "Connected components are computed from triangle vertex connectivity.",
            "Surface area and reflected bounds do not prove anatomical correctness.",
            "No mesh is approved; contour correspondence, silhouette fit, overlap and mobile hit-target review remain open."
        ]
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--atlas",required=True,type=Path); p.add_argument("--chunks",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path); a=p.parse_args()
    result=audit(json.loads(a.atlas.read_text(encoding="utf-8")),a.chunks)
    rendered=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(rendered,encoding="utf-8")
    print(rendered)

if __name__=="__main__": main()
