# Human Village Ordinary Farmer House — Concept Generation Prompt

**Prompt ID:** MONSTER-HUMAN-VILLAGE-HOUSE-CONCEPT  
**Version:** 1.0.0  
**Status:** DRAFT — pilot task prompt, not a confirmed category standard  
**Asset ID:** MON-HUM-BLD-VIL-0001  
**Global style:** MONSTER-GLOBAL-STYLE@1.0.0  
**Negative constraints:** MONSTER-NEGATIVE-BASE@1.0.0

## Purpose

Create a first visual concept for one ordinary human farmer household dwelling. This is a design-review image, not a final production model and not evidence of Godot compatibility.

## Confirmed design constraints

- Grounded classic fantasy based on believable medieval European architectural language; avoid arbitrary fantasy ornament. (Art direction 5.1–5.2)
- Village buildings use regionally plausible, naturally mixed materials; no continent-wide uniform house template. (5.7)
- Roof materials and colors should follow locally available resources, climate, economy and building traditions. (5.8)
- Village houses should feel organically placed within a lived-in settlement, not as standardized copies. (5.6, 5.17)
- Ordinary farm households have a complete but modest dwelling; wealth differences should be expressed through scale, construction quality, maintenance and ancillary facilities, not extravagant decoration. (5.15)
- The world uses grounded fantasy realism and refined realistic miniature-diorama presentation. (VIS-001–VIS-005)

## Pilot assumptions — PROPOSED, not canon

For this first test only, use a modest temperate rural setting with access to both timber and stone. Show a plausible mixed construction: a low stone foundation, restrained timber framing, simple infill/plaster or weathered timber wall sections, and a practical pitched roof using wood shingles or thatch. These are a controlled prototype choice, not a universal human-house rule. We may change the regional material set after reviewing the result.

The house represents an ordinary farmer household, not a poor shack, wealthy farmstead, manor, inn, shop, church, or noble residence.

## Main visual brief

Design one compact, practical, lived-in medieval-fantasy rural farmhouse:
- Small-to-modest footprint and compact silhouette; believable single-family dwelling.
- Clearly readable roof, walls, foundation, entrance and a small number of windows.
- Slight irregularity from hand-built construction and gradual repairs; avoid ruin or extreme decay.
- A simple chimney may be included only if it fits the construction; do not make it a dominant feature.
- A modest attached or immediately adjacent lean-to / wood store is optional; do not add a large barn, stable, defensive wall or elaborate courtyard.
- Materials should look physically convincing at close inspection: stone, timber, lime/plaster or earth-based infill, and natural roofing.
- Restrained earthy palette, natural daylight, coherent shadows and realistic material response.
- Attractive and distinctive through proportion, construction and material craft, not through decorative excess.

## Output A — hero concept

One high-quality 3/4 exterior view, showing the front entrance and one side wall. Isolated against a quiet, neutral studio-like background with a subtle ground plane. Entire building visible, no cropping. Camera at a slightly elevated human eye-level architectural presentation angle. No people, animals, vegetation, neighboring buildings, fences, carts, text, labels, watermark or UI.

## Output B — consistency sheet

One clean architectural reference sheet showing the exact same house from:
1. front elevation,
2. left side elevation,
3. rear elevation,
4. elevated 3/4 view.

Keep geometry, roof shape, openings, chimney and materials consistent across all views. Use an orthographic or near-orthographic presentation, neutral light background, even lighting, clear separation between views. Do not add dimensions, annotations, typography or decorative frames.

If the tool cannot reliably produce two outputs, generate Output A first. The consistency sheet can be requested in a second generation using Output A as the reference image.

## Negative prompt

Cartoon, chibi, toy house, plastic miniature, low-poly placeholder, generic fantasy cottage, fairy-tale gingerbread house, oversized beams, exaggerated roof pitch, giant chimney, ornate carved trim, glowing runes, magic effects, bright saturated colors, pristine modern materials, modern windows, modern doors, modern roofing, modern construction details, industrial components, castle features, towers, battlements, noble manor scale, huge barn, market stalls, church, multiple buildings, people, animals, text, labels, watermark, logo, UI, cropped building, inconsistent multi-view geometry, impossible roof structure, floating elements, repeated modular copy-paste appearance.

## Tool adaptation notes

- This prompt is tool-neutral. Put positive and negative sections into the corresponding fields if the generator supports them.
- If the generator only accepts one prompt field, append the negative prompt as a clearly marked exclusion section.
- If image-to-image/reference input is available, use the hero concept when requesting the consistency sheet; preserve the same building identity.
- Do not ask an image generator to claim exact dimensions, polygon counts, UVs, collision meshes, LODs, GLB validity or Godot compatibility. Those require a separate 3D production and technical validation step.

## Review questions

1. Does it read as an ordinary farmer's house rather than a poor shack or manor?
2. Is the construction believable and structurally coherent?
3. Are the materials restrained and regionally plausible?
4. Does it fit MONSTER's grounded fantasy / realistic miniature-world direction?
5. Is the silhouette distinctive without excessive ornament?
6. Can the same design plausibly be translated into a low-cost real-time 3D asset?

## Change log

- 1.0.0 — Initial draft for the first human village-house visual pilot.
