import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SourceLayoutTests(unittest.TestCase):
    def test_marketplace_and_plugin_names_match(self) -> None:
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        plugin = json.loads((ROOT / "plugins/houdini-agent/.codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual("houdini-agent-local", marketplace["name"])
        self.assertEqual("houdini-agent", plugin["name"])
        self.assertEqual("./plugins/houdini-agent", marketplace["plugins"][0]["source"]["path"])

    def test_skill_is_self_contained(self) -> None:
        skill = ROOT / "plugins/houdini-agent/skills/manage-houdini-scene"
        self.assertTrue((skill / "SKILL.md").is_file())
        self.assertTrue((skill / "references/mcp-routing.md").is_file())
        self.assertTrue((skill / "scripts/New-HoudiniChangeRecord.ps1").is_file())
        self.assertTrue((skill / "assets/templates/dirt-pile-profile-functions.vfl").is_file())

    def test_usd_exports_default_to_z_up_without_unconditional_rotation(self) -> None:
        skill = ROOT / "plugins/houdini-agent/skills/manage-houdini-scene"
        contract = (skill / "references/houdini-usd-export-contract.md").read_text(encoding="utf-8")
        self.assertIn("Export Z-up USD by default", contract)
        self.assertIn("Do not rotate unconditionally", contract)
        self.assertIn("Y-up to Z-up", contract)
        self.assertIn("+90 degrees about X", contract)
        self.assertIn("world bounding box", contract)

        dirt_model = (skill / "references/dirt-pile-generator-model.md").read_text(encoding="utf-8")
        self.assertIn("Z-up", dirt_model)
        self.assertNotIn("Configure Layer LOP authors default prim `/World`, Y-up", dirt_model)


if __name__ == "__main__":
    unittest.main()
