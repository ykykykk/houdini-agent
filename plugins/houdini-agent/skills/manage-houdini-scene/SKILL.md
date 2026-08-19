---
name: manage-houdini-scene
description: Inspect, edit, and validate live Houdini scenes with an MCP-first workflow. Use for HIP files, SOP/LOP/TOP networks, VEX Wrangles, procedural generators, CTRL parameter interfaces, requested-versus-effective constraints, dirt or granular piles, staged excavation and relaxation, PDG/Wedge batches, USD or BGeo exports, Houdini UI instructions, and Houdini automation or troubleshooting; do not use for Isaac Sim, Blender, or generic source-code tasks unrelated to Houdini.
---

# Manage Houdini scenes

Treat the connected user-visible Houdini session and cooked output as authoritative. Preserve source scenes and user-authored parameter state while changing implementation nodes, VEX, `CTRL`, and downstream consumers as one system.

## Execute the live workflow

1. Read the consuming project's `AGENTS.md` and any project map or Houdini contract it names. Project facts override examples in this Skill.
2. Read `references/mcp-routing.md`, check the Houdini MCP connection, and identify the active HIP, network, selection, display/output node, take, and current errors.
3. Record the target file's path, size, timestamp, nearby versions, dependencies, and the exact requested deliverable. Do not choose a scene from a suffix such as `final` or `latest` alone.
4. Inspect the complete effective cook path, node inputs/outputs, expressions, reverse references, cooked geometry, and relevant `CTRL`/TOP state before writing.
5. Make the smallest synchronized change through dedicated MCP operations. Use arbitrary Python or HScript only when no narrower operation exists.
6. Read every changed node, parameter, attribute, work item, and error state back. Validate each modified Wrangle immediately with VEX validation.
7. Exercise boundary cases, restore temporary test values to their exact captured state, capture visual evidence when appearance changed, and save only a verified derived scene unless the user explicitly authorized an in-place save.

Use direct file editing only for confirmed text sources such as Markdown, Python, VEX includes, `.usda`, JSON, or TOML. Treat `.hip`, `.usd`, `.usdc`, geometry caches, textures, and archives as non-text assets until proven otherwise.

## Route detailed work

- For procedural generators, nodes/VEX/CTRL synchronization, coupled limits, parameter migration, and validation matrices, read `references/houdini-generator-workflow.md`.
- When adding, removing, renaming, regrouping, or constraining parameters, also read `references/houdini-ctrl-schema.md` and use `assets/templates/houdini-ctrl-parameter-spec.csv` when a contract table helps.
- For dirt, aggregate, or granular stockpile macro shapes, source distributions, boundary solving, surface detail, or dataset generation, read `references/dirt-pile-generator-model.md`. Reuse `assets/templates/dirt-pile-profile-functions.vfl` rather than retyping shared helpers.
- For repeated excavation, deformation, erosion, loading, action-by-action repose recovery, local solve regions, or caching, read `references/houdini-staged-relaxation.md`.
- For TOP/Wedge/PDG cardinality, semantic exports, scheduler preflight, UI instructions, or large batches, read `references/houdini-top-batch-workflow.md`. Treat named nodes and verified shortcuts in a consuming project as project-specific contracts, not universal Houdini behavior.
- For USD or USDC export, layer metadata, axis conversion, or rotated output, read `references/houdini-usd-export-contract.md`. Export Z-up by default; rotate about X only when live source-axis evidence proves conversion is required.

## Preserve authored state

Before changing a HIP, snapshot raw and evaluated values, expressions and languages, ramps, seeds, keyframes, locks, disabled states, parameter definitions and order, TOP Wedge counts/ranges/targets, export switches, captured restore values, output expressions, and scheduler settings inside the affected dependency cone.

- Write only approved parameters; never use reset, clear, Restore All, whole-folder reconstruction, or defaults as a substitute for preservation.
- Distinguish requested controls, effective solver outputs, derived diagnostics, and implementation constants. Do not write automatic results back into user requests.
- Add a replacement, copy compatible authored state, rewire every consumer, cook and read back, prove zero reverse references, then remove an obsolete control.
- Restore temporary validation inputs to the exact snapshot and fail completion on any unexplained pre/post difference.

For non-trivial changes, create a project-local record with `scripts/New-HoudiniChangeRecord.ps1` and `assets/templates/houdini-change-record.md`. For sampled dirt-pile coverage, use `scripts/Test-DirtPileCoverage.ps1` with `assets/templates/dirt-pile-task-randomization.csv`.

## Validate and report

Prove the default cook, each single limit, combined limits, reverse adjustment, clamp recovery, impossible inputs, finite geometry, correct display/output node, and zero new errors. For staged work, prove count `0`, `1`, and maximum; full-stencil stability; later-stage cache reuse; and correct TOP target/restoration mappings. For batches, start small and verify actual readable geometry or USD, unique indices, semantic class mapping, and inherited work-item correspondence before increasing counts.

Report the selected source and derived path, MCP connection and live scene identity, changed nodes/parameters/files, cooked and visual evidence, restored state, saved result, unperformed host validation, and any user action still required. Never equate a successful tool call, dirty node, green TOP node, or file existence with a valid scene or complete batch.
