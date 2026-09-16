# Dirt-pile generator model

The validation cases, sample cooks, coverage runs, geometry comparisons, and visual inspections below are optional user-run checks by default. Execute them only when the user explicitly asks to check, validate, test, audit, confirm, or recheck, apart from the smallest safety check required before a destructive or high-risk operation.

Use this reference for Houdini dirt-pile generators, including projects that use nodes such as `dirt_pile_generator1` and `pile_profile_offset`. Resolve actual node and parameter paths from the consuming project before applying the model.

## Contents

1. Scope and layer order
2. Unified macro-shape function
3. Strict source modes and multi-peak piles
4. Profile terms
5. Long-term peak relaxation
6. Physically meaningful randomization
7. Domain and boundary controls
8. Height-angle-boundary solve
9. CTRL layout
10. Implementation invariants
11. Validation cases

## 1. Scope and layer order

Keep the generator layered:

```text
discrete source peaks and deposition history
→ repose-angle macro profile
→ source-envelope blending
→ domain and wall clipping
→ excavation and repose relaxation
→ medium-frequency slide traces
→ fine surface and material detail
```

The base function handles low-frequency pile shape only. Do not put walls, bucket cuts, avalanche simulation, or high-frequency noise into `pile_profile_offset` unless the architecture is explicitly redesigned.

## 2. Unified macro-shape function

For source sample `j`, use:

```text
r_j(x) = |M_j (x - s_j)|
R_j    = H_j / tan(phi_j)

F(r; xi, kappa, R)
       = r - xi * (1 - exp(-r / xi))
         + kappa * r² / (2(R + r))

q_j(x) = H_j - tan(phi_j) * F(r_j; xi_j, kappa_j, R_j)
```

The final low-frequency height is the positive part of a compact-support settled envelope of the strongest source candidates:

```text
h(x) = P_delta(B_omega(q_(1), q_(2)))
```

where `q_(1) >= q_(2)` are the highest two candidates.

The minimum model is recovered with one point source, `xi = 0`, `kappa = 0`, `delta = 0`, and no envelope blend:

```text
h(x) = max(0, H - tan(phi) * distance(x, source))
```

This is the repose-angle distance envelope inspired by steady-sandpile/Eikonal models. The exponential term is an engineering form of localized crown relaxation. The bounded rational term represents weak whole-slope curvature. Do not use the older unbounded `kappa*r²/(2R)` term: for negative `kappa` it eventually reverses the distance derivative, so a profile can cross zero and reappear as a detached outer island. Deleting zero-height points then turns that island into thin triangular fins.

## 3. Strict source modes and multi-peak piles

The generator exposes exactly three mutually exclusive modes. Do not overload one mode with hidden point-cluster, ridge-sample, path-count, or flat-region semantics.

| Mode | `profile_source_type` | Source contract |
|---|---:|---|
| Single Peak | 0 | Exactly one source at center. Ignore peak count, spread length, area width, spacing variation, and multi-peak height variation. |
| Line Multi-Peak | 1 | `profile_peak_count` distinct deposition peaks distributed along one low-frequency curved line. Minimum 2, maximum 24. |
| Area Multi-Peak | 2 | `profile_peak_count` distinct deposition peaks distributed in a finite oriented 2D rectangle. Minimum 2, maximum 24. |

`profile_height` is the actual maximum realized source height. One deterministic dominant peak must equal it. Secondary peaks may only be lower by `profile_height_variation`; randomization must never silently raise the final crown above the requested/effective height.

All realized peaks carry at least:

```text
source_height
repose_angle
peak_relaxation
slope_curvature
peak_id
seed
```

### Line Multi-Peak

Place the `N >= 2` peaks along one curve:

```text
s_j = center
    + L * (t'_j - 1/2) * tangent
    + normal * curve_offset(t'_j)
```

Use only one to three low-frequency bend modes for `curve_offset`. Do not generate a dense continuous ridge. The visible crest must arise from overlapping finite peaks, so gaps and saddles remain possible.

Do not leave peak spacing perfectly uniform. Remap the normalized peak parameter with a deterministic low-frequency density field:

```text
t' = t
   + a1/(2pi) [cos(p1) - cos(2pi t + p1)]
   + a2/(4pi) [cos(p2) - cos(4pi t + p2)]

a1 = 0.72v
a2 = 0.28v
0 <= v <= 0.65
```

