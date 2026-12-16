# Centrale Markthal — Amsterdam

Editable architectural study of the Centrale Markthal, made in Blender 5.2 from the supplied photographs and the official heritage description. The main hall interior is the principal asset; the exterior provides a complete, simplified architectural shell.

## Open the asset

- `Centrale_Markthal.blend`: editable native scene, procedural materials, packed generated textures, named collections, three cameras, and daylight lighting. Open this for the richest material appearance. The active camera is the hero interior.
- `Centrale_Markthal.glb`: self-contained architecture with embedded brick PBR textures, named objects, metric UVs, and material colors. Presentation lights, cameras, and the large ground plane are excluded.
- `previews/Hero_Interior.png`, `Exterior.png`, `Gallery_Detail.png`: final native renders, each 1800 × 1160 pixels.
- `previews/GLB_Hero_Interior_Check.png`: additional render of the imported GLB using the native presentation lighting, for export QA.
- `reports/VALIDATION_SUMMARY.md`: readable results. The JSON reports contain detailed evidence.
- `Centrale_Markthal_Complete.zip`: portable package with assets, previews, scripts, textures, documentation, and verification reports.

There are **81 architectural mesh objects, 207,452 triangles, and 16 architectural materials**. The Blender scene also contains presentation objects. Repeated details are joined by assembly; the 16 roof frames and 16 short-wall braces remain individually named. Select linked geometry in Edit Mode to change one detail within a joined assembly.

## Dimensions and heritage source

