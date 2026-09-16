# Houdini staged excavation and relaxation

Treat every validation matrix, cook, timing comparison, recook, read-back, screenshot, and preview in this reference as explicit-check mode only. In default edit mode, make the requested change and stop after the smallest necessary safety check.

Use this reference for a bounded sequence of excavation, deformation, erosion, or loading actions where each action changes the state before the next action begins.

## Contents

1. State model
2. Parameter ownership
3. Explicit stage graph
4. Local solve region
5. Stable projection
6. Curvature and edge quality
7. Dependency and cache design
8. CTRL and TOP migration
9. Profiling and diagnostics
10. Validation matrix

## 1. State model

Model action `k` and recovery as a recurrence:

```text
h_0 = input stable surface
h_k = R(S_k(h_(k-1))),  k = 1..N
```

`S_k` is the independently parameterized action and `R` is the shared material behavior. In general:

```text
R(S_N(...R(S_2(R(S_1(h_0))))...)) != R(S_N(...S_2(S_1(h_0))...))
```

Do not combine all excavations and relax only once unless that approximation is explicitly requested. Earlier recovery changes the geometry encountered by later buckets.

For a loader moving from `+Z` toward `-Z`, measure the initial `+Z` entry reference once upstream. Reuse it for all actions when the machine approach is fixed. Do not recompute it from a surface already changed by earlier scoops.

## 2. Parameter ownership

Separate values by owner:

- **Shared fixed geometry:** domain size, bucket width, grid transform, material angle limits, fixed entry reference.
- **Shared material behavior:** repose/stop angle, curvature policy, projection stencil, solver tolerances.
- **Per-action controls:** enable, X offset, penetration height/depth, travel depth, yaw, and any action seed.
- **Per-action diagnostics:** activity bounds, removed-depth extrema, solve-region size, iteration counts, unstable-edge count, and state.
- **Batch randomization:** requested action count and explicitly selected per-action variables. Do not randomize fixed domain or hardware dimensions unless the dataset specification requires it.

Every stage reads only the shared values, its own action values, and the preceding stable surface. It must not reference later-action parameters.

## 3. Explicit stage graph

For a small hard maximum, expand the stages rather than hiding them in one monolithic loop:

```text
stable_0
  -> action_1 -> activity_1 -> cone_1 -> curvature_1 -> projection_1 -> stable_1
  -> action_2 -> activity_2 -> cone_2 -> curvature_2 -> projection_2 -> stable_2
  -> action_3 -> activity_3 -> cone_3 -> curvature_3 -> projection_3 -> stable_3
```

Use a switch after each stage. Select bypass when `action_count < k`; disabled stages must not cook. When the product maximum changes, update the graph, switch expressions, CTRL range, code clamp, diagnostics, TOP schema, and reverse references together.

In HScript parameter expressions, use functions supported by HScript. For integer channels, `ch("../CTRL/action_count")` is valid; do not assume VEX functions such as `chi()` are valid in HScript.

Build or rewire a multi-node graph atomically when the MCP supports dry runs. Validate every changed Wrangle immediately before proceeding.

## 4. Local solve region

Define an action mask `A` from changed depth or an explicit action footprint. Build a compact index only for points that can affect the solve.

Distinguish:

```text
activity region = points materially changed by the action
solve region    = activity region plus stencil/boundary halo
```

The solve halo must be at least as wide as the largest neighbor stencil radius. Expand it further when boundary validation finds unresolved edges. A 24-direction `5 x 5` stencil has radius two cells; three cells is a useful initial engineering value, not a universal constant.

Localizing storage does not guarantee a large speedup. Report:

```text
roi_fraction = solve_point_count / total_point_count
```

If the action width, propagation margin, or physical influence radius spans most of a small grid, the local solver may still approach global cost.

## 5. Stable projection

Let the permitted edge difference be:

```text
a_ij = tan(phi_stop) * d_ij
```

When a supported baseline seam must be preserved, use:

```text
a_ij = max(tan(phi_stop) * d_ij, abs(h_pre_i - h_pre_j))
```

Compute lower and upper graph-cone envelopes:

```text
l_i <- min(l_i, l_j + a_ij)
u_i <- max(u_i, u_j - a_ij)
h_i  = (1 - eta) * l_i + eta * u_i
```