This is the integral of `dt'/dt = 1 + a1 sin(2pi t+p1) + a2 sin(4pi t+p2)`. Because `a1+a2 <= 0.65`, the derivative remains positive: peaks never cross or reverse, both endpoints remain fixed, and spacing varies smoothly instead of looking like a regular comb. Use `v = 0.25 ... 0.45` for most natural line piles.

### Area Multi-Peak

Distribute exactly `N >= 2` peaks through an oriented rectangle of length `profile_source_length` and half-width `profile_source_radius`. Use a deterministic low-discrepancy sequence with seed phase offsets, then optionally apply a bounded low-frequency warp. Do not arrange peaks in rows, a Cartesian grid, or several equally spaced parallel lines.

Area width exists only in realized source coordinates:

```text
s_j = center
    + length * (u_j - 1/2) * tangent
    + 2 * area_half_width * (v_j - 1/2) * normal
r_j(x) = distance(x, s_j)
```

Never subtract `profile_source_radius` from `r_j`; doing so creates a hidden flat platform and double-counts width in the boundary predictor. The broad top is the envelope of finite peaks, short connecting ridges, and saddles. It is not a pure flat region.

### Shared material and merge rules

Use one material-level repose angle plus a small correlated spatial offset field in multi-peak modes. Neighboring peaks do not receive independent full-range random angles. Single mode uses the exact material angle with no per-peak variation.

Every discrete peak is its own deposition event. `Peak Merge / Long-term Relaxation` represents finite-time surface transport caused by persistent vibration, wind disturbance, shallow avalanches, and small repeated spillage. It is not a peak-height interpolant and must not lock the original crown points. Increasing it may lower local peaks and raise saddles, but it must retain the broad low-frequency pile shape, keep X/Z fixed, pin the toe band, remain below `profile_height`, and avoid creating an exact fitted plane.

Do not regenerate implicit sources independently in the profile generator and +Z boundary predictor. Build one explicit `pile_event_specs` point stream, then connect that same stream to both consumers. Each point records its world-space source position plus normalized descriptors such as height ratio, correlated repose-angle field value, crown-relaxation scale, curvature offset, event id, mode, seed, and dominant-event flag. Boundary solving may change effective height and angle, but it must not silently move the deposition events.

## 4. Profile terms

### Crown relaxation

```text
F_crown(r, xi) = r - xi * (1 - exp(-r / xi))
```

At the source, the crown slope is zero. Away from the crown, the slope approaches `tan(phi)`. Prefer:

```text
xi = 0.02R … 0.10R
```

Allow `0` for an ideal sharp cone. Avoid making `xi` an unrelated world-space random value; derive it from the local reference radius.

### Weak whole-slope curvature

Use only when needed:

```text
kappa = -0.03 … 0.06
```

Keep it close to zero. It is not a replacement for source history and must not turn the pile into a rubber-like blob.

### Toe blend

Use a small smooth positive part:

```text
P_delta(z) = 0                              when z <= 0
           = delta * (2u² - u³), u=z/delta when 0 < z < delta
           = z                              when z >= delta
```

Prefer:

```text
delta = 0.005H … 0.02H
```

The cubic is the established generator behavior: it preserves the raw profile above the toe band and gives the contact a horizontal C1 tangent. Apply it after the hard multi-source envelope and before long-term relaxation so every source uses one common ground-contact rule. If a future task explicitly requires a strict no-slope-amplification toe, use a separately named slope-safe function rather than silently changing this default. The same final zero crossing must drive height, footprint deletion, masks, and diagnostics.

## 5. Long-term peak relaxation

Do not sum all candidate heights; overlap would create artificial mass and excessive height. Start from the hard maximum of the candidate envelopes, apply the common toe function, then relax the resulting scalar height field as a separate stage.

Use a finite-time, mobility-masked diffusion model:

```text
partial_t h = div(D M(h/H) grad(h))
h(0)        = P_delta(max_j(q_j))
0 <= h(t) <= H
```

`M` is a smooth mobility mask that is zero at the ground-contact band and approaches one above the lower slope. In a regular mesh, use symmetric edge-length-weighted Laplacian steps on a scalar height attribute; never blur `P`, because that shrinks X/Z and the footprint. The finite solve time is a screen: it removes peak-scale modes while retaining the low-frequency macro form. A repose-angle projection may follow if a spatially varying mobility or downstream edit creates an over-steep edge.

