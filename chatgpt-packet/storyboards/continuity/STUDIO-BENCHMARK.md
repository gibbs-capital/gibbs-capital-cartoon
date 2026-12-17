# Studio-tested production methods & Gibbs Capital pilot benchmark
Status: recommendation and test protocol, not completed renders or measured results. Preserve Muse’s approved footage. Do not buy credits, replace voice presets, or commit to a new animation engine without Caleb's approval.

## Methods worth adopting
- [Blender Studio open production pipeline](https://studio.blender.org/tools/) and [shot builder](https://studio.blender.org/tools/pipeline/project-workflow/usage-build-shot): persistent linked characters/sets/props, shared shot metadata, editorial reference, asset casting, staged review. [Sprite Fright integration case study](https://studio.blender.org/blog/kitsu-addon-for-blender/) documents real use of Kitsu as a shot/asset/task hub. Adapt the practice and appropriately licensed tooling; do not import their film characters or artwork.
- [Disney layout and final layout](https://www.disneyanimation.com/process/layout/) and [modeling](https://disneyanimation.com/process/modeling/): make approved dimensioned original assets; then stage scenes, block action and camera, animate, polish, review adjacent shots.
- [Runway long-form film guide](https://help.runwayml.com/hc/en-us/articles/26871350018835-How-to-create-longer-videos-and-films) and [Gen-4 image references](https://help.runwayml.com/hc/en-us/articles/40042718905875-Creating-with-Gen-4-Image-References): save neutral multi-angle character and environment plates; generate/approve individual stills before motion; condition every shot on the appropriate canonical plates. [Act-Two multi-character process](https://help.runwayml.com/hc/en-us/articles/41748090660499-Creating-Multi-Character-Dialogues-with-Act-Two): separate character performances against shared base scene. Keep existing authorized game dialogue as master; verify final voice, not provider-generated substitute.
- [VBench](https://github.com/Vchitect/VBench): optional supplementary automated screen for subject/background stability, temporal flicker, motion smoothness, color and spatial relationships. Benchmark metrics are not a character-specific geometry or audio test. Calibrate on approved and deliberately flawed examples; require human review; never equate a VBench score to first-pass acceptance.

## The practical upgrade: one world, not a new world per shot
Start with approved Carrey/Warren art, proof frames, neutral multi-angle character plates, expression sheet, wardrobe swatches, farm map, gate/lock measurements and prop library. If long-form AI-only approach repeatedly drifts, create original reusable rigged 3D models based on approved designs, fixed-scale farm set and prop models. Reuse identical model/material files in every shot, pose via rigs, use Blender as geometry/camera source of truth. Runway/Muse can be used for carefully tested performance, enhancement or effects, not as the authority over the design. Enhancement can introduce drift; compare to base and reject if inconsistent. Building rigs has significant upfront work and is not yet done. Do not claim they exist.

Stage order: script -> record and clean locked voice stems -> timed animatic -> continuity manifest / asset casting -> keyframe/blocking approval -> animate -> visual & audio QC -> edit, grade, mix -> approved export. Never pay to render a shot with rejected stills or unapproved voice. Store references, ledger and versioned shot IDs centrally, large media in approved appropriate media storage rather than multiplying Git blobs. Avoid replacing a baseline with a generated take.

## Controlled benchmark before episode-scale production
Use the existing proof as qualitative reference, not a replacement target. Same original characters/world, script, length, camera plan, shot count, approved voice stems and reviewer across methods; same delivery quality. Budget/credit use must be authorized. Select six short challenge shots (3–6 sec each) for screening:
1. Carrey neutral full-body with coin sack (relative height and silhouette, sack proportions).
2. Carrey sprint across farm (limbs, clothing, sack motion, stable camera/map).
3. Carrey approaches gate with a change in camera angle (axis, hinge, geometry, same costume).
4. Gate impact and coin scatter (clear safe comic staging, prop continuity, visible cause/effect).
5. Warren reaction, coffee mug, spoken line (face and voice identity, timing, lip sync, quiet clean audio).
6. Two-shot callback with both characters and gate (relative scale, spatial placement, count, lighting, reaction continuity).
Design each shot with canonical refs and accepted endpoints before generation. Treat as test material, not automatic episode footage. Where intentional exaggeration or camera perspective occurs, annotate before judging.

A: Muse current process with canonical references and prior accepted endpoint.
B: Runway reference-keyframe process with same locked sources, separately synchronized dialogue.
C: Blender persistent original 3D rig/set proof, with AI only where it passes QC, if model creation is approved and feasible.
Use A/B as initial low-overhead screening; C is long-term option if drift/shot complexity or rework justifies the up-front effort. Compare same challenges rather than vendor demos. Record failures, no cherry-picking. For a promising workflow, review 20 first-submitted production shots across speaking, action, wide and close shots. Measure:
- First-pass acceptance = number meeting all applicable quality gates on first submitted render / 20; target >=18/20. A small pilot is not proof of future rate; continue rolling 20-shot reporting.
- Detail coverage = reviewed required checks / applicable checks; 100% before release.
- Critical defects = any identity, scale, exact story prop, state/geography, lesson or audio failure. Zero unresolved critical defects allowed.
- Efficiency: total attempts, wall-clock and active minutes, authorized credits and actual cost, accepted seconds, cost per accepted second, rerenders, time from approval to delivery. Include upfront modeling cost separately; compare projected cost over 160 minutes using actual measured repeat costs, not guesses.
- Voice: original Warren and Carrey presets; compare same words with approved game samples, listen on phone speaker/headphones. Clean original stems (gentle EQ/dynamics as needed); check clipping, static, metallic haze, hiss, dropped words, timbre shifts, intelligibility and lip sync. Reject if noise remains; no replacement voice without Caleb. Nasal resonance is a performance trait, not a noise-hiding method.

## Decision gate
Success = >=18 of first 20 shots meet all visual and audio criteria, 100% review coverage, no unresolved critical flaws, within Caleb's approved time/cost. Choose lowest cost per accepted second among quality-qualified workflows, while allowing reusable 3D asset investment for the full series. If none qualifies, isolate highest-frequency failed categories, update only the affected reference/rig/prompt/staging/mix step, rerun same challenge and then a fresh 20-shot sample. Do not report measured performance until review records exist.
