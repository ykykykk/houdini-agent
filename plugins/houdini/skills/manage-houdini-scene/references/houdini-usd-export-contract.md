# Houdini USD export coordinate contract

The validation-before-saving section, sample USD cook, `usdchecker`, reopening, and visual inspection are explicit-check mode only. Without an explicit checking request, perform at most the smallest format, target, save, or destructive-risk check and leave export acceptance to the user.

Use this contract for Houdini USD or USDC export, Solaris layer metadata, axis conversion, and rotated deliverables.

## Author Z-up output

Export Z-up USD by default. Author `upAxis = Z` on the exported stage or root layer and preserve the project-approved `metersPerUnit`, default prim, prim hierarchy, relative asset paths, and output expressions.

Treat metadata and geometry as one contract. Changing only `upAxis` does not convert point positions or transforms; it merely relabels the stage and can make a correct model appear on its side.

## Decide whether conversion is required

Inspect the live source and effective export chain before writing:

- read any existing stage `upAxis`, composed transform ops, SOP/LOP orientation nodes, and project coordinate contract;
- use recognizable vertical and forward landmarks, source and composed world bounds, and the visible viewport rather than assuming an axis from the DCC name;
- prove whether the source is already Z-up, Y-up, or intentionally uses another basis;
- detect an existing axis-conversion transform and avoid applying the same conversion twice.

Do not rotate unconditionally. If the effective geometry is already Z-up, author Z-up metadata without adding another rotation.

## Convert the shared export chain when necessary

For conventional right-handed Y-up to Z-up conversion, rotate +90 degrees about X so source `(x, y, z)` maps to target `(x, -z, y)`. Use -90 degrees about X for the inverse Z-up to Y-up conversion. If a project's forward-axis or handedness contract differs, determine the sign from live landmarks and verify the candidate; do not guess from the requested 90-degree magnitude.

Prefer one shared Transform LOP after SOP Import and before Configure Layer and all USD ROP fan-out nodes. Scope it to the intended asset root, such as `/World/Pile`, instead of rotating unrelated `/World` content. Use a stable valid transform-op description and preserve all existing ROP/TOP paths, PDG expressions, seeds, counts, captured values, and restore state.

## Validate before saving

Read back all of the following:

1. The composed stage reports `upAxis = Z` and the intended `metersPerUnit`.
2. The asset root has exactly the expected conversion op; for Y-up to Z-up, its matrix maps the former Y height axis onto positive Z.
3. The composed world bounding box is finite and its vertical Z extent matches the former source-height extent; footprint extents remain on X/Y.
4. A visible perspective plus useful orthographic view shows the model upright with expected ground contact, forward direction, normals, and scale.
5. The shared LOP network and export nodes have no new errors or warnings, and pre/post snapshots show no unrelated CTRL/TOP/ROP changes.
6. When export is authorized, cook a small representative USD, inspect the written file with the live stage or `usdchecker`, and verify its metadata, prims, transforms, and readable geometry. File existence alone is insufficient.

Save a derived HIP unless the user explicitly authorized in-place saving. Report separately whether the live stage was verified and whether a physical USD file was actually cooked and inspected.