`settling` controls effective diffusion time:

```text
0.0 = exact fresh hard-envelope bypass
0.35 … 0.55 = ordinary aged pile; ridges soften and saddles rise
1.0 = strong long-term relaxation; local peaks may disappear into a broad curved cap
```

The discrete update is `h_i^(n+1) = h_i^n + lambda M_i sum_j w_ij(h_j^n-h_i^n)`, with `0 <= lambda <= 0.5` on the regular grid. Use a soft toe mask to avoid a hard transition ring. Limit the iteration count and step size so full strength remains a curved low-pass result instead of the infinite-time horizontal equilibrium. Single-peak mode is an exact bypass for this multi-peak control.

## 6. Physically meaningful randomization

Randomness belongs primarily to source position and deposition history, not the final surface.

| Parameter | Preferred range |
|---|---:|
| Material repose angle | mostly 32°–37°, broad safety range 28°–40° |
| Correlated within-pile angle variation | usually ±0.5°–1.0°, hard maximum ±1.5° |
| Main height | commonly 1.5–4.5 m, broad working range 0.5–6 m |
| Peak count | Single: forced to 1; Line/Area: 2–24 |
| First bend amplitude | 0.03R–0.12R |
| Second bend amplitude | 0–0.05R |
| Third bend amplitude | 0–0.02R |
| Low-frequency height variation | 0.03H–0.12H |
| Local deposition peak | 0.05H–0.25H |
| Crown relaxation | 0.02R–0.10R |
| Slope curvature | -0.03–0.06 |
| Peak merge / settling | 0.35–0.55 typical, 0–1 hard range |
| Toe blend | 0.005H–0.02H |

Use one material-level repose angle with a small shared low-frequency spatial offset field. Nearby peaks must sample correlated offsets from the same field; do not independently randomize each peak across the full material range. Use a correlation length on the order of the pile radius or source extent, not one random value per source sample.

Use explicit seeds at the generator and source levels. Output or record all realized source positions, heights, angles, and shape parameters so the pile can be reproduced.

Avoid broad randomization of a global exponent `gamma`, p-norm, or local X/Z metric scales as the primary realism control. These parameters change the whole slope without a clear deposition mechanism and can break the physical meaning of the repose angle. Keep the horizontal distance isotropic; create asymmetry through correlated peak positions, a curved line distribution, area scatter, height variation, crown relaxation, and deposition history.

## 7. Domain and boundary controls

The pile's square/rectangular working domain is shared infrastructure, not an isolated grid parameter.

Expose at least:

```text
boundary_x_width
boundary_z_depth
boundary_edge_setback
boundary_edge_slope_width
```

The current `dirt_pile_generator1` convention is a positive rectangular domain:

```text
X = 0 … boundary_x_width
Z = 0 … boundary_z_depth
```

On the ZX-oriented Grid SOP, `sizex` is X size and `sizey` is Z size. Set Grid center X/Z to half of those sizes.

Synchronize these controls with:

- `pile_source_grid` dimensions and transform;
- `ramp_edge1` endpoints or Ramp-driving expressions;
- source sampling limits;
- deletion and clipping nodes;
- boundary masks and downstream wall clipping;
- diagnostic domain bounds.

`boundary_z_depth` is both the Grid Z size and the sole maximum permitted `+Z` pile-footprint position. Do not expose a second maximum-edge control for the same boundary. The solver uses `boundary_z_depth - profile_boundary_margin` as the allowed edge. `boundary_edge_setback` and `boundary_edge_slope_width` are independent: the former retreats the centre of the rounded front toward positive `Z` while the X-side endpoints remain at `Z=0`; the latter is the minimum inward X landing width for a slope-safe side toe. The setback is a boundary-shape offset, not physical wall thickness. Keep both positive on `CTRL` and clamp generated X/Z coordinates to the positive domain.

In the positive-domain convention, implement front-edge setback with an order-preserving remap, never by subtracting an offset and clamping several grid rows to `Z=0`. The subtract-and-clamp form collapses distinct points, creates overlapping near-zero-area faces, and appears as triangular tearing in the viewport. For a rounded setback mask `m(x)` and `s = boundary_edge_setback`, use a local front strip:

