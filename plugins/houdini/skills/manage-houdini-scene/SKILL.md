---
name: manage-houdini-scene
description: Inspect and edit live Houdini scenes with an MCP-first workflow while leaving post-change testing and visual acceptance to the user by default. Use for HIP files, SOP/LOP/TOP networks, VEX Wrangles, procedural generators, CTRL parameter interfaces, requested-versus-effective constraints, dirt or granular piles, staged excavation and relaxation, PDG/Wedge batches, USD or BGeo exports, Houdini UI instructions, and Houdini automation or troubleshooting; do not use for Isaac Sim, Blender, or generic source-code tasks unrelated to Houdini.
---

# Manage Houdini scenes

Treat the connected user-visible Houdini session as the edit target. Do not inspect cooked output
unless the requested edit cannot be made safely without it. Preserve source scenes and only the
affected user-authored state.

## Execute the live workflow

1. Read only the project instruction or contract section needed to identify the target and preserve the requested behavior.
2. Read `references/mcp-routing.md` and establish the Houdini MCP connection only when the task requires a live edit. Identify only enough active-session state to avoid editing the wrong HIP or node.
3. Inspect only the exact nodes, parameters, connections, or code needed for the requested change. Do not inventory file metadata, nearby versions, dependencies, cooked geometry, errors, or interface state by default.
4. Expand inspection to affected consumers or reverse references only when removal, rewiring, overwrite, or another destructive/data-loss risk makes it necessary.
5. Make the smallest synchronized change through dedicated MCP operations. Use arbitrary Python or HScript only when no narrower operation exists.
6. After editing, check only for obvious failure using the smallest applicable subset: VEX/code syntax when changed; one load or execution attempt; existence of the requested key node; presence of the requested key connection; and successful save when saving was requested. If MCP returns an explicit error, inspect only that error once. Then stop. Do not add broad log or parameter review, cooking, boundary tests, screenshots, renders, visual acceptance, reopening, or repeated self-checks unless explicitly requested.
7. If the user explicitly asks to inspect, check, validate, test, audit, confirm, or recheck, perform comprehensive task-appropriate live validation instead. Inspect the relevant nodes, parameters, connections, errors, cooked output or geometry, persistence, and visual evidence—including screenshots, renders, or reopening when applicable to the requested check—and report what is proven versus still unverified.

Use direct file editing only for confirmed text sources such as Markdown, Python, VEX includes, `.usda`, JSON, or TOML. Treat `.hip`, `.usd`, `.usdc`, geometry caches, textures, and archives as non-text assets until proven otherwise.

## Route detailed work

- For procedural generators, nodes/VEX/CTRL synchronization, coupled limits, parameter migration, and validation matrices, read `references/houdini-generator-workflow.md`.
- When adding, removing, renaming, regrouping, or constraining parameters, also read `references/houdini-ctrl-schema.md` and use `assets/templates/houdini-ctrl-parameter-spec.csv` when a contract table helps.
- For dirt, aggregate, or granular stockpile macro shapes, source distributions, boundary solving, surface detail, or dataset generation, read `references/dirt-pile-generator-model.md`. Reuse `assets/templates/dirt-pile-profile-functions.vfl` rather than retyping shared helpers.
- For repeated excavation, deformation, erosion, loading, action-by-action repose recovery, local solve regions, or caching, read `references/houdini-staged-relaxation.md`.
- For TOP/Wedge/PDG cardinality, semantic exports, scheduler preflight, UI instructions, or large batches, read `references/houdini-top-batch-workflow.md`. Treat named nodes and verified shortcuts in a consuming project as project-specific contracts, not universal Houdini behavior.
- For USD or USDC export, layer metadata, axis conversion, or rotated output, read `references/houdini-usd-export-contract.md`. Export Z-up by default; rotate about X only when live source-axis evidence proves conversion is required.

Treat testing, validation matrices, cooks, read-backs, screenshots, renders, and visual-evidence steps
in the routed references and assets as optional user-run checks by default. Execute them only when
the user explicitly asks, or perform the smallest check necessary to avoid destructive changes,
data loss, or a serious configuration or security problem.

## Preserve authored state

Before changing a HIP, capture only the affected authored values needed to avoid overwriting user
work. Do not inventory unrelated parameters, ramps, seeds, keyframes, TOP state, exports, or
scheduler settings.

- Write only approved parameters; never use reset, clear, Restore All, whole-folder reconstruction, or defaults as a substitute for preservation.
- Distinguish requested controls, effective solver outputs, derived diagnostics, and implementation constants. Do not write automatic results back into user requests.
- Before removing an obsolete control, inspect reverse references, add the replacement, copy compatible authored state, and rewire known consumers. Do not add a post-change cook or read-back by default.
- Do not create temporary validation inputs unless the user explicitly requests testing.

Create a project-local change record or run sampled coverage scripts only when explicitly requested.

## Finish and hand off

After the edit, report the selected source, changed nodes/parameters/files, whether saving was
performed, and which checks were or were not run. In the default automatic mode, give a short manual
check only when useful, then wait for the user's observed result. Never equate a successful tool call
with a tested or visually accepted scene.

## Project facts and execution environment

Current HIP paths, node names, authored parameter values, export directories, batch sizes, and UI behavior must come from the consuming project or connected session, never from this plugin’s examples. Modify binary HIP assets only through the user-visible Houdini session or an explicitly authorized fallback host. Use PowerShell 7+ and UTF-8 for Windows helper scripts.
