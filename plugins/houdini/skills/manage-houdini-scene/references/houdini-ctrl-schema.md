# Houdini CTRL schema

Validation, cooking, complete rescans, temporary test values, and read-back steps in this reference run only after an explicit user checking request. Without one, preserve authored state, make the requested edit, perform only the smallest safety check, and stop.

Use the existing interface style when it is already clear. Otherwise organize generator controls with this schema.

## Folder order

| Folder | Contents |
|---|---|
| Main Shape | requested height, repose angle, primary mode |
| Source | source type, position, length, radius, orientation, source seed |
| Domain & Constraints | X/Z extents, maximum `+Z` edge, physical limits, constraint policy |
| Shape Variation | multi-peak count, skeleton bend, height variation, blend width |
| Surface Detail | downstream noise, erosion, scatter, material detail |
| Randomization | master seed, enable switches, reproducible realized values |
| Diagnostics | effective values, support distance, margin, state and warnings |

Keep walls and excavation in their own downstream folders rather than mixing them into `Main Shape`.

For a dirt-pile generator, keep the first surface-detail interface compact and physically coupled:

| Parameter | Meaning |
|---|---|
| `detail_enable` | Exact bypass; off must reproduce the macro surface |
| `detail_strength` | Global multiplier after all physical caps |
| `detail_seed_offset` | Added to the profile seed; must not alter macro sources |
| `detail_slope_variation` | Maximum mesoscopic local slope variation in degrees |
| `detail_scale_ratio` | Main feature wavelength relative to the ideal pile radius |
| `detail_anisotropy` | Downslope/cross-slope correlation ratio |
| `detail_slide_amount` | Sparse paired erosion/deposition strength |
| `detail_slide_count` | Number of deterministic sparse slide events |
| `detail_streak_amount` | Fine downslope streak residual |
| `detail_repose_margin` | Small guard margin above the effective material angle |

Do not duplicate effective pile height or repose angle inside `Surface Detail`; consumers read upstream effective attributes. Do not expose geometry-scale grain controls below two to three mesh spacings.

Calibrate geometry detail against both physical slope budget and viewport readability. At a medium-resolution pile grid, a default residual of only about 1 mm is mathematically non-zero but visually ineffective. A useful visible preset normally targets broad residuals around 1–3 cm, with sparse slide grooves allowed to approach roughly 2–6 cm, while retaining the repose guard. With `A <= lambda*tan(delta_phi)/(2*pi)`, local slope variation around 1–2 degrees is a subtle preset; 4–7 degrees is the practical visible range. Never compensate by entering values such as 100: expand and document the effective CTRL range instead.

When the user explicitly requests strongly exaggerated geometry noise, the same controls may expose a named artistic range without changing the macro function: `detail_strength` up to 10, local slope variation up to 20 degrees, slide/streak multipliers up to 3, and a repose-guard margin up to 30 degrees. Treat values beyond the physically restrained range as an intentional art-direction override. Keep the exact bypass, slope alignment, crown/toe mask, deterministic seed, and residual-only guard invariants even in this mode.

## Naming

- Use stable lowercase snake-case internal names.
- Prefix requested controls only when ambiguity exists: `profile_height`, `repose_angle`.
- Prefix computed read-only values with `effective_` or `computed_`.
- Prefix diagnostic states with `constraint_` or `diagnostic_`.
- Include the axis in bounds: `domain_width_x`, `max_edge_z`, `source_center_z`.
- Do not expose two requested controls for the same boundary. If Domain Size Z is the maximum `+Z` pile edge, use the domain value directly and keep only a derived allowed-edge diagnostic after margin.
- Include `_ratio` only for normalized values and state the reference quantity in help text.
- Use `_deg` only if the internal name must disambiguate units; the UI label should show `°` or say `Degrees`.

## Parameter contract

Every user-facing parameter must define:

