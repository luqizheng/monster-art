# MONSTER World Map Art Pilot V1 — Prompt Pack

**Status:** PROPOSED — executable prompt drafts for source-candidate generation  
**Parent brief:** `docs/art-direction/pilots/world-map-art-pilot-v1-brief.md`  
**Shared prompt template:** `prompts/environments/world-map-asset-template-v1.md`  
**Prompt pack version:** 1.0.0  
**Task IDs:** MAP-PILOT-01 through MAP-PILOT-04 (not asset IDs)

This pack turns the four approved pilot work packages into concrete, provider-neutral generation briefs. It does not freeze image dimensions, aspect ratios, tile sizes, seeds, model versions, or engine settings. Select only options actually supported by the chosen provider and record the real values in the generation log.

## Shared instruction — prepend to every task

Create a **MONSTER world-map art source candidate**. Follow the confirmed MONSTER visual direction: grounded fantasy realism, refined high-definition 2D map-illustration quality, and a strict vertical top-down orthographic view. The camera is perpendicular to the ground and looks straight down.

This is a 2D map illustration, not a 3D scene. No isometric projection, oblique camera, perspective, visible horizon, side elevation, 2.5D, 3D miniature diorama, or perspective cast shadows. Use believable natural materials, restrained color, coherent large-scale shapes, and readable detail hierarchy. Avoid arbitrary magical glow, decorative runes, labels, UI, text, watermarks, frames, and unrelated objects.

Do not invent world geography, hydrology, climate, biome boundaries, species facts, settlement, history, ownership, resources, or simulation state. Follow only facts stated in the task and cited MONSTER design references. Where a fact is not specified, keep the visual treatment neutral.

The result is an unapproved source candidate for a synthetic art test. Do not present it as a final game asset or canonical world-map content.

---

## MAP-PILOT-01 — Ground surface

**Output intent:** reusable ground-surface candidate; test both seamless tiling and non-repeating patch use as separate provider outputs where supported.

### Prompt

Create a high-definition 2D top-down grassland ground-surface material for a grounded fantasy strategy-game world map. Show only the ground surface itself, with subtle natural variation in grass color, density, and fine surface texture. The overall read must remain calm and coherent at a reduced map scale; detail should enrich the surface without creating visual noise.

Requirements:
- No trees, bushes, flowers, prominent rocks, paths, buildings, animals, water, or landmarks.
- No baked-in object shadows or directional lighting that would make later sprite placement inconsistent.
- Avoid obvious brush strokes, repeating motifs, checkerboard patterns, grid lines, or a visible tile boundary.
- Keep tonal variation restrained; do not make the surface neon green or uniformly saturated.
- If a seamless tile is requested, all four edges must continue naturally into the opposite edge. Do not claim seamlessness unless edge continuity is actually verified.
- If a patch is requested, avoid a conspicuous rectangular edge and keep the surrounding context neutral.
- A separate subdued exposed-earth variant may be generated as another candidate; do not mix it into the same output unless explicitly requested.

**Reference scope:** chapters 5.25 and 5.31, plus the shared instruction above.

## MAP-PILOT-02 — Forest and vegetation

**Output intent:** isolated canopy / shrub candidates and a separate irregular forest-cluster composition. Do not combine all output types into one image.

### Prompt A — isolated tree canopy

Create one isolated tree-canopy sprite viewed from directly above. The canopy must read as a natural top-down foliage mass, with a clear outer silhouette, layered leaf clusters, restrained internal texture, and no visible side-view trunk. Keep the background genuinely transparent if the image tool supports true alpha; otherwise use a plain, uniform background suitable for later extraction and record that alpha is not native.

Requirements:
- No horizon, perspective, 3/4 view, side view, pot, ground plane, or cast shadow extending beyond the canopy.
- Avoid a perfect circle, radial symmetry, decorative flowers, glowing leaves, or exaggerated fantasy colors.
- Make the silhouette and internal detail legible when the sprite is reduced.
- This is a generic visual candidate, not a claim about a real species or a confirmed MONSTER species catalogue.

### Prompt B — low vegetation

Create one isolated top-down shrub / low-vegetation sprite. It should be visibly lower and structurally distinct from a tree canopy, with an irregular natural outline and restrained foliage detail. Use the same camera, material realism, and color discipline as Prompt A.

### Prompt C — forest cluster

Create a top-down forest-cluster composition on a neutral grassland base. Arrange multiple tree canopies in an irregular natural pattern with varied spacing, varied canopy sizes, dense pockets, small openings, and a gradual uneven outer edge transitioning into open ground.

Requirements:
- No circular grove, evenly spaced orchard, repeated stamp pattern, straight boundary, rectangular crop edge, or uniform canopy size.
- Do not add roads, paths, clearings implying human activity, buildings, logging, animals, flowers, or landmarks.
- The cluster is a composition test only; do not imply a real forest boundary or ecological region.
- Keep individual canopies visually coherent with the isolated sprite candidates.

**Reference scope:** chapters 5.25 and 5.31, plus the shared instruction above.

## MAP-PILOT-03 — Hills, ridge, and exposed rock

