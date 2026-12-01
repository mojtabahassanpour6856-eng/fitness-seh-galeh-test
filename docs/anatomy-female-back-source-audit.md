# Female posterior muscle source audit — 2026-12-01

## Finding

A usable female-reference fitting source has been identified in the Journal of Biohacking Human Body Atlas.

- Female reference body: Visible Human Female / HuBMAP Human Reference Atlas.
- Added muscle geometry: BodyParts3D 4.0, fitted to the female reference body with a landmark-based spline.
- Female fitted muscle pack: `body/bp3d-muscles.glb`, 348 parts, 718,420 triangles, SHA-256 prefix `2d975a71bdc1`.
- The source reports 0.0% of the fitted female muscle-pack surface outside the female skin.
- Its method states that soft parts follow the spline and are kept under the skin; fitted parts are approximations of anatomical placement, not scans of the female subject.

## Trapezius source identities

The back-region source identifies these BodyParts3D structures:

| Functional section | Right | Left | FMA |
|---|---|---|---|
| Ascending / superior | FJ1520 | FJ1520M | FMA33581 / FMA33583 |
| Transverse / middle | FJ1554 | FJ1554M | FMA33584 / FMA33585 |
| Descending / inferior | FJ1521 | FJ1521M | FMA33586 / FMA33587 |

Important: anatomical terminology in the source is ascending, transverse and descending. The app may display these as lower, middle and upper trapezius respectively, after checking the orientation and attachment regions.

## Integration decision

This is **not** a separately segmented female-specific muscle scan. It is BodyParts3D muscle geometry fitted to a female reference body. It is acceptable as a documented female-reference fit for a training visualization if that provenance is retained and the resulting projection is visually checked against the female posterior silhouette.

Do not reuse the existing male SVG coordinates as female coordinates. The next extraction stage must obtain the female-fitted mesh transforms/vertices from the female `bp3d-muscles.glb`, isolate the six FJ structures, validate side and bounds, then project them into the existing female-back SVG coordinate frame.

## Validation gates before integration

1. Confirm all six source IDs exist in the female fitted GLB.
2. Confirm right/left by anatomical position, not filename alone.
3. Confirm superior / middle / inferior region using attachments and spatial position.
4. Check each projected path stays within the female back silhouette and does not spill into deltoid, neck or latissimus regions.
5. Confirm the six paths are independently selectable while left/right counterpart selection remains synchronized.
6. Retain the source attribution and fitting caveat in project documentation.

## Sources

- Journal of Biohacking, Human body atlas, sections “How these bodies were built”, “Female reference body”, “Fit of the added parts”, and “Sources and credits”: https://journalofbiohacking.com/explorers/human-body-atlas/
- Anatomio back regional study, BodyParts3D IDs and trapezius naming: https://anatomio.org/en/human/trunk/back/
- BodyParts3D 4.0 attribution and license information: https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html

License note: the atlas identifies BodyParts3D 4.0 as CC BY 4.0 and requests attribution. Preserve attribution and note modifications if these fitted meshes are redistributed.


## Current application inventory — 2026-12-02

A direct parse of `smart-anatomy-master-v1/index.html` on this branch confirms:

- `male-back`: six independent trapezius regions already exist, with source IDs FJ1520/FJ1520M, FJ1554/FJ1554M and FJ1521/FJ1521M, grouped as lower/middle/upper.
- `female-back`: still contains four legacy trapezius paths, all with group `TRAPEZIUS` and side `CENTER`; none has a `sourceId`. They are not yet six independently selectable regions.
- Therefore female selection must not be relabelled as six heads until the female fitted GLB meshes are extracted and mapped. The male implementation remains unchanged.

The atlas page documents the female fitted muscle file as 348 parts / 718,420 triangles and reports 0.0% of its fitted muscle surface outside the female skin. It explicitly describes BodyParts3D geometry as fitted to a female reference body, not a female-specific scan. This distinction must remain in attribution and review.

**Current gate:** the source file's public page lists its relative asset name and checksum prefix but does not expose a directly retrievable asset URL in the parsed page text. No guessed URL or synthetic SVG geometry has been added. Next engineering action is to resolve the actual asset URL from the atlas viewer's script/config, download and verify SHA-256, then extract the six source IDs and project them against the existing female-back SVG coordinate frame.


## Female back-set confirmation — 2026-12-02

The atlas structure index explicitly lists **Muscles of the back** as BodyParts3D fitted geometry, with **50 parts in the female reference body** and 50 in the male reference body. Its fitting notes specify a landmark-based spline, with soft parts following the spline and constrained under the skin. Female fitting uses 88 skin landmarks plus 115 bone/organ landmarks and 42 arm landmarks; mean landmark residual is 0.19 mm (maximum 2.55 mm). The author explicitly warns this is a fitted approximation, not a scan of that individual.

The atlas also documents the female `body/bp3d-muscles.glb` package (8.9 MB; 348 parts; 718,420 triangles; SHA-256 prefix `2d975a71bdc1`) and reports 0.0% of the fitted muscle surface outside the female skin. This validates that a relevant female-fitted back-muscle source exists; it does **not** yet prove that each of the six male trapezius source IDs is present under the same IDs in the female file.

### Extraction status

The page's accessible text exposes the relative asset path and checksum but not the asset's absolute download URL or viewer script/config URL. Direct network access from the working container is unavailable, and no authenticated binary download path has been identified through the repository connector. Accordingly, the six female mesh IDs remain unverified and no geometry was fabricated or committed. Next step remains resolving the viewer's asset base URL (or obtaining the GLB through a direct user-provided download) before extraction and SVG projection.

