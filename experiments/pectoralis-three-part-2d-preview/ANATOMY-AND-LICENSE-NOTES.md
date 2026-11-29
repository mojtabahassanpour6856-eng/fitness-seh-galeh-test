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

## Cross-check against the independent BodyParts3D 4.3 manifest

The public 4.3 repository's `MANIFEST.csv` contains all six FJ names and reports non-empty mesh statistics:

| FJ object | Manifest label | Faces | Vertices | Manifest FMA field |
|---|---|---:|---:|---|
| FJ1447 | Right clavicular part | 1,846 | 1,492 | FMA34687 |
| FJ1447M | Left clavicular part | 1,846 | 1,495 | FMA34687 |
| FJ1464 | Right sternocostal part | 7,114 | 5,480 | FMA10474 |
| FJ1464M | Left sternocostal part | 7,114 | 5,466 | FMA10474 |
| FJ1446 | Right abdominal part | 1,536 | 1,019 | FMA10474 |
| FJ1446M | Left abdominal part | 1,536 | 1,019 | FMA10474 |

Important metadata discrepancy: the independent 4.3 `MANIFEST.csv` column `fma_id` gives broader/different identifiers (FMA34687 and FMA10474). However, after downloading the actual six OBJ files, their own header comments were inspected and each explicitly reports the expected `Concept ID` (FMA34690/34691, FMA79979/79980, FMA45874/45875) and the corresponding English anatomical name. Thus the actual OBJ headers confirm the expected six identities; the manifest's separate FMA column remains a crosswalk discrepancy that should be documented rather than silently substituted.

The GitHub text API still returns 131-byte LFS pointers, but this limitation was bypassed using a GitHub Actions runner with Git LFS. All six actual OBJ byte streams were downloaded, parsed and SHA-256 verified against the pointer hashes.

## Exact source-file pointers located

The six expected filenames are present in the public BodyParts3D 4.3 repository. The exact LFS object sizes and SHA-256 values were first recorded from pointer files and then independently verified against the downloaded OBJ bytes:

| Object | LFS size (bytes) | LFS SHA-256 |
|---|---:|---|
| FJ1447 right clavicular | 141,116 | `8946eb62e954e216065235ed2fd434137b5a0b7d9c53663eccb429bbcec1191a` |
| FJ1447M left clavicular | 139,794 | `970a5628001bd21a0cc41dd6cb8e9f7425f79f0d2eee3d6c28bd713bcea9f8dc` |
| FJ1464 right sternocostal | 556,430 | `89f0094691e07d11ce3be57ad19dc986b83aa822b74a6a7b22fe2e3af4f8939c` |
| FJ1464M left sternocostal | 550,997 | `08ba0e1a81a15e5c4052fb2b7c8959a7a607437a885e7c32f1d4438375f0ee8c` |
| FJ1446 right abdominal | 104,638 | `df4d9d0e3a3826543dd97bcd5ed1d0c686001a22da84a97b7a236f02b289b497` |
| FJ1446M left abdominal | 103,613 | `1752fa0aa1b27099ec4ea74c5d303b11b0f3824915c76ac0441cdaf474140676` |

The repository filenames and, more importantly, the actual OBJ header comments include the expected FMA Concept IDs (34690/34691, 79979/79980, 45874/45875). The manifest's separate `fma_id` column reports broader/different concept IDs; retain this metadata discrepancy in the audit rather than treating the manifest column as the file's own Concept ID.

## Retrieval route investigation (2026-11-29)

The repository's downloader source was inspected but **not executed** in this environment. It documents a second route that avoids Git LFS: obtain the version-stamped 4.3 element manifest from the Anatomography viewer's `get-info.cgi?version=4.3&cmd=concept-objfiles-list`, obtain the FJ-to-BP lookup from `upload-all-list`, then POST batches of FJ/BP IDs to the viewer's `download.cgi` endpoint to receive ZIP archives containing OBJ files. The downloader extracts only FJ IDs present in the authoritative 4.3 manifest and validates the downloaded files with trimesh.

This is a more promising retrieval path than requesting the LFS pointer through GitHub's text API, but the endpoints are undocumented viewer endpoints and can change. No request to these endpoints, no archive download, no OBJ parsing, and no hash verification has yet occurred in this session. The six LFS SHA-256 values above remain expected values for comparison, not hashes recomputed from locally downloaded bytes.

An independent Open Anatomy Atlas project also documents a BodyParts3D 4.3 fetch pipeline, but explicitly describes its BodyParts3D source as one adult male body and says it does not contain female anatomy. Therefore this source may support the male frontal contour investigation only; it cannot substantiate the female counterpart. Do not mirror the male geometry onto the female figure and label it anatomically verified.

## What the source does and does not establish

- The six source objects are independently indexed and are not inferred by slicing one whole-muscle mesh.
- The meshes do not provide labeled attachment footprints or fiber-level segmentation.
- The anatomical pages explicitly mark specialist review as pending.
- The sternocostal part is a broad chest-facing component; attachment descriptions are orientation landmarks, not exact mesh footprints.
- The interactive 2D SVG currently in this folder is still an independent illustrative reconstruction. A separate frontal XZ projection audit has now been generated from the real source meshes, but those contours have not yet been registered into the interactive body illustration.
- No female counterpart with the same three-part mesh coverage has been verified.