**Output intent:** one top-down low-hill / ridge treatment and one exposed-rock surface treatment. These are visual candidates, not terrain data.

### Prompt A — low hill / ridge

Create a refined 2D vertical top-down map illustration of a low natural hill or elongated ridge within surrounding lower grassland. Communicate the landform through coherent contour-like tonal transitions, restrained elevation shading, surface texture, and the shape of the ridge footprint. The form should feel continuous and connected to the surrounding ground, not like an isolated cone or a miniature 3D mountain.

Requirements:
- Camera remains exactly vertical; show the ground plan, not a visible vertical cliff face.
- No isometric slopes, perspective peaks, side walls, dramatic horizon lighting, or 3D terrain diorama.
- Avoid contour-line graphics, labels, height numbers, map symbols, or invented geological claims unless separately specified.
- Keep shading soft and consistent; the hill must remain readable when reduced to region scale.
- Do not add trees, buildings, roads, ruins, or landmarks.

### Prompt B — exposed rock

Create a top-down exposed-rock / rocky-slope surface treatment that can transition naturally into grassland. Use believable stone color and restrained variation in rock plates, fragments, and weathered texture. Keep the large-scale shape coherent and avoid a random scatter of unrelated boulders.

Requirements:
- No vertical cliff wall, side elevation, isometric rock stack, perspective boulder, or cast shadow that implies a tilted camera.
- Do not imply a specific geology, mineral deposit, mine, or resource location.
- No snow, lava, crystals, glowing cracks, runes, or decorative fantasy effects unless a later approved brief requests them.

**Reference scope:** chapter 5.30 and the shared instruction above.

## MAP-PILOT-04 — River water and riverbank

**Output intent:** water-surface appearance and bank-transition material. River path geometry must be supplied separately by a test curve / map-data fixture.

### Prompt A — river water appearance

Create a high-definition 2D top-down water-surface appearance suitable for a natural river on a grounded fantasy world map. Show subtle water-color variation, restrained flow texture, and gentle natural tonal movement. The image is a material / appearance candidate only; it must not define the river's route, direction, source, mouth, width profile, or network connectivity.

Requirements:
- No complete river bend or branching network unless a separately supplied geometry mask explicitly defines its shape.
- No waterfalls, rapids, foam-heavy whitewater, bridges, boats, docks, buildings, fish, labels, or magical glow.
- Avoid strong directional streaks that could falsely imply authoritative flow direction.
- Keep the water readable at region scale and visually calm beside grassland and exposed earth.
- If a geometry mask or guide is supplied, follow its shape without extending, branching, or rerouting it.

### Prompt B — riverbank transition

Create a top-down riverbank / shore-transition material showing a natural, irregular boundary between water and adjacent land. Keep the boundary visually clear but not outlined with an artificial dark stroke. Use restrained soil, small-scale erosion texture, and subtle transition details.

Requirements:
- The river edge must follow the supplied test mask or curve exactly; do not invent bends, tributaries, source, or mouth.
- No bridge, ford, dock, settlement, road, waterfall, large boulder dam, or resource marker.
- Do not turn the bank into a beach biome or wetland unless separately specified.
- Do not use decorative foam as a substitute for a readable water-land boundary.

### Prompt C — riverside vegetation (optional)

Create a small set of restrained top-down riverside vegetation candidates that can be placed manually along a supplied bank. Keep each candidate separate from the river geometry. Do not let vegetation determine the bank shape or imply a specific plant species or ecological boundary.

**Reference scope:** chapters 5.29, 5.30, and 5.31, plus the shared instruction above.

---

## Generation log — required per attempt

Record the following fields only when known from the actual tool or workflow:

| Field | Value |
|---|---|
| Work-package ID | MAP-PILOT-01 / 02 / 03 / 04 |
| Candidate label | Human-readable temporary label; not an asset ID |
| Provider | Actual provider |
| Model / version | Actual exposed value, otherwise blank |
| Prompt pack version | 1.0.0 |
| Prompt variant | Exact task and prompt letter |
| Exact rendered prompt | Preserve the final prompt sent |
| Generated at | Actual timestamp |
| Parameters | Actual exposed values only |
| Seed | Actual exposed value, otherwise blank |
| Output file | Original filename / storage reference |
| Dimensions and format | Read from the actual file |
| Alpha | Verified true alpha / opaque / not checked |
| Processing | Cleanup, crop, conversion, compositing, or none |
| Review | Pending / accepted for working set / rejected |
| Review notes | Concrete visual observations and rejection reason |

## Review sequence

1. Generate candidates as source material; do not register or approve them automatically.
2. Check camera direction and large-scale readability before judging micro-detail.
3. Check alpha and edge continuity from the actual files, not from prompt claims.
4. Compare the four families together for material, color, and detail consistency.
5. Assemble a synthetic patch using a separately supplied river test curve.
6. Record visual review separately from actual Godot import and camera validation.
7. Keep all selected outputs in the working lifecycle until human review and the existing approval process are complete.

**No asset IDs, approved manifest entries, Release records, final technical dimensions, or performance claims are created by this prompt pack.**