Then apply the ground and pre-action upper bounds. The blend remains within the edge-slope constraint when both envelopes are solved on a region with sufficient boundary context.

Use two projection tiers:

1. Propagate lower and upper envelopes with the 8 immediate grid directions until converged or bounded by a safe iteration limit.
2. Validate with the full final stencil, such as 24 directions, and run only a small bounded number of correction passes when violations remain.

Do not infer stability from a zero-change iteration alone. The acceptance condition is:

```text
unstable_edges_full_stencil == 0
```

within the documented numerical tolerance.

Pairwise cut/fill capacity updates can oscillate or stall around local conflicts. If unresolved pairs persist after many iterations, replace the update with envelope propagation instead of only increasing the iteration count.

## 6. Curvature and edge quality

Curvature relaxation removes cone intersections and faceted ridges; it does not define the material angle. Keep these roles separate:

- curvature strength controls how strongly local curvature is reduced;
- curvature iterations control how long that reduction runs;
- cone fidelity controls adherence to the cone-projected target;
- the material stop/repose angle defines the final free-slope limit;
- free-slope curvature is a diagnostic of the remaining unconstrained shape, not another repose angle.

Run curvature only on compact active points, optionally suppressing negligible mask weights with a documented threshold. Keep floor and pre-action bounds during curvature. If the downstream final projection owns strict slope validity, do not duplicate a full strict projection inside every curvature iteration.

Angular facets can come from an insufficient stencil, a clipped local boundary, or too little constrained curvature. Diagnose those causes separately from increasing blur strength.

## 7. Dependency and cache design

Preserve cache reuse with these rules:

- stage `k` references only stage `k` parameters;
- shared computations are upstream and immutable across actions;
- action-count switches bypass later stages;
- diagnostics downstream of stage `k` do not pull later-stage channels upstream;
- changing action 3 must not dirty stages 1 and 2.

Test reuse by changing one later-action value, cooking the final output, restoring the value, and comparing cook times and node cook states. Measure both the first full cook and the targeted recook.

Houdini profiler timings on a chain can be cumulative. Compare sibling nodes and stage-to-stage deltas; do not sum parent and child cumulative times as independent costs.

## 8. CTRL and TOP migration

When adding, removing, or reducing the action maximum:

1. Add the new CTRL contract and strict count range.
2. Add a defensive code clamp matching the UI hard maximum.
3. Rewire and validate all explicit stages and switches.
4. Migrate TOP/Wedge entries to the current CTRL paths.
5. Read back every target channel, type, range, enable/export state, and captured/restored value.
6. Inspect reverse references, then remove deprecated actions and controls.

A TOP parameter with the right display name but an empty or stale target channel is broken. Audit mappings, not names.

Organize batch parameters in this order:

```text
shared deterministic domain and hardware controls (kept on CTRL)
action count
per-action requested/random variables
shared relaxation and detail variables
```

Keep every action independently sampled when the specification requires independent scoops. Preserve explicit seeds and record realized values.

## 9. Profiling and diagnostics

Profile before changing the algorithm. Record grid resolution, active and solve counts, ROI fraction, stage timings, and final validation counts.

Expose or record at least:

```text
action_count
active_point_count_k
solve_point_count_k
roi_fraction_k
fast_iterations_k
polish_iterations_k
unstable_edges_k
constraint_conflicts_k
relaxation_state_k
```

Treat unusually large ROI fraction, maximum-iteration exits, unresolved edges, and envelope conflicts as diagnostic states rather than silent success.

## 10. Validation matrix

Validate through Houdini MCP after the complete synchronized edit:

| Case | Required evidence |
|---|---|
| Count 0 | All action stages bypass; input surface preserved |
| Count 1 | Stage 1 cooks; later stages bypass; full-stencil unstable edges are zero |
| Maximum count | Every enabled stage reports a stable result |
| Independent actions | Changing action `k` changes its stage without rewriting earlier action parameters |
| Cache reuse | Later-action edit reuses earlier stages; targeted recook timing recorded |
| ROI boundary | No unstable edge or visible ridge at the solve-region boundary |
| TOP mapping | Count and every per-action target channel read back correctly |
| Restore | Original CTRL values are restored before saving |

Also verify network errors/warnings, VEX compilation, switch selections, output/display node, final bounds, finite geometry, derived-scene path, and a versioned viewport preview.
