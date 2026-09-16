# Houdini MCP routing

## Live sequence

1. Call `mcp__fxhoudini__get_houdini_connection_status` only when a live Houdini edit is required.
2. Identify only enough loaded-HIP state to avoid editing the wrong scene or target.
3. Inspect only the exact node, parameter, connection, or code required for the edit. Do not inspect geometry, USD stages, materials, attributes, display/output state, errors, or broader UI state unless the change cannot be made safely without them.
4. Prefer dedicated node, parameter, connection, material, light, USD, geometry, render, and workflow operations over arbitrary code execution.
5. After editing, check only for obvious failure with the smallest applicable subset: changed code syntax, one execution attempt, existence of the requested key node, the requested key connection, and successful save when requested. Treat this as a ceiling, not a checklist, then stop.
6. If an MCP operation explicitly returns an error, inspect only that error once. Do not automatically review broad logs or parameters, cook geometry, inspect the viewport, capture screenshots, render, reopen, check effectiveness, or perform repeated self-checks.
7. If the user explicitly asks to inspect, check, validate, test, audit, confirm, or recheck, do not apply the automatic minimal ceiling. Use the comprehensive task-appropriate parts of the routed validation matrices, including relevant live state, logs, parameters, connections, cooked output, geometry, persistence, screenshots, renders, or reopening as needed to answer fully.
8. Save only when the user requested saving; do not make saving depend on a post-change validation matrix.

## Editing priorities

- Inspect only the affected dependency path needed to make the generator change. Expand to reverse references only for removal, rewiring, overwrite, or another destructive/data-loss risk.
- Keep requested controls on `CTRL`, compute constrained effective detail attributes once upstream, and make downstream nodes read those effective values.
- Build or rewire multi-node changes atomically when a dry-run operation is available.
- Use `execute_python` or `execute_hscript` only when no dedicated operation covers the change, and keep the code narrow and idempotent.
- Treat shortcuts, mouse modifiers, pane focus, and context-menu labels as live UI state. MCP graph read-back does not prove desktop interaction behavior.

## Fallback

Use `hython`, Houdini batch tools, or static file inspection only after establishing that the live host is unavailable, disconnected, or lacks the required capability, or when the user explicitly requests batch execution. Record the failed connection or capability check and the fallback without adding post-change validation.
