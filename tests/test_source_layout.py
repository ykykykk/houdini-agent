import csv
import json
import random
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/houdini"
SKILL = PLUGIN / "skills/manage-houdini-scene"


class SourceLayoutTests(unittest.TestCase):
    def test_marketplace_and_plugin_names_match(self) -> None:
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        plugin = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual("houdini-agent-local", marketplace["name"])
        self.assertEqual("houdini", plugin["name"])
        self.assertEqual("./plugins/houdini", marketplace["plugins"][0]["source"]["path"])

    def test_antigravity_manifest_and_mcp_example(self) -> None:
        agy = json.loads((PLUGIN / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual("houdini", agy["name"])
        self.assertEqual("Houdini", agy["displayName"])
        self.assertIsInstance(agy.get("suggestedPrompts"), list)
        self.assertGreaterEqual(len(agy["suggestedPrompts"]), 1)

        mcp_example = json.loads((PLUGIN / "mcp_config.example.json").read_text(encoding="utf-8"))
        srv = mcp_example["mcpServers"]["fxhoudini"]
        self.assertEqual("thin", srv["env"]["FXHOUDINIMCP_TOOL_PROFILE"])
        self.assertEqual("8100", srv["env"]["HOUDINI_PORT"])

    def test_skill_is_self_contained(self) -> None:
        self.assertTrue((SKILL / "SKILL.md").is_file())
        self.assertTrue((SKILL / "references/mcp-routing.md").is_file())
        self.assertTrue((SKILL / "scripts/New-HoudiniChangeRecord.ps1").is_file())
        self.assertTrue((SKILL / "scripts/Test-DirtPileCoverage.ps1").is_file())
        self.assertTrue((SKILL / "assets/templates/dirt-pile-profile-functions.vfl").is_file())

    def test_csv_templates_are_consistent(self) -> None:
        spec_path = SKILL / "assets/templates/dirt-pile-task-randomization.csv"
        with spec_path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        attrs = {r["attribute"] for r in rows}
        self.assertTrue({"profile_source_type", "profile_height", "profile_random_seed", "detail_seed_offset"} <= attrs)

        ctrl_path = SKILL / "assets/templates/houdini-ctrl-parameter-spec.csv"
        with ctrl_path.open(encoding="utf-8", newline="") as f:
            ctrl_rows = list(csv.reader(f))
        self.assertEqual(1, len({len(r) for r in ctrl_rows if r}))

    def test_usd_exports_default_to_z_up_without_unconditional_rotation(self) -> None:
        contract = (SKILL / "references/houdini-usd-export-contract.md").read_text(encoding="utf-8")
        self.assertIn("Export Z-up USD by default", contract)
        self.assertIn("Do not rotate unconditionally", contract)
        self.assertIn("Y-up to Z-up", contract)
        self.assertIn("+90 degrees about X", contract)
        self.assertIn("world bounding box", contract)

        dirt_model = (SKILL / "references/dirt-pile-generator-model.md").read_text(encoding="utf-8")
        self.assertIn("Z-up", dirt_model)
        self.assertNotIn("Configure Layer LOP authors default prim `/World`, Y-up", dirt_model)

    def test_powershell_scripts_smoke(self) -> None:
        pwsh = shutil.which("pwsh")
        if not pwsh:
            self.skipTest("pwsh not found on PATH")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            rec_out = tmp / "change_record.md"
            res1 = subprocess.run(
                [
                    pwsh,
                    "-NoProfile",
                    "-File",
                    str(SKILL / "scripts/New-HoudiniChangeRecord.ps1"),
                    "-OutputPath",
                    str(rec_out),
                    "-ScenePath",
                    "test.hip",
                    "-NetworkPath",
                    "/obj/geo1",
                    "-ChangeName",
                    "unit_smoke",
                    "-MaxActionCount",
                    "2",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, res1.returncode, res1.stderr or res1.stdout)
            self.assertTrue(rec_out.is_file())
            self.assertIn("unit_smoke", rec_out.read_text(encoding="utf-8"))

            spec_path = SKILL / "assets/templates/dirt-pile-task-randomization.csv"
            with spec_path.open(encoding="utf-8", newline="") as f:
                spec_rows = list(csv.DictReader(f))
            manifest_path = tmp / "manifest.csv"
            rng = random.Random(123)
            attrs = [r["attribute"] for r in spec_rows]
            with manifest_path.open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=attrs)
                writer.writeheader()
                for idx in range(1200):
                    row = {}
                    for spec in spec_rows:
                        attr, typ, lo, hi = spec["attribute"], spec["type"], float(spec["min"]), float(spec["max"])
                        if "seed" in attr:
                            row[attr] = int(lo) + idx * 7 + rng.randint(0, 3)
                        elif typ == "int":
                            row[attr] = rng.randint(int(lo), int(hi))
                        else:
                            row[attr] = round(rng.uniform(lo, hi), 6)
                    writer.writerow(row)

            report_path = tmp / "report.json"
            summary_path = tmp / "summary.csv"
            res2 = subprocess.run(
                [
                    pwsh,
                    "-NoProfile",
                    "-File",
                    str(SKILL / "scripts/Test-DirtPileCoverage.ps1"),
                    "-ManifestPath",
                    str(manifest_path),
                    "-SpecPath",
                    str(spec_path),
                    "-ReportPath",
                    str(report_path),
                    "-SummaryCsvPath",
                    str(summary_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, res2.returncode, res2.stderr or res2.stdout)
            self.assertTrue(report_path.is_file())
            self.assertTrue(summary_path.is_file())
            self.assertTrue(json.loads(report_path.read_text(encoding="utf-8"))["pass"])


if __name__ == "__main__":
    unittest.main()
