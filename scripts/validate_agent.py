from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "houdini-agent"
SKILL = PLUGIN / "skills" / "manage-houdini-scene"

REQUIRED = [
    ROOT / "AGENTS.md",
    ROOT / "README.md",
    ROOT / ".agents" / "plugins" / "marketplace.json",
    PLUGIN / ".codex-plugin" / "plugin.json",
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
]


def main() -> None:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"Missing required file: {path.relative_to(ROOT)}")

    manifest = json.loads((PLUGIN / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    if manifest.get("name") != "houdini-agent":
        errors.append("Plugin name must be houdini-agent")
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?", manifest.get("version", "")):
        errors.append("Plugin version is not semver-like")

    marketplace = json.loads((ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
    if marketplace.get("name") != "houdini-agent-local":
        errors.append("Marketplace name must be houdini-agent-local")
    entries = marketplace.get("plugins", [])
    if len(entries) != 1 or entries[0].get("source", {}).get("path") != "./plugins/houdini-agent":
        errors.append("Marketplace must point to ./plugins/houdini-agent")

    skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    if not re.match(r"^---\nname: manage-houdini-scene\ndescription: .+\n---\n", skill_text):
        errors.append("Skill frontmatter is malformed")
    for match in re.findall(r"(?:references|scripts|assets)/[A-Za-z0-9_./-]+", skill_text):
        relative = match.rstrip(".,;:)`")
        if not (SKILL / relative).exists():
            errors.append(f"Broken Skill resource reference: {relative}")

    usd_contract = (SKILL / "references" / "houdini-usd-export-contract.md").read_text(encoding="utf-8")
    for required_text in ("Z-up", "upAxis", "about X", "world bounding box"):
        if required_text not in usd_contract:
            errors.append(f"USD export contract is missing: {required_text}")

    dirt_model = (SKILL / "references" / "dirt-pile-generator-model.md").read_text(encoding="utf-8")
    if "Configure Layer LOP authors default prim `/World`, Y-up" in dirt_model:
        errors.append("Dirt-pile USD export contract still defaults to Y-up")

    for path in ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            try:
                source = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if "[" + "TODO:" in source:
                errors.append(f"Unresolved scaffold TODO: {path.relative_to(ROOT)}")

    if errors:
        raise SystemExit("\n".join(f"ERROR: {error}" for error in errors))
    print(f"PASS: houdini-agent source validated ({len(REQUIRED)} required files)")


if __name__ == "__main__":
    main()
