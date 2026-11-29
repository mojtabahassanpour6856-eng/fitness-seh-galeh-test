# Pectoralis geometry registration review

## Current verified state
- Six OBJ mesh files were received as real geometry (not Git LFS pointer stubs) and their byte counts and SHA-256 hashes were checked against the source manifest.
- The OBJ headers identify the six anatomical parts and FMA identifiers:
  - Right/left clavicular: FMA34690 / FMA34691
  - Right/left sternocostal: FMA79979 / FMA79980
  - Right/left abdominal: FMA45874 / FMA45875
- The current frontal projection is a derived visualization, not a registered body-map asset.
- No source OBJ meshes are copied into this repository.

## Registration finding
The current projection SVG places the right and left projected territories in separate horizontal regions of a wide 920 × 620 canvas. This is useful for inspecting contours, but it is not yet a final bilateral chest coordinate system. It must not be overlaid directly on the old torso illustration without an explicit transform and anatomical landmark registration.

The projection also contains small disconnected contour fragments. Any simplification or removal must be documented with a reproducible threshold and must preserve the main anatomical boundary.

## Bilateral area consistency
From the audit JSON:
- Clavicular: 4079.776 vs 4078.999 mm²
- Sternocostal: 18749.527 vs 18749.592 mm²
- Abdominal: 3875.041 vs 3875.186 mm²

These paired values show excellent left/right consistency in projected area. They do not by themselves prove correct placement, orientation, or contour correspondence.

## Next required work
1. Preserve six independently identified contours.
2. Extract the dominant contour per mesh and report any disconnected components rather than silently discarding them.
3. Determine projection orientation and coordinate convention against a full-body reference.
4. Register to chest landmarks: sternal midline, clavicular border, and costal margin.
5. Build the interactive SVG from registered contours, then verify paired selection and touch targets.

## Safety boundary
This is an experiment-only workflow. Do not modify production files, production data, or the four-view gallery until the registered male chest map is visually and anatomically approved. Female geometry remains unverified.