```text
front_z(x)      = s * (1 - m(x))
transition_end  = 2s
z'              = lerp(front_z(x), transition_end, z / transition_end)
                  when 0 <= z < transition_end
z'              = z otherwise
```

Here `m=1` at the X sides and `m=0` in the interior, hence the side endpoints remain at `Z=0` and the centre retreats by `s`. Because `0 <= front_z <= s`, the minimum derivative inside the strip is `1/2`; rows cannot cross or collapse. Positions at and beyond `2s`, including the maximum `+Z` boundary, remain unchanged. Clamp `s < 0.5 * boundary_z_depth` and treat `s=0` as the identity mapping.

Never clip a free pile surface at non-zero height. At each open domain boundary impose `h <= tan(phi) * d_boundary`. For a smooth landing with width `w`, use the C1 cap `h_cap = tan(phi)d^2/(2w)` for `d<w`, followed by `h_cap = tan(phi)(d-w/2)`. Its contact derivative is zero and its maximum derivative is the repose slope. Apply the cap to both the curved front and the X sides, and preserve the exact zero-height contact row during deletion; deleting that row exposes the next non-zero row and recreates a steep open edge.

The former local cubic positive part `delta(2u^2-u^3)` has a maximum derivative of `4/3`, so it can steepen the toe even though it is C1. Prefer `P(raw)=raw-delta(1-exp(-raw/delta))`, optionally normalized at `H` to preserve the requested crown. Its derivative starts at zero and never exceeds one before the small height normalization.

Use isotropic horizontal Euclidean distance in the profile and boundary predictor so the repose angle retains one physical meaning in every direction.

## 8. Height-angle-boundary solve

Keep separate requested and effective values:

```text
profile_height              requested
repose_angle                requested
source_center_z             requested
effective_height            computed
effective_repose_angle      computed
effective_source_center_z   computed
boundary_z_depth            requested domain and +Z boundary
constraint_state            computed
constraint_margin           computed
```

Use this fixed priority for every request combination:

1. Preserve requested height and angle; move effective Source Z toward negative Z until the pile fits or Source Z reaches `-2 m`.
2. At `-2 m`, preserve requested height and increase effective angle only as much as needed, stopping at the configured maximum repose angle.
3. At the maximum angle, reduce effective height only as much as needed, stopping at `0.02 m`.
4. Always emit the resulting effective parameters. If all limits are reached, retain a diagnostic state but do not interrupt generation with an Error SOP or TOP rejection/resampling node.

When decreasing requested angle, apply the same solve from scratch. A lower requested angle may require a lower effective height when the maximum edge is fixed. Increasing the requested angle or decreasing height must release prior clamping when possible.

For the relaxed profile, a pair fits at available metric distance `D` when:

```text
H <= tan(phi) * [D - xi * (1 - exp(-D/xi))
                 + kappa * D²/(2(R + D))]
```

If `xi` or `R` changes with the unknown effective values, solve angle and height with bounded bisection and a safe finite fallback. Recompute from requested values on every cook so reversing Source Z, angle, height, or Domain Z releases earlier adjustments.

Never implement this with height and angle channel expressions that point at each other.

## 9. CTRL layout

Recommended pile-specific controls:

| Folder | Parameters |
|---|---|
| Main Shape | requested height, requested repose angle, strict source mode |
| Source | center X/Z, multi-peak spread length, Area half-width, rotation, source seed |
| Domain & Constraints | X size, Z size / maximum `+Z` edge, edge setback, extra edge-slope width, min/max repose angle, policy |
| Shape Variation | peak count (2–24 for multi-peak modes), line spacing variation, distribution curvature, secondary-peak height variation, correlated repose variation, crown relaxation, safe slope curvature, merge/settling, toe blend |
| Downstream Effects | walls, excavation, relaxation, detail toggles |
| Diagnostics | effective height/angle, support distance, predicted edge, margin, state, realized seed |

Remove obsolete or duplicate controls only after inspecting reverse references. Preserve compatible ramps, expressions, keyframes, and current values during migration.

## 10. Implementation invariants

