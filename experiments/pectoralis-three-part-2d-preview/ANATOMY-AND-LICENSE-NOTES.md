# Pectoralis major: three-part 2D preview notes

Status: experimental mapping only. No production files or learner data are touched.

## Verified anatomical identities

| Portion | Side | FMA | Anatomio / BodyParts3D legacy object |
|---|---|---:|---|
| Clavicular | Right | FMA34690 | FJ1447 |
| Clavicular | Left | FMA34691 | FJ1447M |
| Sternocostal | Right | FMA79979 | FJ1464 |
| Sternocostal | Left | FMA79980 | FJ1464M |
| Abdominal | Right | FMA45874 | FJ1446 |
| Abdominal | Left | FMA45875 | FJ1446M |

These are six named source objects representing three portions per side of one pectoralis major muscle. They are not six separate muscles.

## What the source does and does not establish

- The six source objects are independently indexed and are not inferred by slicing one whole-muscle mesh.
- The meshes do not provide labeled attachment footprints or fiber-level segmentation.
- The anatomical pages explicitly mark specialist review as pending.
- The sternocostal part is a broad chest-facing component; attachment descriptions are orientation landmarks, not exact mesh footprints.
- The 2D SVG currently in this folder is an independent illustrative reconstruction. Its borders are provisional and have not yet been registered against source mesh coordinates.
- No female counterpart with the same three-part mesh coverage has been verified. Do not copy the male outline onto the female figure and label it source-verified.

## License and provenance gate

There is an asset-level license discrepancy that must be resolved before redistributing source meshes or derivatives:

1. Anatomio's structure pages identify BodyParts3D as the source, state that geometry has a separate credit, and display CC BY-SA 4.0 for the model presented by Anatomio.
2. The DBCLS / LSDB Archive notice dated 2026-11-26 says the BodyParts3D data currently provided through its download system are CC BY 4.0, while older OBJ headers may still say CC BY-SA 2.1 Japan.
3. Z-Anatomy materials are separately described as CC BY-SA 4.0.

Until the exact six mesh files and their provenance chain are inspected, this experiment does not copy or redistribute any mesh. It uses anatomical identifiers and source references only. Before any geometry-derived adaptation is published, record the exact source file, source revision, license that applies to that file, attribution, and modification notice.

## Current implementation checks

- Six SVG selectable regions exist: two sides for each of three portions.
- Selecting one portion activates both left and right counterparts.
- FMA identifiers are shown in the detail panel.
- JavaScript parses successfully.
- Accessible button state is reflected through aria-pressed.
- The page has no backend calls and is isolated from the production app.

## Next technical gate

Obtain the exact six source meshes and their provenance records; inspect orientation and coordinate systems; project the surfaces into a consistent frontal 2D reference; compare the projected contours with the hand-drawn SVG; then manually review the 2D boundaries. Do not claim geometric fidelity until this comparison is complete.