| Field | Requirement |
|---|---|
| Internal name | Stable and unique |
| Label | Human-readable and unit-aware |
| Type | Float, integer, toggle, menu, vector, ramp, or string |
| Default | Valid for the default scene |
| Soft range | Useful artistic range |
| Hard range | Safe physical or numerical range |
| Unit | Metres, degrees, ratio, count, or unitless |
| Owner | CTRL request, effective solver, diagnostic, or implementation |
| Consumers | Exact node/parameter or attribute paths |
| Help | Effect, coupling, and clamp behavior |

Use `assets/templates/houdini-ctrl-parameter-spec.csv` to prepare or audit this contract.

## Coupled controls

Expose requested values in their semantic folders and mirror effective read-only values in `Diagnostics`:

```text
Main Shape/profile_height          requested
Main Shape/repose_angle            requested
Domain & Constraints/domain_size_z requested domain and +Z boundary
Diagnostics/effective_height       read-only
Diagnostics/effective_angle        read-only
Diagnostics/support_distance       read-only
Diagnostics/constraint_state       read-only
Diagnostics/constraint_margin      read-only
```

Do not disable a requested control merely because it is currently constrained; the user must be able to move it back into a valid region. Explain the current clamp through diagnostics.

## Preserve authored parameter state

Before reorganizing or editing `CTRL`, snapshot the affected parameters' raw and evaluated values, expressions and language, Ramp definitions, seeds, keyframes, tuple values, locks, disabled state, defaults, ranges, help, and folder/order metadata. Preserve parameters outside the requested change exactly.

- Do not interpret `0`, an empty string, a disabled toggle, or an unselected menu branch as unused.
- Do not clear a folder and recreate its controls from defaults merely to improve layout.
- Reordering folders or relabeling controls must not change internal names, values, expressions, animation, or consumer paths unless that migration is explicitly part of the task.
- When a template-group rebuild is unavoidable, clone existing definitions and restore all compatible authored state before validation.
- Temporary test values must be restored from the snapshot in a guaranteed cleanup step; “Revert to Defaults” is not restoration.
- Compare the post-edit state to the snapshot and treat every unexplained difference as an error.

Continue to govern the interface while preserving it. Review each affected parameter for semantic ownership, unique purpose, naming, unit, useful range, grouping, and actual consumers. Consolidate duplicates and remove obsolete controls only through the safe migration sequence below.

## Safe deletion and migration

1. Inspect SOP/VEX references, channel and `detail()` expressions, TOP Target Parameters, export nodes, scripts, presets, and captured restore values.
2. Add the replacement parameter without disturbing the old one.
3. Copy compatible values, expressions, ramps, keyframes, locks, ranges, help, and seed behavior.
4. Wire every consumer to the replacement and read the paths back.
5. Cook and validate using the replacement, including TOP restoration behavior where applicable.
6. Prove that no reverse reference or restore mapping still targets the old parameter.
7. Remove the old parameter and record the deletion and any intentional compatibility break in the change record.

Do not silently repurpose an old parameter name for a different unit or meaning.

## Obsolete-model cleanup

After replacing or deleting a mathematical model, solver, or node stage:

1. Inventory its former requested controls, diagnostics, folders, SOP/VEX reads, channel and `detail()` expressions, TOP/Wedge targets, exports, scripts, presets, and restore mappings.
2. Classify each item as a live control, a useful diagnostic, or obsolete. A useful diagnostic must read an attribute produced by the current cook chain; a value of zero from a missing producer is stale, not valid.
3. Delete an obsolete control only after proving zero live consumers. Delete empty folders created by the cleanup.
4. Rewire useful diagnostics to the current producer, preserve their read-only state, and verify the evaluated value against the source attribute.
5. Relabel active controls whose UI wording names the retired algorithm, while retaining stable internal paths unless a synchronized migration is required.
6. Re-scan the complete scene after cleanup. Fail the edit if any parameter or expression still targets a missing node, missing parameter, missing attribute, or retired model path.
7. Cook the supported operating modes, restore authored CTRL/TOP values, and record every deletion, rewire, and label-only change.
