# MONSTER World Map Art Pilot V1 — Production Brief

**Status:** PROPOSED — production brief for the first visual/technical pilot  
**Parent specification:** `docs/art-direction/world-map-asset-production-v1.0.md`  
**Prompt template:** `prompts/environments/world-map-asset-template-v1.md`  
**Visual authority:** Art Bible, VIS-017, and natural-environment chapters 5.25, 5.29, 5.30, 5.31  
**Target engine:** Godot 4.7.2 .NET/Mono; actual integration remains a later validation step  
**Pilot type:** synthetic art-and-rendering test patch; not canonical world geography

---

## 1. Purpose

Prove that MONSTER can produce a small set of coherent, reusable, high-definition 2D top-down environment assets and assemble them into one readable map patch.

The pilot is deliberately limited to four natural-environment families:

1. Ground surface
2. Forest and vegetation
3. Hills / mountain and exposed rock
4. River and riverbank

The pilot is not intended to create a complete biome, a canonical world region, a final map, or a simulation feature. It tests the asset production chain and the visual result at the map's intended zoom levels.

## 2. Confirmed visual constraints

- Strict 2D vertical top-down view: camera perpendicular to the ground.
- High-definition 2D asset-production route, consistent with grounded fantasy realism and refined map-illustration quality.
- No isometric projection, oblique camera, perspective, visible horizon, 2.5D, or 3D diorama.
- Ordinary natural areas remain restrained and believable; no arbitrary magical glow or decorative fantasy effects.
- Natural forms must follow the relevant confirmed ecology and terrain principles.
- Map readability and clear large-scale shapes take priority over excessive micro-detail.
- Rendered assets must not invent simulation facts. The visual layer displays geography and state supplied by the game.

**Conflict resolution:** VIS-017 is authoritative for world-map tasks. Any older wording in the global style prompt that describes a 3D miniature-diorama presentation is superseded for this task and must not be copied into map-generation prompts. The intended result is a refined 2D map illustration, not a 3D scene viewed from above.

## 3. Synthetic test-patch composition

Create one small, self-contained test composition containing:

- A continuous grassland ground area as the base.
- An irregular forest edge with dense and sparse clusters, gaps, and a gradual transition into open ground.
- A low hill / rocky ridge region with exposed rock and a natural transition toward lower ground.
- One curved river segment with a visible bank transition and a small amount of riverside vegetation.

This composition is a **layout fixture for testing assets only**. Its relative placement is not a world-map proposal, geographic canon, biome definition, or hydrology decision. Do not assign it a real place name, history, settlement, ownership, resource deposit, or simulation state.

No village, road network, farmland, political boundary, characters, animals, labels, or UI are required in this first pilot. They can be added in a later pilot after the natural environment asset chain works.

## 4. Asset work packages

### MAP-PILOT-01 — Ground surface

**Goal:** establish the base surface that supports the other environment layers.

Required candidates:
- One grassland surface patch or tile.
- One soil / exposed-earth variation.
- Optional sparse rock or gravel variation only if it can be visually distinguished without introducing a new biome claim.

Requirements:
- Test both seamless tiling and controlled non-repeating patch use; do not assume every output is tileable.
- Avoid distinctive objects, trees, stones, flowers, or shadows baked into a generic repeatable ground tile.
- Preserve natural, restrained color variation; no obvious grid or repeated brush pattern.
- The surface must remain legible when reduced to region-scale display.

### MAP-PILOT-02 — Forest and vegetation

**Goal:** validate top-down vegetation assets and natural cluster composition.

Required candidates:
- A small set of distinct top-down tree-canopy silhouettes.
- A small set of shrub / low-vegetation forms.
- One forest-cluster composition with dense areas, gaps, irregular outer edges, and a readable transition to open ground.

Requirements:
- Strict top-down canopy view; no side-view trunks or 3/4-view tree illustrations.
- Use true alpha for isolated sprites where supported and needed.
- Avoid identical tree spacing, identical canopy sizes, circular clumps, and obvious copy-paste repetition.
- Forest density and edge structure should follow chapter 5.31; this pilot does not define real species or a regional plant catalogue.
- Do not add flowers, wildlife, logging clearings, paths, or human activity unless a later task explicitly requests them.

### MAP-PILOT-03 — Hills, mountain form, and exposed rock

**Goal:** validate how landform structure reads in a strict 2D map.

Required candidates:
- One low hill / ridge visual treatment.
- One exposed-rock or rocky-slope surface treatment.
- Optional small rock cluster for local transition testing.

Requirements:
- Communicate elevation through coherent top-down contour, color, texture, and restrained shading.
- Do not depict mountain faces as visible vertical side walls; no isometric cliffs, perspective peaks, or 3D terrain diorama.
- Landform structure should feel continuous rather than like unrelated cones or randomly scattered rocks.
- Transition naturally between ridge, lower ground, and vegetation.
- This is a visual treatment test only; no height values, slope values, geology, or terrain-generation algorithm are being specified.

### MAP-PILOT-04 — River and riverbank

**Goal:** validate water appearance and the separation between geographic path data and art assets.

Required candidates:
- A water-surface material / texture reference.
- Riverbank edge or shore-transition treatment.
- A small riverside vegetation set or cluster, if it can be made without hard-coding the river's geometry.