- Height generation, support-radius diagnostics, deletion, and masks use the same profile equation.
- Boundary constraints and profile generation both use isotropic horizontal Euclidean distance.
- Every downstream shape node reads effective height and angle, not requested values.
- Randomization is deterministic and records realized parameters.
- Source modes are exactly `0 Single Peak`, `1 Line Multi-Peak`, and `2 Area Multi-Peak`; no legacy cluster/region submodes remain.
- Single mode always realizes one centered source. Multi-peak modes clamp peak count to `2..24` in CTRL, profile generation, and boundary prediction.
- `profile_height` is the realized crown ceiling: one dominant source equals it and every secondary source is less than or equal to it.
- Multi-source envelopes use a hard max followed by finite-time scalar-height diffusion, not unconditional addition or a peak-height fit.
- All peaks share one material repose angle and one deterministic low-frequency offset field; neighboring sources never receive independent full-range angles.
- Peak settling never protects or pins crown points. It lowers peaks and raises saddles through finite-time diffusion while a soft mobility mask pins only the toe band.
- Blur a scalar height attribute and then write only `P.y`; never smooth the full `P` vector.
- Line uses a monotonic low-frequency spacing remap so peak order is preserved while spacing is nonuniform.
- Area uses a seeded low-discrepancy 2D scatter, not regular rows or parallel paths.
- Area half-width comes from finite source positions and is never subtracted from candidate distance.
- Line and Area use the same candidate profile and long-term relaxation stage; only source distribution dimensionality differs.
- The bounded curvature term `kappa*r²/(2(R+r))` is used everywhere; the old unbounded quadratic is forbidden because it can create detached support islands.
- Source-grid and Ramp boundaries remain synchronized with `CTRL` positive-domain X/Z values.
- Edge setback uses the established side-at-zero / centre-retreated monotonic front-strip remap; it must produce zero duplicate positions, zero zero-area primitives, and leave the maximum +Z region unchanged.
- Every open ground boundary uses a repose-limited C1 height cap and retains its exact zero-height contact row; no domain clip may expose a high free edge.
- Walls remain downstream for the current visual-randomization scope; clipped volume is not compensated unless explicitly requested.
- No VEX edit proceeds to later nodes before validation passes.
- Node names, comments, colors, and layout communicate source generation, constraint solving, profile generation, and downstream effects as distinct stages.

## 11. Macro-profile split and surface-detail contract

For multi-peak generators, split source realization, constraint solving, candidate evaluation, and envelope finishing into explicit stages:

```text
pile_event_points (native Point Generate; count only)
    -> pile_event_specs (event positions and normalized descriptors)
        -> pile_profile_constraints (input 1)
        -> pile_profile_candidates (input 1)
pile_profile_constraints (grid on input 0)
    -> pile_profile_candidates (input 0)
    -> pile_profile_offset
```

`pile_event_specs` owns source distribution exactly once. `pile_profile_constraints` consumes those points to solve the coupled height/angle/+Z limit. `pile_profile_candidates` consumes the same points and owns only the repose-angle candidate equation; it emits the highest and second-highest candidates, their source groups, and the winning source distance. `pile_profile_offset` owns only compact seam deposition, crown protection, the shared horizontal C1 toe, final height, support masks, and deletion state. Never copy line/area scatter, dominant-peak, height-ratio, local-angle, `xi`, or `kappa` realization code into both constraints and candidates.

Put mesoscopic surface detail after macro normals and before domain-boundary deformation:

```text
pile_profile_offset
    -> pile_point_normals
    -> pile_detail_flow_mask
    -> pile_detail_undulation
    -> pile_detail_avalanche_streaks
    -> pile_detail_repose_guard
    -> boundary / floor stages
```

The detail layer is a residual field, not another macro pile function:

```text
h_detail(x) = h_macro(x) + delta_h(x)
```

Use the horizontal projection of the upward macro normal as the downhill direction. Restrict detail to the main slope: suppress it at the crown, shared toe, ground, and outside the pile. Generate positive and negative residuals together; surface-flow events should pair a shallow central erosion groove with weaker lateral or terminal deposition instead of adding only positive noise.

For a feature wavelength `lambda` and permitted local slope variation `delta_phi`, cap the sinusoidal-equivalent height amplitude by:

```text
A <= lambda * tan(delta_phi) / (2*pi)
```

This couples visible amplitude to a slope budget. Use longer correlation along the downhill direction than across it. Keep wavelengths above roughly two to three mesh spacings; sub-voxel grain roughness belongs in displacement, normals, materials, or instanced particles rather than the macro mesh.

