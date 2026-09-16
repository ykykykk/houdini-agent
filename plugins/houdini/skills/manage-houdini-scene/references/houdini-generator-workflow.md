# Houdini generator workflow

All validation matrices, cooks, read-backs, screenshots, and visual checks in this reference are executed only when the user explicitly requests checking. Otherwise they are user-run acceptance guidance, except for the smallest check needed to avoid destructive, data-loss, serious configuration, or security risk.

Use this workflow for changes to procedural generators, especially SOP networks with Wrangles and a central `CTRL` node.

## Contents

1. Change model
2. Pre-edit audit
3. Parameter ownership
4. Coupled constraints
5. VEX and node changes
6. CTRL synchronization
7. Validation matrix
8. Dirt-pile conventions
9. Completion record

## 1. Change model

Treat a generator as one synchronized system:

```text
CTRL requested parameters
        ↓
constraint solver / effective detail attributes
        ↓
source geometry and grids
        ↓
profile VEX and shape nodes
        ↓
boundary, wall, excavation, and detail stages
        ↓
display/output node and diagnostics
```

A change is incomplete if code works but the `CTRL` interface, references, diagnostics, or downstream nodes remain stale.

## 2. Pre-edit audit

Before mutation, record through Houdini MCP:

- connection state and active HIP path;
- target subnet or SOP network path;
- current display/render/output node;
- target node type, inputs, outputs, parameters, expressions, and errors;
- all nodes on the effective cook path;
- reverse references to parameters being changed;
- current `CTRL` folders, parameter names, labels, types, defaults, ranges, expressions, and values;
- source-grid size and transform, geometry bounds, units, and up axis;
- the current requested and effective values used by the cooked output.

### Parameter-preservation baseline

Before the first write, capture the state of every `CTRL` and TOP parameter in the affected dependency cone. Record both raw and evaluated values so expressions are not flattened into numbers. Include:

- parameter definitions, folders, tuple components, menu tokens, defaults, soft/hard ranges, help, locks, disabled state, and spare-parameter order;
- expressions and expression language, keyframes, Ramp keys/interpolation, seeds, and string paths;
- TOP Wedge count, seed, attribute name/type, random mode and range, Target Parameter, enable/export toggle, captured value, and restore value;
- the current display/output node, active take, and any parameter overrides that can change which value is authoritative.

Treat this snapshot as a preservation contract:

- write only parameters named by the intended change;
- do not use reset-to-default, clear, Restore All, bulk spare-parameter replacement, or folder reconstruction as a shortcut;
- if rebuilding a parameter template group is unavoidable, clone the existing templates and reapply every compatible authored state before cooking;
- wrap temporary validation edits in guaranteed restoration and restore the exact raw state, not the default or merely the evaluated number;
- fail validation when the post-edit snapshot contains an unexplained difference.

For a non-trivial change, create a change record:

```powershell
pwsh <skill-root>/scripts/New-HoudiniChangeRecord.ps1 `
  -OutputPath work/houdini-change.md `
  -ScenePath Dirt.hip `
  -NetworkPath /obj/dirt_pile_generator1 `
  -ChangeName "Constrain pile depth"
```

## 3. Parameter ownership

Assign one owner to every value:

- **Requested control**: user-authored value on `CTRL`.
- **Effective control**: constrained value computed once by an upstream solver.
- **Derived diagnostic**: read-only value such as support radius, boundary status, or clamp reason.
- **Implementation constant**: non-artistic invariant kept in code with units and rationale.

Do not let multiple nodes independently clamp the same value. Downstream nodes must read the effective value from the same source, preferably detail attributes such as:

```text
requested_height
requested_repose_angle
effective_height
effective_repose_angle
constraint_state
constraint_margin
```

Use stable state codes and a companion string when possible:

| Code | Meaning |
|---:|---|
| 0 | unconstrained |
| 1 | Source Z adjusted |
| 2 | angle adjusted after Source Z reached its limit |
| 3 | height reduced after the angle reached its limit |
| 4 | all limits reached; diagnostic only |
| 5 | no source events |

## 4. Coupled constraints

Use a deterministic one-way solve, never reciprocal channel expressions.

For a pile constrained by the maximum `+Z` edge position:

1. Read requested Source Z, height, and repose angle.
2. Clamp both to physical hard limits.
3. Compute available depth from the source to the `+Z` boundary in the actual profile metric.
4. Evaluate whether the requested pair fits.
5. If it does not fit, move effective Source Z toward negative Z, down to `-2 m`, while preserving requested height and angle.
6. If it still does not fit at `-2 m`, increase the effective repose angle while preserving requested height.
7. If the required angle exceeds the material maximum, set the angle to its maximum and reduce effective height, down to `0.02 m`.
8. Emit effective values, state, margin, and support distance. Reaching all limits is diagnostic and must not interrupt generation with an Error SOP.
9. Make source grids, profile VEX, deletion, masks, Ramp boundaries, and diagnostics consume those effective values.

The exact support equation must match the active profile. For the exponential crown-relaxation profile:

```text
F(d, xi) = d - xi * (1 - exp(-d / xi))
h(d)     = H - tan(phi) * F(d, xi)
```

At boundary distance `D`, the pair fits when:

```text
H <= tan(phi) * F(D, xi)
```

If `xi` depends on `H / tan(phi)`, solve the coupled equation numerically with bounded iterations and explicit convergence/fallback behavior. Do not use the ideal-cone radius when the profile function is not an ideal cone.

Reverse adjustment must be stateless: reducing height or increasing available depth must allow the effective angle to return toward the requested angle. Never write effective values back into requested controls during cooking.

## 5. VEX and node changes

