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