Do not accept a non-zero residual as proof that detail is useful. Measure the cooked displacement and inspect it from the intended camera distance. For a roughly 2–5 m industrial pile on a medium grid, use about 1–3 cm as the default readable broad-residual band and reserve roughly 2–6 cm for sparse paired erosion/deposition events. Millimetre-scale residuals are valid only as a subtle or close-up preset. Increase the documented slope-variation and wavelength controls within their physical budgets instead of hiding an arbitrary post-amplitude multiplier in VEX.

An explicitly requested strong-noise preset may exceed that physical band while remaining a downstream residual: roughly 5–15 cm displacement is acceptable for art direction if it stays masked away from crown/toe contacts and does not alter source placement or the macro support solve. Expose the override through documented CTRL ranges rather than hard-coding a second noise function. The repose margin is then an artistic steepness allowance, not a material property.

The repose guard may attenuate the requested detail displacement, but it must never move the macro surface when the requested residual is zero. When a macro seam, supported wall, or toe is already outside the local free-slope interval, leave the macro position unchanged instead of trying to repair it in the detail stage.

Keep the following stages deterministic from `profile_random_seed + detail_seed_offset`. Toggling detail off must reproduce the macro surface point-for-point. Changing only the detail seed must not change source placement, candidate heights, support, deletion, or domain bounds.

## 12. Validation cases

In addition to the generic Houdini validation matrix, test:

- Single mode produces exactly one finite centered pile and ignores multi-peak controls;
- Line and Area clamp requested peak count below two to two and never realize fewer than two sources;
- Line produces the requested number of nonuniformly spaced peaks along one curved distribution;
- Area produces the requested number of low-discrepancy scattered peaks, short ridges, and saddles across a broad top;
- Area output is deterministic for a fixed seed and changes when the seed changes;
- Area and Line use the same repose-angle candidate equation, correlated material-angle field, and scalar-height relaxation stage;
- settling `0` is an exact hard-envelope bypass; settling `1` lowers local maxima, raises saddles, and retains a non-planar low-frequency cap;
- X/Z positions and the toe band remain unchanged across the full settling range, with no hard mask ring or new disconnected footprint;
- increasing Area half-width spreads realized peaks laterally and the predictor follows those same positions without double-counting the width;
- multiple correlated sources produce visible peaks and saddles without summed-height inflation;
- line distribution curvature bends the peak chain and secondary-height variation produces a non-flat crest without exceeding the crown ceiling;
- negative minimum curvature produces one monotonic support interval with no detached outer islands, fins, non-finite coordinates, or large cross-boundary edges;
- fixed seed reproduces identical source attributes and output bounds;
- changing seed changes source history within configured ranges;
- `pile_source_grid`, `ramp_edge1`, clipping, and diagnostics agree on X/min-Z/max-Z bounds;
- edge setback at zero, normal, and large values preserves point order and produces no duplicate positions, near-zero-area faces, or folded polygons;
- open-boundary height is approximately zero and near-ground edge-angle percentiles remain close to the configured repose-angle range;
- the predicted `+Z` support matches cooked output within voxel tolerance;
- increasing height invokes angle compensation before height clamping;
- reaching the angle maximum clamps height without crossing the boundary;
- reverse edits release previous constraints;
- wall clipping remains downstream and does not alter the base profile function.
- candidate construction and finalization cook as separate nodes, with no candidate attributes accidentally created at detail scope;
- disabling surface detail reproduces `pile_profile_offset` height point-for-point;
- fixed detail seed reproduces identical residual attributes and point positions, while changing only the detail seed leaves macro height unchanged;
- detail residual contains both positive and negative values, remains inside the configured slope-derived amplitude budget, and is suppressed at crown and toe;
- repose guarding only scales a non-zero residual and never moves an unchanged macro point;
- internal candidate vectors, flow frames, and temporary residual attributes are removed before final output unless explicitly requested for debugging.

## 13. TOP-owned randomization

For dataset or batch generation, the SOP generator remains a deterministic function of explicit CTRL values. Put distribution sampling in `/tasks` with a native Wedge TOP, then push each realized work-item value into the existing CTRL parameter only while the downstream ROP Geometry work item cooks.

```text
pile_parameter_randomizer (Wedge TOP)
    -> generate_random_pile (ROP Geometry Output TOP)

pile_parameter_randomizer
    -> wait_for_random_samples
    -> pile_sample_manifest (CSV Output TOP)
    -> pile_coverage_check
```