## License and provenance gate

Do not treat the license of one BodyParts3D distribution as automatically applying to every version or mirror.

- The official DBCLS download notice dated 2026-11-26 says the data currently provided through its download system are CC BY 4.0; it also notes that some OBJ headers retain obsolete CC BY-SA 2.1 Japan text.
- The independently published full-resolution BodyParts3D 4.3 repository that indexes these six FJ IDs states that its meshes are CC BY-SA 2.1 Japan. Its README distinguishes the mesh-data license from the MIT license of its downloader code.
- Anatomio's current structure pages cite BodyParts3D / DBCLS and state that the displayed geometry has a separate credit and CC BY-SA 4.0. That is not enough by itself to establish the license of a different downloaded 4.3 file.
- Therefore the precise license of each intended source asset must be established from its exact download endpoint, version, file metadata and applicable DBCLS terms before copying or adapting mesh geometry. Until then, do not redistribute meshes or geometry-derived derivatives.

This experiment currently contains only independently drawn SVG paths and anatomical identifiers; it does not contain any source OBJ mesh. Keep this distinction in all future documentation and previews.

## Current implementation checks

- Six SVG selectable regions exist: two sides for each of three portions.
- Selecting one portion activates both left and right counterparts.
- FMA identifiers are shown in the detail panel.
- JavaScript parses successfully.
- Accessible button state is reflected through aria-pressed.
- The page has no backend calls and is isolated from the production app.

## Next technical gate

The six source meshes have now been obtained and integrity-verified. Next, confirm the XZ frontal orientation against the full-body coordinate reference, register the projected contours to the existing body illustration, quantify overlap between the three portions, and complete an anatomical review. Do not claim final geometric fidelity until registration and review are complete.


## Actual mesh retrieval and geometry audit (2026-11-29)

A GitHub Actions runner successfully fetched the six real OBJ files from the public BodyParts3D 4.3 Git LFS repository. The downloaded bytes were parsed and checked against both expected LFS size and SHA-256. All six passed:

| Portion | Side | Bytes | SHA-256 verified | Vertices | Faces |
|---|---|---:|---|---:|---:|
| Clavicular | Right | 141,116 | Yes | 1,492 | 1,846 |
| Clavicular | Left | 139,794 | Yes | 1,495 | 1,846 |
| Sternocostal | Right | 556,430 | Yes | 5,480 | 7,114 |
| Sternocostal | Left | 550,997 | Yes | 5,466 | 7,114 |
| Abdominal | Right | 104,638 | Yes | 1,019 | 1,536 |
| Abdominal | Left | 103,613 | Yes | 1,019 | 1,536 |

The six OBJ headers independently confirm:
- Compatibility version 4.3.
- Exact FJ file IDs and BP representation IDs.
- The six expected FMA Concept IDs and English names.
- Millimetre coordinate bounds and source-reported volumes.

The source geometry uses mirrored lateral coordinate ranges: right-side meshes have negative X coordinates and left-side meshes positive X coordinates. Z is the superior/inferior candidate axis; Y is the depth candidate axis. This makes XZ the current frontal-projection candidate, but it still needs confirmation against a full-body coordinate reference.

### Frontal projection audit

An orthographic XZ projection was generated by projecting each OBJ triangle into the XZ plane and taking the union of the projected polygons. The output shows six distinct source contours, with clavicular, sternocostal and abdominal portions visually differentiated. The left/right geometry is nearly mirrored in bounds and projected area.

- Workflow run: [pectoralis-frontal-projection](https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/actions/runs/46289064274) — completed successfully.
- Persistent SVG image preview: [pectoralis-frontal-projection.svg](https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/blob/experiment/pectoralis-three-part-2d-preview-20261129/experiments/pectoralis-three-part-2d-preview/geometry-audit/pectoralis-frontal-projection.svg).
- Machine-readable audit: [pectoralis-projection-audit.json](https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/blob/experiment/pectoralis-three-part-2d-preview-20261129/experiments/pectoralis-three-part-2d-preview/geometry-audit/pectoralis-projection-audit.json).
- Attribution and derivative license: [SOURCE-ATTRIBUTION.txt](https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/blob/experiment/pectoralis-three-part-2d-preview-20261129/experiments/pectoralis-three-part-2d-preview/geometry-audit/SOURCE-ATTRIBUTION.txt).
- Temporary audit artifact: [workflow artifact](https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/actions/runs/46288797396/artifacts/15321610004) (one-day retention; contains only SVG projection and JSON audit, not the source OBJ files).
- No raw OBJ file has been committed to the test repository.
- The projection is a geometric audit, not a finished body map: it has not been registered to the existing torso SVG, and overlap in a 2D projection does not prove that the 3D portions occupy the same tissue plane.
- Source repository declares the mesh data CC BY-SA 2.1 Japan; attribution and share-alike obligations must be preserved for any distributed derivative.

### Source limitation

This verified source set is adult male geometry only. It does not provide a verified female counterpart for the same three pectoralis portions. Female anatomy must be sourced independently; no male-to-female mirroring or relabeling is permitted.
