# 3D Blockout Brief — MON-HUM-BLD-VIL-0001

- Status: `READY_FOR_BLOCKOUT`
- Visual decision: `CONFIRMED_DIRECTION` (user selected A)
- Asset lifecycle: `CANDIDATE` — not approved, not released
- Primary visual reference: `assets/source/MON-HUM-BLD-VIL-0001/hero.jpg`
- Alternate references: `alternates/hero-a-shingle.jpg`, `alternates/hero-d-shingle.jpg`
- Related review: `docs/asset-management/reviews/MON-HUM-BLD-VIL-0001-concept-review-v1.md`

## 1. Objective

Create a first 3D blockout of a standard human rural farmer's house for MONSTER. Match the selected `hero.jpg` visual identity: a compact medieval rural dwelling with a substantial but believable timber-and-masonry construction, stone foundation, timber framing, light plaster/infill walls, a shingled roof, and restrained rural detailing.

The selected image is an appearance reference, not a technical drawing. Do not infer exact dimensions, hidden geometry, wall thickness, roof pitch, topology, UV layout, collision, or game scale from pixels.

## 2. Visual target

The blockout should preserve the recognizable silhouette and material hierarchy of the selected Hero:
- readable stone base / foundation;
- timber structural rhythm;
- plaster or infill wall fields;
- dominant shingle roof mass and the selected roof/gable arrangement;
- visible entrance and window openings in approximately the same visual hierarchy;
- natural, non-uniform, hand-built medieval construction character.

Do not simplify the house into a generic single-box cottage. Do not redesign it into a manor, fortified building, or modern suburban house.

## 3. Modeling scope

Produce a clean, editable blockout before detailed sculpting:
1. Main building masses and roof volumes.
2. Foundation and major wall planes.
3. Primary timber members sufficient to establish the facade rhythm.
4. Door and window openings as actual geometry or clearly separated placeholders.
5. Chimney / secondary roof masses only where supported by the selected reference.
6. A neutral presentation scene with front, side, rear, and 3/4 views generated from the same 3D model.

The new orthographic views must come from the actual model, not be independently AI-generated images.

## 4. Scale and technical constraints

- No canonical dimensions have been approved. Choose provisional dimensions only to make the blockout workable; label them `PROVISIONAL` and expose them as editable parameters.
- Keep the model modular and low-complexity. Avoid unnecessary bevels, tiny geometry, dense foliage, interior props, or high-frequency ornament.
- Preserve clean topology and sensible object/material separation.
- Keep materials simple and readable at the intended zoom level.
- Do not claim final triangle count, texture budget, LOD distances, collision suitability, or Godot compatibility until measured and tested.
- Target an exportable glTF 2.0 / GLB candidate, but validate actual export and import rather than assuming compatibility.

## 5. Required deliverables

- Editable source project (for example, a Blender project if Blender is used).
- One GLB export candidate.
- Model-derived front / side / rear / 3/4 reference renders.
- A short technical note: provisional dimensions, object/material breakdown, polygon count, texture usage, known issues, and export settings.
- A screenshot or capture proving the same model is used for all views.

## 6. Acceptance checklist

- [ ] Silhouette and architectural identity clearly follow selected `hero.jpg`.
- [ ] No invented architectural features that materially change the design.
- [ ] Front, side, rear, and 3/4 views are generated from one consistent model.
- [ ] Provisional dimensions are explicitly labeled and editable.
- [ ] Model remains appropriately simple for a zoomable strategy-world view.
- [ ] Source project and GLB export candidate are both present.
- [ ] Export/import checks are documented; no unverified Godot compatibility claims.
- [ ] Visual review and technical review remain separate.

## 7. Approval boundary

This brief authorizes creation of a 3D blockout candidate only. It does not authorize:
- marking the asset `approved`;
- creating a release;
- treating generated geometry or AI output as human-reviewed;
- claiming Godot import verification before an actual import test.

Human visual approval, technical validation, and final asset approval remain mandatory before production release.
