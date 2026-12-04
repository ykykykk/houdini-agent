# Houdini MCP routing

> **Thin MCP + Thick Skill (`fxhoudinimcp` v2.31.0)**:
> - `fxhoudini` runs in `FXHOUDINIMCP_TOOL_PROFILE=thin` (**12 curated tools**): `get_houdini_connection_status`, `get_scene_summary`, `get_network_overview`, `get_node_errors_detailed`, `find_error_nodes`, `execute_python`, `execute_hscript`, `get_geometry_info`, `get_attrib_stats`, `capture_screenshot`, `render_viewport`, `save_scene`.
> - **Prefer batching multi-node / multi-parameter edits inside one narrow, idempotent `execute_python` call** (using `hou`) instead of round-tripping dozens of granular MCP calls. Note that `execute_python` requires both `code` and `justification` (plus optional `return_expression`); when `FXHOUDINIMCP_TOOL_PROFILE=thin`, batching `hou` edits in `execute_python` is the intended path even though the upstream tool docstring mentions `full`-profile node tools.
> - **Direct RPC CLI** (when any of the 216 raw bridge commands or file-based scripts is useful outside MCP):
>   `<FXHOUDINIMCP_DIR>\venv\Scripts\python.exe <FXHOUDINIMCP_DIR>\houdini_rpc_cli.py --health | --command <cmd> --params '<json>' | --exec-file <script.py>`
> - Set `FXHOUDINIMCP_TOOL_PROFILE=full` (or `FXHOUDINIMCP_EXTRA_TOOLS=tool1,tool2`) in `mcp_config.json` to expose the full upstream v2.31.0 surface.

## Live sequence

1. Call `get_houdini_connection_status` (or `mcp__fxhoudini__get_houdini_connection_status`) only when a live Houdini edit is required.
2. Identify only enough loaded-HIP state (`get_scene_summary`, `get_network_overview`) to avoid editing the wrong scene or target.
3. Inspect only the exact node, parameter, connection, or code required for the edit (`execute_python` read-only snippet or `get_geometry_info` / `get_attrib_stats` when needed). Do not inspect broader geometry, USD stages, materials, attributes, errors, or UI state unless the change cannot be made safely without them.
4. Use `execute_python` (or `execute_hscript`) for focused, idempotent `hou` edits, or switch `FXHOUDINIMCP_TOOL_PROFILE=full` if structured graph/LOP wrappers are explicitly required.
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
