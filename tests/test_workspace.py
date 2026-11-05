import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACCELERATOR = "2a88203c73cf5539db6974b0b63a042c9c6fe6e3"


class InstallationTests(unittest.TestCase):
    def test_one_authoritative_external_profile(self):
        self.assertFalse((ROOT / "i2s.profile.yaml").exists())
        self.assertIn("shield-context", (ROOT / "AGENTS.md").read_text(encoding="utf-8"))

    def test_speckit_version_and_portable_scripts(self):
        options = json.loads((ROOT / ".specify/init-options.json").read_text(encoding="utf-8"))
        self.assertEqual(options["speckit_version"], "1.0.10")
        self.assertEqual(options["integration"], "copilot")
        self.assertEqual(options["script"], "py")
        self.assertTrue(any((ROOT / ".specify/scripts/python").glob("*.py")))

    def test_ust_contributions_are_installed(self):
        for kind in ("extensions", "presets"):
            directory = ROOT / ".specify" / kind
            registry = json.loads((directory / ".registry").read_text(encoding="utf-8"))
            installed = registry[kind]["ust-i2s"]
            self.assertEqual(installed["version"], "0.1.0")
            self.assertTrue(installed["enabled"])
            manifest = "extension.yml" if kind == "extensions" else "preset.yml"
            self.assertTrue((directory / "ust-i2s" / manifest).is_file())

    def test_generated_authoring_agent_and_skills(self):
        agent = (ROOT / ".github/agents/intent-to-spec.agent.md").read_text(encoding="utf-8")
        self.assertIn("specs_repo", agent)
        for name in ("interview", "discovery", "context", "clarity-review", "spec-writing"):
            self.assertTrue((ROOT / f".github/skills/i2s-{name}/SKILL.md").is_file())
        for name in ("interview", "context", "gate"):
            self.assertTrue((ROOT / f".github/skills/speckit-ust-i2s-{name}/SKILL.md").is_file())

    def test_workflows_pin_the_same_accelerator(self):
        for name in ("i2s-gate", "i2s-metrics", "copilot-setup-steps"):
            text = (ROOT / f".github/workflows/{name}.yml").read_text(encoding="utf-8")
            self.assertEqual(re.findall(r'ref: "([0-9a-f]{40})"', text), [ACCELERATOR])
            self.assertNotIn("__I2S_REF__", text)
        metrics = (ROOT / ".github/workflows/i2s-metrics.yml").read_text(encoding="utf-8")
        self.assertIn("contents: read", metrics)
        self.assertNotIn("git push", metrics)

    def test_generated_files_have_no_machine_local_paths(self):
        for folder in (ROOT / ".specify", ROOT / ".github"):
            for path in folder.rglob("*"):
                if path.is_file() and path.suffix in (".json", ".yml", ".yaml", ".md"):
                    text = path.read_text(encoding="utf-8")
                    self.assertNotIn("C:\\Users\\", text, path)
                    self.assertNotIn("C:/Users/", text, path)


if __name__ == "__main__":
    unittest.main()