Requirements:
- The river path and connectivity are supplied by a test curve / map-data fixture, not invented by an image-generation model.
- AI may produce water appearance, shore material, edge details, and vegetation candidates; it must not define the authoritative river path, flow direction, source, mouth, or network topology.
- Water and bank should read clearly at region scale without excessive decorative foam or high-contrast outlines.
- Do not add waterfalls, bridges, settlements, docks, or water-resource claims in this pilot.
- Chapter 5.29 governs water appearance; chapter 5.30 governs the relationship between water and terrain; chapter 5.31 governs riverside vegetation.

## 5. Prompt assembly

For each work package, use:

1. `MONSTER-GLOBAL-STYLE@1.0.0` as the shared style reference, while explicitly applying the VIS-017 world-map override described above.
2. `MONSTER-NEGATIVE-BASE@1.0.0`.
3. `MONSTER-WORLD-MAP-ASSET-TEMPLATE@1.0.0`.
4. The relevant confirmed design chapters:
   - Ground / vegetation: 5.25 and 5.31.
   - Hills / exposed rock: 5.30.
   - River / riverbank: 5.29, 5.30, and 5.31.
5. This brief's work-package requirements.
6. Provider-specific adapter settings, if any, kept outside the authoritative prompt.

Do not invent pixel dimensions, aspect ratios, tile sizes, zoom thresholds, world units, seeds, model versions, or provider capabilities. If the provider requires a size choice, record the actual selected option as a pilot parameter rather than treating it as a project-wide standard.

## 6. Generation and source-file recording

For every generation attempt, record only facts actually exposed by the tool:

- Work-package ID.
- Provider and model / version, if exposed.
- Prompt ID and exact version.
- Input prompt or a stable copy of the rendered prompt.
- Generation date/time.
- Parameters and seed, if exposed.
- Original output file and its dimensions / format.
- Whether transparency is genuine alpha.
- Manual edits, cleanup, compositing, or conversion performed.
- Reviewer notes and rejection reason, if rejected.

Keep all unreviewed outputs as source / working material. Do not place candidates in `assets/approved/`, do not create asset manifest entries that imply approval, and do not create a Release during this pilot.

Do not assign stable asset IDs until the actual candidate set and asset subtype taxonomy have been reviewed against `docs/asset-management/asset-metadata-v1.md`. The MAP-PILOT identifiers in this brief are task IDs, not asset IDs.

## 7. Composition and Godot validation

Assemble a single test patch from the selected working candidates. The composition may use a hand-authored test curve for the river and manually placed test regions for landform and vegetation. These are test fixtures, not game-world geography.

When integrated into the target Godot project, validate:

- The project actually uses the intended Godot version.
- Image format, alpha, filtering, import settings, and color appearance are correct.
- Surface edges tile or blend as intended.
- Isolated sprites have clean alpha edges and consistent anchors.
- Forest clusters do not reveal obvious repetition or rectangular cutout boundaries.
- Hills remain readable as top-down landforms and do not look like 3D/isometric objects.
- River and bank remain visually coherent along the supplied test curve.
- The patch remains readable at world / region / maximum-city-map observation levels where applicable.
- No visual layer silently creates geography or simulation state.
- Real screenshots, project commit, engine version, and observed issues are recorded.

Do not claim Godot integration, performance, or LOD validation until the test has actually been run in the target game project. A static preview alone is not an engine validation.

## 8. Acceptance criteria

The pilot passes only when all applicable checks below are supported by review evidence:

### Visual
- [ ] Strict vertical top-down view across all four asset families.
- [ ] Consistent grounded-fantasy, high-definition 2D map-illustration quality.
- [ ] No isometric, oblique, perspective, or 3D-diorama visual drift.
- [ ] Ground, forest, landform, and water remain visually distinguishable without excessive saturation.
- [ ] Natural transitions between surface, forest edge, ridge, riverbank, and water.
- [ ] No obvious repeated stamps, regular grids, or accidental rectangular boundaries.
- [ ] Readable at the intended in-game display sizes.

### Asset usability
- [ ] Reusable assets are separated from full-map concept images.
- [ ] True alpha is verified for isolated sprites that require it.
- [ ] Seamless edges are verified for any asset labelled tileable.
- [ ] River geometry remains separate from water and bank appearance.
- [ ] Original outputs and processing history are preserved.

### Technical
- [ ] Actual Godot import has been performed in the target project.
- [ ] Zoom-level behavior has been checked in the real camera.
- [ ] No false claims about dimensions, LOD, or performance budgets.
- [ ] Evidence and blockers are recorded.

### Governance
- [ ] Candidates remain in source / working lifecycle until human review.
- [ ] No unapproved asset is registered as approved.
- [ ] No Release is created without the existing human approval gate.

## 9. Explicitly out of scope

- Canonical world-region design or naming.
- Real geography, hydrology, terrain heights, climate, or biome boundaries.
- Settlement, roads, farmland, bridges, docks, political borders, or military markers.
- Population, ecology, economy, resource, weather, or other simulation logic.
- Final pixel density, tile dimensions, world units, zoom thresholds, LOD rules, or performance budgets.
- Final asset IDs, approval, release, or game integration claims before the corresponding work is completed.

## 10. Exit deliverables

1. Original candidate outputs for the four work packages.
2. A generation log with prompt references and real provider parameters.
3. A selected working set with notes explaining selections and rejections.
4. One synthetic assembled map-patch preview.
5. Visual review results against this brief and the confirmed design chapters.
6. If performed, a Godot integration report with real project commit and screenshots.
7. A list of open technical decisions informed by the pilot; no guessed values.

**Pilot success means the four environment families can be produced, reused, assembled, and evaluated under MONSTER's confirmed 2D top-down visual direction. It does not mean the synthetic test patch becomes part of the canonical world.**
