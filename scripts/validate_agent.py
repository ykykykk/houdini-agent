from __future__ import annotations

import csv
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "houdini"
SKILL = PLUGIN / "skills" / "manage-houdini-scene"

REQUIRED = [
    ROOT / "AGENTS.md",
    ROOT / "README.md",
    ROOT / ".agents" / "plugins" / "marketplace.json",
    PLUGIN / ".codex-plugin" / "plugin.json",
    PLUGIN / "plugin.json",
    PLUGIN / "mcp_config.example.json",
    SKILL / "SKILL.md",
    SKILL / "agents" / "openai.yaml",
    SKILL / "references" / "mcp-routing.md",
    SKILL / "references" / "houdini-generator-workflow.md",
    SKILL / "references" / "houdini-ctrl-schema.md",
    SKILL / "references" / "dirt-pile-generator-model.md",
    SKILL / "references" / "houdini-staged-relaxation.md",
    SKILL / "references" / "houdini-top-batch-workflow.md",
    SKILL / "references" / "houdini-usd-export-contract.md",
    SKILL / "scripts" / "New-HoudiniChangeRecord.ps1",
    SKILL / "scripts" / "Test-DirtPileCoverage.ps1",
    SKILL / "assets" / "templates" / "dirt-pile-profile-functions.vfl",
    SKILL / "assets" / "templates" / "dirt-pile-task-randomization.csv",
    SKILL / "assets" / "templates" / "houdini-ctrl-parameter-spec.csv",
]

ALLOWED_ANTIGRAVITY_FIELDS = {
    "name",
    "displayName",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "disabled",
    "logo",
    "suggestedPrompts",
}

PERSONAL_PATH_PAT = re.compile(r"([A-Za-z]:[/\\](?:Users|Resources|Projects|isaac-sim)|/Users/|/home/)", re.I)


def main() -> None:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"Missing required file: {path.relative_to(ROOT)}")

    manifest = json.loads((PLUGIN / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    if manifest.get("name") != "houdini":
        errors.append("Plugin name must be houdini")
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?", manifest.get("version", "")):
        errors.append("Plugin version is not semver-like")

    agy_manifest_path = PLUGIN / "plugin.json"
    if agy_manifest_path.is_file():
        agy_manifest = json.loads(agy_manifest_path.read_text(encoding="utf-8"))
        if agy_manifest.get("name") != "houdini":
            errors.append("Antigravity plugin.json name must be houdini")
        extra_fields = set(agy_manifest.keys()) - ALLOWED_ANTIGRAVITY_FIELDS
        if extra_fields:
            errors.append(f"Unsupported Antigravity plugin.json fields: {sorted(extra_fields)}")
        prompts = agy_manifest.get("suggestedPrompts", [])
        if not isinstance(prompts, list) or not all(isinstance(x, str) and x.strip() for x in prompts):
            errors.append("Antigravity plugin.json suggestedPrompts must be a list of non-empty strings")

    mcp_example_path = PLUGIN / "mcp_config.example.json"
    if mcp_example_path.is_file():
        mcp_text = mcp_example_path.read_text(encoding="utf-8")
        mcp_cfg = json.loads(mcp_text)
        servers = mcp_cfg.get("mcpServers", {})
        if "fxhoudini" not in servers:
            errors.append("mcp_config.example.json must define mcpServers.fxhoudini")
        if PERSONAL_PATH_PAT.search(mcp_text):
            errors.append("mcp_config.example.json must not contain hardcoded local paths")

    marketplace = json.loads((ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
    if marketplace.get("name") != "houdini-agent-local":
        errors.append("Marketplace name must be houdini-agent-local")
    entries = marketplace.get("plugins", [])
    if len(entries) != 1 or entries[0].get("source", {}).get("path") != "./plugins/houdini":
        errors.append("Marketplace must point to ./plugins/houdini")

    skill_raw = (SKILL / "SKILL.md").read_bytes()
    if b"\r\n" in skill_raw:
        errors.append("SKILL.md must use LF endings")
    skill_text = skill_raw.decode("utf-8")
    if not re.match(r"^---\nname: manage-houdini-scene\ndescription: .+\n---\n", skill_text):
        errors.append("Skill frontmatter is malformed")
    for match in re.findall(r"(?:references|scripts|assets)/[A-Za-z0-9_./-]+", skill_text):
        relative = match.rstrip(".,;:)`\"'")
        if not (SKILL / relative).exists():
            errors.append(f"Broken Skill resource reference: {relative}")

    usd_contract = (SKILL / "references" / "houdini-usd-export-contract.md").read_text(encoding="utf-8")
    for required_text in ("Z-up", "upAxis", "about X", "world bounding box"):
        if required_text not in usd_contract:
            errors.append(f"USD export contract is missing: {required_text}")

    dirt_model = (SKILL / "references" / "dirt-pile-generator-model.md").read_text(encoding="utf-8")
    if "Configure Layer LOP authors default prim `/World`, Y-up" in dirt_model:
        errors.append("Dirt-pile USD export contract still defaults to Y-up")

    for csv_name in ("dirt-pile-task-randomization.csv", "houdini-ctrl-parameter-spec.csv"):
        csv_path = SKILL / "assets" / "templates" / csv_name
        with csv_path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        if len(rows) < 2:
            errors.append(f"CSV template has no data rows: {csv_name}")
            continue
        col_counts = {len(row) for row in rows if row}
        if len(col_counts) != 1:
            errors.append(f"CSV template has inconsistent column counts {sorted(col_counts)}: {csv_name}")
        if csv_name == "dirt-pile-task-randomization.csv":
            header = rows[0]
            attr_idx = header.index("attribute")
            attrs = {row[attr_idx] for row in rows[1:] if len(row) > attr_idx}
            for req_attr in ("profile_source_type", "profile_height", "profile_random_seed", "detail_seed_offset"):
                if req_attr not in attrs:
                    errors.append(f"Randomization CSV missing required attribute: {req_attr}")

    for path in ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.parts and "__pycache__" not in path.parts:
            try:
                source = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if "[" + "TODO:" in source:
                errors.append(f"Unresolved scaffold TODO: {path.relative_to(ROOT)}")

    if errors:
        raise SystemExit("\n".join(f"ERROR: {error}" for error in errors))
    print(f"PASS: houdini source validated ({len(REQUIRED)} required files)")


if __name__ == "__main__":
    main()
