# Asset Brief — Ordinary Human Farmer House

**Asset ID:** `MON-HUM-BLD-VIL-0001`  
**Asset name:** Ordinary human farmer house — mixed timber/stone pilot  
**Category:** architecture  
**Lifecycle:** planned  
**Brief version:** 1.0.0  
**Prompt:** `MONSTER-HUMAN-VILLAGE-HOUSE-CONCEPT@1.0.0`  
**Brief status:** READY FOR EXTERNAL IMAGE GENERATION  
**Authority:** `monster-art`

## 1. What to create

One modest, ordinary human farmer household dwelling for a medieval-fantasy village. This is the first visual production pilot for the MONSTER art pipeline.

The goal is to establish one coherent building design that can later be reviewed, refined and, if approved, translated into a real-time 3D asset. It is not a complete village scene.

## 2. Design authority

| Source | Applicable rule | Status |
|---|---|---|
| `docs/art-direction/chapters/5.1-5.12-human-architecture-and-village-buildings.md` | Classic fantasy grounded in historical construction; regional material variation; organic village form | CONFIRMED |
| Same, §5.7–5.8 | Locally plausible material, roof and color variation | CONFIRMED |
| `docs/art-direction/chapters/5.13-5.21-human-village-market-housing-and-infrastructure.md` | Ordinary farm household is a modest complete dwelling; wealth is expressed through scale, quality and ancillary facilities | CONFIRMED |
| `docs/decisions/visual-decisions.md` | Grounded fantasy realism, realistic miniature-world presentation, natural daylight | CONFIRMED |
| This brief | Temperate mixed timber/stone material combination for the first test | PROPOSED PILOT ASSUMPTION |

## 3. Scope and exclusions

**In scope**
- One standalone house.
- Exterior architecture only.
- One hero 3/4 view and one multi-view consistency sheet.
- A modest ordinary-farmer wealth level.

**Out of scope**
- Full village, terrain, landscape, roads or farm fields.
- Interior furnishing, people, animals or gameplay props.
- Poor-house, wealthy-farmer, manor or noble variants.
- Production-ready 3D model, collision, LOD, UV, rigging or Godot scene.
- Exact dimensions or performance budgets; these remain OPEN pending prototype tests.

## 4. Controlled pilot assumptions

These choices make the first generation task concrete but are not new canon:
- Temperate rural environment.
- Timber and stone both locally available.
- Mixed construction: low stone foundation, restrained timber framing, modest wall infill, practical pitched natural-material roof.
- Wood shingles or thatch may be explored; do not combine materials in a visually noisy way.

If the generated result is promising, we can later create regional variants rather than treating this combination as universal.

## 5. Visual acceptance checklist

The user will make the final visual decision. Review against these criteria:

- [ ] Clearly reads as an ordinary farmer household dwelling.
- [ ] Modest, compact scale; neither shack nor manor.
- [ ] Roof, walls, foundation, entrance and windows are structurally believable.
- [ ] Materials and weathering feel natural and coherent.
- [ ] Style matches grounded fantasy realism and refined realistic miniature-world presentation.
- [ ] No arbitrary magical ornament or excessive decoration.
- [ ] Building is fully visible and readable.
- [ ] Multi-view sheet depicts the same building consistently.
- [ ] Design appears feasible to reproduce as a modest real-time 3D asset.

A visual pass is not technical approval and does not authorize publication.

## 6. Files to return

Please provide:
1. `hero.png` — the best 3/4 exterior concept.
2. `views.png` — front, left, rear and elevated 3/4 views of the same design.

If the generator cannot produce both reliably, return `hero.png` first; we will use it as a reference for the view sheet.

Preferred image quality: high-resolution PNG or lossless image output. Keep the entire building visible. Do not add text, dimensions, labels, watermarks or UI.

## 7. Generation provenance to preserve

When returning the images, include what is available:
- AI provider / product name.
- Model name and version.
- Generation date.
- Seed (if exposed).
- Aspect ratio and output resolution.
- Whether the view sheet used the hero image as a reference.
- Original unmodified output files.

Do not spend time filling unavailable metadata. Unknown values will remain unknown rather than being invented.

## 8. Handoff

Upload the original generated files in this conversation, or place them in a candidate folder under `assets/source/MON-HUM-BLD-VIL-0001/` in the `monster-art` repository.

Do not add them to `assets/approved/`, do not mark the asset approved, and do not copy them to the game repository. They are candidate concept outputs pending review.

## 9. Next pipeline steps

After handoff:
1. Verify the files and calculate actual hashes.
2. Record the real generation provenance and candidate files.
3. Review the concept against the checklist and propose refinements.
4. Obtain the user's visual approval before proceeding to production 3D.
5. Define a separate 3D asset brief only after the concept direction is accepted.
6. Validate the resulting model in the actual Godot 4.7.2 .NET project before claiming integration.

**Current state:** Planned brief only. No generated asset exists yet; no review, approval, release or Godot validation has occurred.
