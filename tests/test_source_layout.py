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


if __name__ == "__main__":
    unittest.main()