This separates two responsibilities:

- TOP chooses a reproducible sample from documented parameter ranges;
- SOP/VEX realizes that sample deterministically and enforces geometric constraints.

The Wedge seed is the dataset seed. Use Random sampling on each meaningful numeric range and set `wedgecount` to the requested batch size; do not build a Cartesian product or a short list of hand-authored parameter combinations for large datasets. A 5000-item batch means 5000 independently sampled work items from the documented ranges, while source mode remains a randomly sampled topology label. `profile_random_seed` and `detail_seed_offset` remain ordinary deterministic inputs and may themselves be wedged; use a sufficiently wide integer range (currently `0..1,000,000,000`) to avoid collisions in thousand-item batches. Target-parameter push overrides are preferred over embedding `@attribute` expressions inside CTRL, because manual SOP cooking must continue to work without PDG.

Randomize requested/artistic inputs such as source mode, requested height, requested repose angle, source position and orientation, multi-peak distribution, crown relaxation, and downstream detail controls. Do not randomize domain dimensions, maximum `+Z` edge, edge setback, material limits, effective constrained values, diagnostics, masks, or derived support radii unless the dataset specification explicitly asks for domain variation.

Keep correlated physics in the SOP constraint solve. Source Z, height, and repose angle may be sampled independently at task level, but the requested-to-effective solver must adjust Source Z first, angle second, and height third when the sampled combination would cross the maximum `+Z` edge. Multi-peak sources of one pile continue to share one material repose angle.

Use a backtick-evaluated PDG attribute in the ROP output filename, for example ``pile_`@pdg_index`.bgeo.sc``, for unique per-work-item caches. Plain `@pdg_index` in a Houdini string parameter is literal text and will collide. Create the output directory before validation. Validate with at least two work items: both must cook successfully, differ in geometry or hash, and leave all original CTRL values restored after the cook. Save the derived HIP before launching out-of-process TOP jobs, because ROP Fetch loads the saved scene rather than unsaved live edits.

Before launching thousands of geometry cooks, cook the statistics branch only. `pile_sample_manifest` must contain every sampled input attribute. `pile_coverage_check` must fail the TOP cook when sample count is too small, any source mode is under-represented, parameter ranges/bin occupancy are poor, seeds collide excessively, or any source-mode × height-band morphology cell is empty. This is a parameter-space/morphology preflight, not a substitute for later mesh QA.

The reusable range table is `assets/templates/dirt-pile-task-randomization.csv`; the reusable preflight implementation is `scripts/Test-DirtPileCoverage.ps1`.

## 14. Stage-owned USD export, TOP-owned scheduling

Keep the USD asset contract in `/stage`, not duplicated inside `/tasks`. A SOP Import LOP imports the deterministic pile output beneath `/World/Pile`; the shared export chain applies any evidence-required axis conversion; a Configure Layer LOP authors default prim `/World`, Z-up, and the project-approved `metersPerUnit`; one USD ROP owns the static file format, prim hierarchy, flattening policy, and output expression. Follow `references/houdini-usd-export-contract.md`; do not relabel Y-up geometry as Z-up without rotating it, and do not rotate geometry that is already Z-up.

The TOP graph only schedules that Stage ROP for each randomized work item:

```text
pile_parameter_randomizer (Wedge TOP)
    -> export_pile_usd (ROP Fetch TOP)
        -> /stage/pile_task_usd_output (USD ROP)
```

Use ``$HIP/task_output/usd/pile_`@pdg_index`.usdc`` or an equivalent unique string expression. Configure ROP Fetch for a single static frame, out-of-process cooking, and custom output discovery from `lopoutput`, so every work item registers a `file/usd` result. This keeps SOP/VEX deterministic, Stage authoritative for USD semantics, and TOP authoritative only for parameters, seeds, scheduling, retries, and manifests.

Validate with two work items before a large batch: both must reach `cooked_success`, produce distinct hashes or sizes, and be readable through the live LOP stage or a USD inspection tool. Restore the requested `wedgecount` afterward without generating or cooking the full graph. Never call full-batch `generate-only` merely to prove a thousands-item setup; it can consume substantial Houdini memory while testing no geometry or USD correctness. Run the statistics/coverage branch first, then start the real export only when disk capacity and scheduler concurrency are intentional.