The main foundation is exactly **70 × 100 metres**. Four storeys, yellow brick, the 1932–1934 construction period, and architect Nicolaas Lansdorp follow the supplied brief and [RCE monument 526739](https://monumentenregister.cultureelerfgoed.nl/monumenten/526739), consulted 13 September 2026. The record describes 16 solid-web steel roof frames, eight vertical braced supports at each short wall, three end galleries, upper window series, end clocks, and a rear landing stair. It also documents the office-window groups and wall heaters used here.

Blender uses X across the hall, Y along its length, and Z up; origin is at the centre of the footprint, floor level Z = 0. Front is negative Y, rear positive Y. These are working model labels, not a surveyed georeferencing transform. GLB uses standard glTF Y-up, with the exporter performing axis conversion.

The full architectural bounds are approximately **71.30 × 101.38 × 28.17 m**, including projecting hoists/canopies and the foundation below floor level. This does not change the nominal 70 × 100 m foundation. Presentation ground is excluded from these bounds.

## Reference coverage

All 11 supplied images were inspected, plus the two adjacent interior photographs ending `15.36.474.jpeg` and `15.36.475.jpeg` in the supplied reference folder. Original photos are not redistributed in the ZIP and are not needed to rebuild.

| Photo identifiers after `WhatsApp Image 2026-09-12 at` | What they establish visually |
| --- | --- |
| `15.36.47`, `15.36.476` | Open central floor, interior proportions, repeated glazed roof bands, distant split rear stair and galleries. |
| `15.36.472`, `15.36.473`, `15.36.478` | Yellow office walls, grouped ladder-mullion windows, loading doors, projecting ledges, heaters and utility details. |
| `15.36.474`, `15.36.479` | Roof underside, solid ribs, longitudinal members, roof bracing and elevated gallery viewpoint. |
| `15.36.475`, `15.51.2514` | Three gallery levels, masonry parapets, vertical steelwork, and exposed clock hands/markers. |
| `15.36.477`, `15.39.2711`, `15.39.2712`, `15.39.2713` | Gabled exterior silhouette, weathered brick, entrance glazing, loading elevations and projecting stair/tower volumes. |

The scene combines the architectural fabric visible across those photographs. It is not a claim to reproduce one exact historic or current restoration date.

## Modelled details

The roof has sixteen full-width, tapered solid-web steel frames, flange/stiffener/rivet details, longitudinal purlins, cross braces, opaque deck panels, and fifteen intervening glazed strips. The market floor has joined raised side aprons and shallow drainage/joint lines.

Both long office walls have sixteen groups of three eight-pane windows on two levels, smaller upper walkway openings, ventilation slots, ground-level loading doors and eight louvred heater assemblies. Glazing fits actual rectangular masonry openings. A few loading bays are open; their depth is simplified. Both ends have three galleries with parapets, coping and tube rails, eight braced vertical supports, a gable clock, and upper windows. The rear split stair has 26 treads per flight, a central landing, coping and rails. The external shell has three main entrance bays, long glazing strips, side loading doors, hoists, gutters, and four corner volumes.

## Inferred, simplified, or unseen areas

- Only the nominal footprint and documented feature counts are established dimensions. Eaves at 19.2 m, roof ridge at 27.4 m, gallery floor levels at 4.2/8.3/12.4 m, wall thicknesses, window sizes, structural sections, stair rise/run, and all small-detail dimensions are photographic estimates.
- Roof frames are evenly spaced at 6.25 m; fifteen skylight bands, each 2.84 m along the hall, are an interpretation of the visible rhythm. Individual original glazing sheets and exact truss fabrication were not surveyed.
- Brick courses use an editable staggered bond approximation. The documented Norwegian bond and every individual glazed brick are not reproduced exactly. Weathering is procedural, not a scan of the building.
- Hidden office layouts, cellars, service rooms, paternoster lifts, and enclosed corner-stair circulation are **not reconstructed**. Corner volumes provide exterior massing and glazing; their unseen interiors are simplified. They must not be treated as navigable, measured room layouts.
- The rear exterior repeats front-derived elements where it is not visible. Rear corner masses are approximate; the former tall demolished tower is omitted. The surviving corner forms are a simplified synthesis of the photos, not an exact historical reconstruction.
- The small rear landing clock is a visual motif. Clock hands are static; their time is illustrative.
- Temporary tents, furnishings, chandeliers, plants, visitors, vehicles, scaffolding, signs and surrounding buildings are omitted. The empty-hall reference guides the central floor presentation.
- Some face surfaces meet with small intentional overlaps, and joined assemblies contain separate mesh islands. This is an editable architectural visualization asset, not a single watertight print mesh or a structural/BIM certification.

## Materials and GLB portability

All materials and texture pixels are created locally by the builder. No external images, texture downloads, add-ons, API keys, or network access are required. Native brick, steel, concrete and decking use editable procedural nodes. Six generated brick maps are included under `textures/`; the maps needed for portability are embedded in the GLB.

GLB brick color, normal and packed roughness/metallic maps approximate the native procedural brick; procedural concrete/steel/decking use representative material colors and roughness. Accordingly, the GLB floor has less variation than the native floor. Glazing uses glTF transmission; appearance depends on the receiving renderer's support and environment lighting. Blender import was tested; other engines were not exercised.

The builder creates `.build_temp` and sets TEMP, TMP, Python's cached temporary path, and Blender's temporary path there. On this restricted Windows environment, Blender's image conversion still failed inside its private temporary subdirectory. The robust export therefore uses Blender's `export_image_format='NONE'` and then embeds the already-saved PNG bytes directly into aligned GLB buffer views. There are no external image URIs. Material colors remain defined even before that embedding step.

## Rebuild and validate

Requires Blender 5.2; Blender's bundled Python and NumPy are sufficient. Run `Rebuild.ps1` from PowerShell, or provide a different Blender executable using `-Blender`. Rebuilding overwrites the generated scene, GLB and previews, so make a copy before hand-editing them.

```powershell
.\Rebuild.ps1
```

Individual commands, from this package's directory:

```powershell
$blenderExe = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blenderExe --background --factory-startup --python-exit-code 1 --python scripts/build_markthal.py
& $blenderExe --background --factory-startup --python-exit-code 1 --python scripts/render_previews.py -- final
& $blenderExe --background --factory-startup --python-exit-code 1 --python scripts/validate_markthal.py -- native
& $blenderExe --background --factory-startup --python-exit-code 1 --python scripts/validate_markthal.py -- glb
& $blenderExe --background --factory-startup --python-exit-code 1 --python scripts/package_markthal.py
```

The validator opens the final `.blend` and imports the GLB in separate factory-startup processes. It checks exact named-object coverage, per-object bounds and triangle counts, materials, metric footprint, structural counts, finite geometry, UVs, and packed resources. Each native office-pane sample records its exact target, first object hit, material, and position. Stair-bay glazing is not counted as office glazing, and obstructing stair volumes are not ignored. The earlier corner-core obstruction was corrected in the geometry; the final 192 samples pass without exclusions. Validation reports are tied to the actual asset files by SHA-256 hashes.

The package script requires both validations to pass, checks those hashes against the files being packaged, verifies PNG data/CRCs and required render dimensions, and then verifies the ZIP's complete member list, CRCs, and every archived file against its source hash. This establishes the tested deliverables, not survey accuracy.
