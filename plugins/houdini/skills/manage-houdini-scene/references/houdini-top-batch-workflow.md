# Houdini TOP batch generation

Sample cooks, batch preflights, output inspection, coverage checks, screenshots, and complete validation in this reference run only when explicitly requested. Exact-target and capacity checks required to avoid destructive overwrite, data loss, or workstation exhaustion remain allowed as minimal safety checks.

Use this reference for TOP/Wedge/PDG sample generation, staged dirt-pile variants, semantic USD/BGeo exports, large batch preflight, and user-facing instructions about the Houdini Network Editor.

## Verify UI instructions

- Verify shortcuts, mouse modifiers, pane focus, and right-click menu labels in the user's current Houdini version and visible Network Editor before giving procedural instructions.
- Treat any project-documented mouse behavior as version- and layout-specific. For example, one verified project used `Ctrl + click` to remove a node from the selection and `Shift + click` to add one; never generalize that observation without checking the current visible Network Editor.
- If the visible TOP context menu only offers `Dirty and Cook This Node`, instruct the user to use that actual command. Do not claim that an unobserved `Cook Selected Nodes` command exists.
- Use MCP to confirm graph structure, parameters, expressions, work-item state, and errors. Do not treat MCP read-back as evidence for a desktop mouse interaction that MCP did not exercise.
- When the UI cannot be verified, describe the graph operation by exact node name and ask the user to use the equivalent command visible in their version; do not invent an exact shortcut.

## Compute work-item cardinality

Trace every TOP input and calculate how each Wedge transforms the incoming item count before changing batch sizes.

For a Wedge with `Wedge Count = W`:

```text
output_count = max(input_count, 1) * W
```

Account separately for source Wedges with no input, chained Wedges, partitions, expansions, feedback loops, and independent branches. A Wedge that only adds stage parameters to inherited items normally stays at `1`; setting every Wedge to the requested dataset size can create a quadratic or exponential batch.

For a staged five-class dirt-pile graph with the following project contract:

```text
wedge_pile_base (N)
  -> wedge_pile_scoop_01 (1)
  -> wedge_pile_scoop_02 (1)
  -> wedge_pile_scoop_03 (1)

wedge_pile_release_small (N)
```

To generate 1000 base piles, 1000 one-scoop piles, 1000 two-scoop piles, 1000 three-scoop piles, and 1000 small release piles:

- set `wedge_pile_base/wedgecount` to `1000`;
- set `wedge_pile_release_small/wedgecount` to `1000`;
- keep all three scoop Wedges at `1`.

Preserve index correspondence across the staged branch. Base item `i` must remain the source for scoop 01 item `i`, which remains the source for scoop 02 item `i`, then scoop 03 item `i`. Shared base random values and any accepted resample result are inherited; each later Wedge adds only its own stage parameters or action count.

## Distinguish dependencies from sibling exports

- A TOP node cooks its upstream dependencies, not every sibling that happens to share those dependencies.
- `merge_five_pile_variants` merges the five sample-item streams for manifest or coverage work. It does not trigger parallel USD/BGeo export leaf nodes that are not upstream of the merge.
- If one user action must launch all five exports, build and validate an explicit downstream fan-in/wait node whose inputs are the five export processors. Until that node exists, cook the five export leaves separately using the command actually visible in Houdini.
- Do not tell the user to cook a sample merge as a substitute for cooking file-export processors.

## Choose the requested deliverable

Keep USD and BGeo branches distinct:

- USD leaves: `export_pile_base_usd`, `export_pile_scoop_01_usd`, `export_pile_scoop_02_usd`, `export_pile_scoop_03_usd`, `export_pile_release_small_usd`.
- BGeo leaves: `generate_*_bgeo`.

When the user requests USD only, do not cook BGeo leaves. Do not delete unused BGeo nodes without a separate dependency audit and explicit authorization.

Use semantic folders and filenames with a unique work-item index:

```text
base/pile_base_<point|line|area>_`@pdg_index`.usdc
scoop_01/pile_scoop_01_<point|line|area>_`@pdg_index`.usdc
scoop_02/pile_scoop_02_<point|line|area>_`@pdg_index`.usdc
scoop_03/pile_scoop_03_<point|line|area>_`@pdg_index`.usdc
release_small/pile_release_small_<point|line|area>_`@pdg_index`.usdc
```

Do not use opaque class-number filenames when a semantic class name is available. Map `pile_shape_mode` as `0 → point`, `1 → line`, `2 → area` with a backtick-evaluated `ifs()` expression; the three scoop stages inherit this base attribute, while release-small uses its independent value. The index backticks are also required. A bare `@pdg_index` is not expanded and causes all work items to advertise and write the same literal path. Verify that every expected index exists in every staged class and that corresponding indices share the intended base sample.

## Preserve authored TOP state

Before editing or saving a HIP that contains TOPs, snapshot the affected nodes' Wedge counts, seeds, attribute names/types, sampling modes and ranges, Target Parameter paths, enable/export toggles, captured values, restore values, output expressions, scheduler settings, and dirty/cook state. Preserve all unrelated values exactly.

- Do not zero Wedge counts, replace seeds, disable target export, invoke Restore All, or rebuild multiparms from defaults as incidental cleanup.
- Tests may temporarily reduce work-item counts, but must restore the exact prior count, seed, range, target path, and captured/restore state in a guaranteed cleanup step.
- A downstream scoop Wedge that inherits the base random range must keep that inherited contract; do not make it independent merely because its UI is being reorganized.
- When a CTRL parameter is renamed or migrated, update every TOP Target Parameter and captured restore mapping before removing the old control.
- Reorganize and delete TOP parameters only after verifying ownership, live consumers, inherited work-item semantics, and pre/post snapshot differences. Zero or disabled values alone do not prove a field is unused.
- Before saving, fail the edit if any TOP state changed outside the approved change list.

## Apply Domain Z constraints

- TOP Wedges pass sampled work items directly to exports and staged scoop Wedges; do not insert Domain-fit rejection/resampling processors or empty-object checks.
- The SOP solver adjusts effective Source Z first (minimum `-2 m`), effective angle second (maximum material limit), and effective height third (minimum `0.02 m`).
- The solver always emits effective values. Reaching all three limits remains a diagnostic state and does not create an OBJ Error SOP or stop TOP generation.

## Preflight and validate large batches

Before increasing a batch to hundreds or thousands:

1. Save the current derived HIP.
2. Verify Wedge counts, seeds, Target Parameter paths, export enable state, inherited item counts, and output filenames.
3. Confirm output directories exist and free disk space is sufficient.
4. Inspect Local Scheduler total slots and slots per item; choose a concurrency level that leaves the workstation responsive.
5. Prove all requested classes with a small batch, including resampling, staged index inheritance, CTRL restoration, and file readability.
6. Restore the requested final counts without changing the validated seed and path contract.

During a large cook, do not edit `CTRL`, Wedges, seeds, output paths, or scheduler ownership. At completion, report for each class:

- planned work items;
- succeeded, failed, and retried items;
- actual output-file count;
- missing or duplicate indices;
- representative USD validation results.

Do not declare a dataset complete only because nodes are green.