### Relevant source passages

- Atlas structure index: “Muscles of the back”, female BodyParts3D fitted, 50 parts.
- Female file inventory: `body/bp3d-muscles.glb`, 8.9 MB, 348 parts, 718,420 triangles, SHA prefix above.
- Fit report: female `bp3d-muscles`, 348 parts, 0.0% outside skin.
- Source and fit notes: BodyParts3D 4.0, CC BY 4.0 per the atlas licensing note; geometry is fitted to the female reference body, not a female-specific scan.


## Independent BodyParts3D identifier cross-check — 2026-12-02

A second public index of the BodyParts3D source identifiers independently confirms the six trapezius source objects and their functional mapping:

| App region | BodyParts3D portion | Right source | Left source | FMA |
|---|---|---|---|---|
| Upper trapezius | Descending part | FJ1521 | FJ1521M | FMA33586 / FMA33587 |
| Middle trapezius | Transverse part | FJ1554 | FJ1554M | FMA33584 / FMA33585 |
| Lower trapezius | Ascending part | FJ1520 | FJ1520M | FMA33581 / FMA33583 |

This cross-check confirms the source-ID semantics and the mapping used by the existing male-back implementation. It does **not** prove that the female fitted GLB contains these same six objects, nor does it provide female-fitted vertex coordinates. The independent BodyParts3D OBJ files are original source geometry and must not be substituted for the female-fitted atlas meshes without an explicit registration/fitting step.

The current female-back visual implementation therefore remains unchanged. The extraction gate still requires the actual female fitted GLB (or its exact asset URL), checksum verification, node-name inspection, and coordinate/bounds validation before SVG projection.

Cross-check references:
- BodyParts3D 4.0 source catalog: https://github.com/leosalim/body3d/blob/3d84bd389d91508e8c91a72283bbb1d761354eb8/docs/catalog.md
- Independent FMA/FJ mapping table: https://github.com/ahmedmootx-sys/maganis-app/blob/6bcc832d84ce8c2dd743dcae331fcefce9bdbcd2/docs/atlas-name-check.md
- BodyParts3D transverse-part index: https://anatomio.org/en/human/male/trunk/structures/left-trapezius-transverse-part/


## Independent mesh-catalog corroboration — 2026-12-02

A second independent BodyParts3D-based anatomy catalogue (Soma / CypherAli) explicitly groups the six trapezius mesh names as one three-part trapezius structure:

- FJ1520 + FJ1520M — ascending part (right / left)
- FJ1554 + FJ1554M — transverse part (right / left)
- FJ1521 + FJ1521M — descending part (right / left)

The catalogue's back-scene metadata lists these exact six mesh names together under “Trapezius (three parts)”. This independently corroborates the source-ID family and the three-part grouping; it does **not** establish that the female-fitted Journal of Biohacking GLB contains those same IDs or that its vertices can be projected directly into our female SVG.

### Current decision

No SVG path, coordinates, source-side metadata or selection behavior was changed in this step. The active four-view preview remains visually unchanged. The next valid integration gate is still binary inspection of the female fitted GLB (or an equivalent verifiable female-fitted mesh manifest) and spatial validation of all six parts. Do not use the Soma scene's geometry or coordinate bounds as female-fit geometry.

Independent catalogue reference: https://github.com/CypherAli/Soma_App/blob/main/assets/offline/scenes/vung-lung.soma


## Female trapezius provisional UI implementation — 2026-12-02

The active preview now exposes three separately selectable female-back groups, each with right/left paths:

- Upper: 2 paths, reference identities FJ1521 / FJ1521M.
- Middle: 2 paths, reference identities FJ1554 / FJ1554M.
- Lower: 2 paths, reference identities FJ1520 / FJ1520M.

### Important provenance correction

These are **not extracted female GLB meshes**. The current four legacy female-back SVG paths were retained. The first pair is used for the upper region; the larger second pair is split into middle and lower selectable bands using SVG clipping. The referencePartId values document the intended anatomical identity only. The data-source-id values explicitly identify the legacy SVG paths and derived regions, so the preview does not falsely claim that the female fitted BodyParts3D geometry has been downloaded or integrated.

This is a provisional interaction/visual segmentation, not final anatomical geometry. The clip boundaries are based on the existing SVG coordinate frame and still require visual review against a trustworthy female-fitted reference before being treated as anatomically exact.

### Functional mapping check

Static inspection of the active HTML confirms exact group-name agreement between the female trapezius labels and the exercise catalog:

- Upper trapezius → dumbbell shrug (primary).
- Middle trapezius → face pull (primary) and cable row (primary).
- Lower trapezius → face pull (secondary) and incline Y-raise (primary).

The movement bank filters exercises against selected muscle names. Both left and right paths share the same logical muscle name and view key, so selecting either side applies the same role to the paired side. This confirms the code path, not a live touch-device/browser acceptance test.

### Static validation snapshot

- Female-back group counts: upper 2, middle 2, lower 2.
- Reference part IDs present: all six intended FJ identifiers.
- Legacy unsplit TRAPEZIUS group entries: 0.
- Shared left/right selection key: present.
- Exercise-bank selected-muscle filter: present.
- No production repository or student records were touched.

### Remaining gates

1. Visually inspect the female-back clipping at mobile and desktop sizes; adjust band boundaries if they cut across the neck, scapular or latissimus borders.
2. Test tapping upper, middle and lower on both sides and confirm the paired side and correct exercise shortlist.
3. Replace provisional clips with projected female-fitted GLB geometry only after the actual atlas asset is obtained and checksum/node/spatial checks pass.