- Keep requested-to-effective constraint solving upstream from geometry generation.
- Keep large-shape profile logic separate from walls, excavation, relaxation, and surface detail. For multi-source piles, also separate candidate-envelope construction from seam/toe finalization.
- Expose artistic or physically calibrated values on `CTRL`; keep only genuine invariants in code.
- Give every random branch an explicit seed and output or record the realized parameters.
- Add comments for equations, units, coordinate conventions, attribute contracts, and fallback behavior.
- After each Wrangle code change, run VEX validation immediately and stop on failure.
- When the user limits the fix to one node, diagnose and measure that node's cooked output before inspecting downstream geometry. Do not hide a profile discontinuity with a later clip, remesh, or boundary deformation.
- For envelope artifacts, inspect the transition predicates as carefully as the blend formula. A finite correction switched off by `q2 > 0`, a mask threshold, or deletion can create a near-vertical seam even when every individual source profile has a valid repose slope.
- After structural changes, reconnect deliberately, preserve bypass/display state, then lay out and annotate the network.
- For surface detail, compute the downhill frame from macro normals before changing height. Build mesoscopic undulation, sparse erosion/deposition events, and repose guarding as inspectable stages; do not hide all three policies in one generic noise Wrangle.
- A repose guard must be residual-only: when the requested detail delta is zero, output the exact macro position even if a supported wall, seam, or toe violates the free-slope test.

## 6. CTRL synchronization

For every parameter change in code or nodes, perform all applicable operations in the same edit:

- create, update, move, or remove the corresponding `CTRL` parameter;
- update every channel or attribute reference;
- preserve compatible values, expressions, ramps, seeds, and keyframes;
- add units, help text, strict ranges, and sensible defaults;
- separate requested controls from read-only effective values and diagnostics;
- remove obsolete controls only after reverse-reference inspection;
- verify the cooked output uses the new parameter rather than a hidden default or old path.

Read `houdini-ctrl-schema.md` for folder structure and naming.

Parameter preservation and cleanup are separate duties. Preserve all unrelated authored state while still reviewing whether each affected control has one clear owner, unique meaning, correct unit/range, semantic folder, and live consumer. A zero, empty, disabled, or currently unselected value is not evidence that a parameter is obsolete. For every removal or merge, create and wire the replacement first, copy compatible authored state, update SOP/VEX/expression/TOP/export/script consumers, validate the cooked result, prove zero reverse references, then remove the old definition. Record every intentional value change and deletion.

## 7. Validation matrix

Test at least these cases through MCP, reading parameters and geometry back after each cook:

| Case | Expected result |
|---|---|
| Default | No new errors; requested equals effective when unconstrained |
| Height increase within domain | Height changes; angle stays requested |
| Height reaches boundary | Source Z decreases first; height and angle remain requested |
| Source Z reaches -2 m | Angle increases; height remains requested |
| Angle maximum reached | Effective height reduces; edge remains inside boundary when geometrically possible |
| Angle adjusted in reverse | Effective pair recomputes and releases old clamping |
| Boundary expands | Effective values recover toward requested values |
| Source outside/at boundary | Explicit impossible state; no NaN or exploding geometry |
| Minimum height/angle | Valid finite geometry and diagnostics |

Also verify:

- network and node error state;
- output bounds and expected `+Z` edge;
- masks, deletion, source grid, and Ramp alignment;
- display/output node and viewport appearance;
- requested values are restored after testing.
- a pre/post `CTRL` and TOP snapshot diff contains only the approved parameter-contract changes.

## 8. Dirt-pile conventions

- Read `dirt-pile-generator-model.md` before changing the pile function, source generator, domain controls, or related `CTRL` folders.
- Build the low-frequency shape from a distance envelope with repose-angle control.
- Use multiple spatially correlated sources or curved source skeletons for multi-peak piles; do not fake the macro shape with high-frequency noise.
- Use `max` or a bounded blend for source envelopes; do not sum overlapping piles unconditionally.
- Treat seam behavior as an explicit policy: slope continuation lets a compact smooth maximum reach its own shared toe and may extend the footprint slightly; footprint locking fades at the original support and does not preserve the continued seam slope. Never mix the two policies implicitly.
- Keep crown relaxation localized and use the same support equation for generation, deletion, and boundary constraints.
- Treat walls as downstream clipping or solver boundaries unless the task explicitly requires wall-aware flow.
- When the pile domain changes, synchronize `pile_source_grid`, `ramp_edge1`, clipping/boundary nodes, source geometry, and the `CTRL` X/Z extent controls.
- Put mesoscopic surface detail after macro normals and before boundary/floor processing. Tie feature amplitude to a local slope-angle budget, align long correlations downhill, pair erosion with deposition, and keep sub-grid grain texture out of the geometry stage.

## 9. Completion record

Before saving, record:

- original and derived HIP paths;
- changed nodes and parameter paths;
- created, renamed, and removed controls;
- requested/effective attribute contract;
- VEX validation and network verification results;
- validation-matrix results;
- viewport or render evidence;
- original values restored before delivery;
- any host validation that was not performed.

## 10. Batch randomization ownership

When the user asks to move randomization into Task/TOPs, do not rewrite deterministic SOP controls as `rand()` expressions. Build a native Wedge TOP before the output processor, expose explicit ranges there, and use Target Parameter push overrides so the source HIP and CTRL remain manually usable.

Before cooking an external ROP Geometry work item, save a derived HIP containing the TOP network. Use a fixed Wedge seed, a pre-existing output directory, and a unique PDG attribute expression in every string output parameter. In Houdini string parameters the attribute must be evaluated with HScript backticks, for example ``pile_`@pdg_index`.bgeo.sc``; plain `@pdg_index` is literal text and makes multiple work items collide. Prove the setup with two work items before restoring the requested batch count. Compare output files and read representative CTRL parameters after cooking to verify both variation and restoration.
