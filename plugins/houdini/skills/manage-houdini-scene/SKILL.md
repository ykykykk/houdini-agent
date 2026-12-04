---
name: manage-houdini-scene
description: Inspect and edit live Houdini scenes, procedural networks, VEX, parameters, simulation and exports.
---

# Houdini

Identify the intended live HIP and nodes. Use MCP operations, Python or HScript as
appropriate. Preserve authored values, keyframes, references and unrelated nodes.
Keep VEX, exposed controls and their consumers consistent when changing a generator.
Distinguish requested controls from solver-derived values; do not overwrite one
with the other. Inspect affected references before removing or renaming controls.

Choose cooks, read-back or visual checks according to the change and its risks.
Report whether the scene was saved. Edit binary HIP assets through Houdini.

Load relevant domain references as needed; their generic process checklists are
suggestions, while actual API, data and tool contracts still apply:
- [MCP connection](references/mcp-routing.md)
- [Generators](references/houdini-generator-workflow.md) and [control schemas](references/houdini-ctrl-schema.md)
- [Granular piles](references/dirt-pile-generator-model.md) and [staged relaxation](references/houdini-staged-relaxation.md)
- [TOP/PDG batches](references/houdini-top-batch-workflow.md)
- [USD export](references/houdini-usd-export-contract.md): preserve source units/axes and transform only when conversion is needed.
