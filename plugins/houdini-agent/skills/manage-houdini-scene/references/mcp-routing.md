# Houdini MCP routing

## Live sequence

1. Start with `mcp__fxhoudini__get_houdini_connection_status`.
2. Read the loaded HIP with scene information or summary tools and confirm it is the user's visible session.
3. Inspect the exact SOP, LOP, TOP, node, geometry, USD stage, material, attribute, selection, display/output state, and errors required by the task.
4. Prefer dedicated node, parameter, connection, material, light, USD, geometry, render, and workflow operations over arbitrary code execution.
5. Validate every changed Wrangle immediately with `validate_vex`.
6. Read back the changed network, parameters, cooked geometry, diagnostics, and errors; capture a network or viewport image for visual changes.
7. Save only after the read-back and requested validation matrix pass.

## Editing priorities

- Inspect the entire effective cook chain and reverse references before modifying a generator.
- Keep requested controls on `CTRL`, compute constrained effective detail attributes once upstream, and make downstream nodes read those effective values.
- Build or rewire multi-node changes atomically when a dry-run operation is available.
- Use `execute_python` or `execute_hscript` only when no dedicated operation covers the change, and keep the code narrow and idempotent.
- Treat shortcuts, mouse modifiers, pane focus, and context-menu labels as live UI state. MCP graph read-back does not prove desktop interaction behavior.

## Fallback

Use `hython`, Houdini batch tools, or static file inspection only after establishing that the live host is unavailable, disconnected, or lacks the required capability, or when the user explicitly requests batch execution. Record the failed connection/capability check, fallback, and remaining live or visual validation gap.

