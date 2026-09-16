# Houdini change record: {{CHANGE_NAME}}

## Target

- Date: {{DATE}}
- Scene: `{{SCENE_PATH}}`
- Network: `{{NETWORK_PATH}}`
- Source file size/time: `{{SOURCE_METADATA}}`
- MCP connection and live scene confirmed: [ ]
- Display/output node: `{{OUTPUT_NODE}}`
- TOP/Wedge node: `{{TOP_NODE}}`
- Maximum explicit action stages: {{MAX_ACTION_COUNT}}

## Requested outcome

{{REQUESTED_OUTCOME}}

## Pre-edit audit

- [ ] Effective cook chain recorded
- [ ] Target node inputs/outputs recorded
- [ ] Current errors/warnings recorded
- [ ] CTRL folders and parameter definitions recorded
- [ ] Reverse references inspected
- [ ] Geometry/grid bounds and units recorded
- [ ] Original requested values recorded
- [ ] Raw/evaluated CTRL values, expressions, ramps, seeds, keyframes, locks, and folder order snapshotted
- [ ] TOP Wedge counts/ranges/seeds, target channels, export states, and captured/restore values snapshotted

## Parameter contract

| Action | CTRL path | Type/unit | Default/range | Owner | Consumers | Migration |
|---|---|---|---|---|---|---|
| {{ACTION}} | `{{CTRL_PATH}}` | {{TYPE_UNIT}} | {{DEFAULT_RANGE}} | {{OWNER}} | {{CONSUMERS}} | {{MIGRATION}} |

## Node and VEX changes

| Node path | Change | Inputs/outputs or attributes | Validation |
|---|---|---|---|
| `{{NODE_PATH}}` | {{NODE_CHANGE}} | {{ATTRIBUTE_CONTRACT}} | {{NODE_VALIDATION}} |

## Constraint policy

- Requested values: {{REQUESTED_VALUES}}
- Effective values: {{EFFECTIVE_VALUES}}
- Priority order: {{CONSTRAINT_PRIORITY}}
- State codes: {{STATE_CODES}}
- Impossible-input behavior: {{IMPOSSIBLE_BEHAVIOR}}

## Stateful stages and dependencies

- State recurrence: `h_k = R(S_k(h_(k-1)))`
- Shared values computed once: {{SHARED_VALUES}}
- Per-action parameter groups: {{PER_ACTION_PARAMETERS}}
- Fixed entry/reference rule: {{ENTRY_REFERENCE_RULE}}

| Stage | Input stable state | Own parameter dependencies | Bypass condition | Output stable state |
|---|---|---|---|---|
| {{STAGE_ID}} | {{STAGE_INPUT}} | {{STAGE_DEPENDENCIES}} | {{STAGE_BYPASS}} | {{STAGE_OUTPUT}} |

## Local solve and projection

- Activity definition: {{ACTIVITY_DEFINITION}}
- Solve-region halo and stencil radius: {{ROI_HALO}}
- Fast propagation stencil/iterations: {{FAST_PROJECTION}}
- Full validation stencil/corrections: {{FULL_PROJECTION}}
- Curvature ownership and bounds: {{CURVATURE_POLICY}}

| Stage | Active points | Solve points | ROI fraction | Fast iterations | Polish iterations | Unstable edges | State |
|---|---:|---:|---:|---:|---:|---:|---|
| {{SOLVE_STAGE}} | {{ACTIVE_POINTS}} | {{SOLVE_POINTS}} | {{ROI_FRACTION}} | {{FAST_ITERATIONS}} | {{POLISH_ITERATIONS}} | {{UNSTABLE_EDGES}} | {{RELAXATION_STATE}} |

## Performance and cache evidence

| Measurement | Before | After | Notes |
|---|---:|---:|---|
| Full maximum-stage cook | {{FULL_BEFORE}} | {{FULL_AFTER}} | {{FULL_NOTES}} |
| Later-action-only edit recook | {{CACHE_BEFORE}} | {{CACHE_AFTER}} | {{CACHE_NOTES}} |

- Profiler interpretation: {{PROFILER_NOTES}}
- Earlier stages confirmed reusable: [ ]

## CTRL and TOP migration

- [ ] Parameter writes were limited to the approved change list
- [ ] No reset, clear, Restore All, or default-based reconstruction overwrote authored state
- [ ] Count UI hard range and code clamp match
- [ ] Every stage switch selects the correct bypass branch
- [ ] Deprecated controls have no remaining reverse references
- [ ] TOP names, types, ranges, target channels, enable/export states, and restore values read back correctly
- [ ] Pre/post snapshot diff contains only documented intentional changes

### Intentional parameter differences

| Path | Before raw/evaluated state | After raw/evaluated state | Reason |
|---|---|---|---|
| `{{CTRL_PATH}}` | {{REQUESTED_VALUES}} | {{EFFECTIVE_VALUES}} | {{MIGRATION}} |

### Removed or consolidated parameters

| Removed path | Replacement | Reverse-reference proof | State copied | Validation |
|---|---|---|---|---|
| `{{CTRL_PATH}}` | {{MIGRATION}} | {{CONSUMERS}} | {{REQUESTED_VALUES}} | {{NODE_VALIDATION}} |

## Validation matrix

| Case | Input | Expected | Observed | Pass |
|---|---|---|---|---|
| Default | {{DEFAULT_INPUT}} | clean cook | {{DEFAULT_RESULT}} | [ ] |
| First limit | {{FIRST_LIMIT_INPUT}} | {{FIRST_LIMIT_EXPECTED}} | {{FIRST_LIMIT_RESULT}} | [ ] |
| Combined limit | {{COMBINED_INPUT}} | {{COMBINED_EXPECTED}} | {{COMBINED_RESULT}} | [ ] |
| Reverse adjustment | {{REVERSE_INPUT}} | releases stale clamp | {{REVERSE_RESULT}} | [ ] |
| Impossible input | {{INVALID_INPUT}} | explicit state; finite output | {{INVALID_RESULT}} | [ ] |
| Action count 0/1/max | {{ACTION_COUNT_INPUTS}} | correct stage bypass and stable outputs | {{ACTION_COUNT_RESULTS}} | [ ] |
| Later-action edit | {{CACHE_EDIT_INPUT}} | earlier stages remain cached | {{CACHE_EDIT_RESULT}} | [ ] |
| ROI boundary | {{ROI_EDGE_INPUT}} | no boundary ridge; zero full-stencil violations | {{ROI_EDGE_RESULT}} | [ ] |

## Completion

- [ ] Every changed Wrangle passed VEX validation
- [ ] Network verification passed
- [ ] CTRL and all consumers read back correctly
- [ ] Node names, comments, colors, and layout organized
- [ ] Viewport/render evidence captured
- [ ] Original requested values restored
- [ ] Unrelated CTRL and TOP authored state matches the pre-edit snapshot
- [ ] Derived scene saved without overwriting the source

## Remaining validation or manual checks

{{REMAINING_CHECKS}}
