import json
import re
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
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

    def test_workflows_checkout_the_approved_private_accelerator(self):
        config = json.loads((ROOT / ".i2s-accelerator.json").read_text(encoding="utf-8"))
        self.assertRegex(config["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(config["repository"], "UST-PACE/Intent-to-spec-accelerator")
        installation = json.loads((ROOT / ".i2s-installation.json").read_text(encoding="utf-8"))
        self.assertEqual(installation["accelerator_commit"], config["commit"])
        self.assertEqual(installation["accelerator_repository"], config["repository"])
        self.assertEqual(installation["context_repository"], "amithp-ust/shield-context")
        self.assertEqual(installation["specs_repository"], "amithp-ust/Intent-to-spec")
        for name in ("i2s-gate", "i2s-metrics", "copilot-setup-steps", "workspace"):
            text = (ROOT / f".github/workflows/{name}.yml").read_text(encoding="utf-8")
            self.assertIn("repository: UST-PACE/Intent-to-spec-accelerator", text)
            self.assertIn("secrets.I2S_ACCELERATOR_TOKEN", text)
            self.assertIn(config["commit"], text)
            self.assertIn("persist-credentials: false", text)
            self.assertNotIn("__I2S_REF__", text)
        metrics = (ROOT / ".github/workflows/i2s-metrics.yml").read_text(encoding="utf-8")
        self.assertIn("contents: read", metrics)
        self.assertNotIn("git push", metrics)

    def test_generated_files_match_the_installed_accelerator(self):
        from i2s.adapters.copilot import drift

        self.assertEqual(drift(ROOT), [])
        self.assertFalse((ROOT / "vendor/ust-i2s/VENDORED.json").exists())

    def test_local_demo_context_resolves_current_default_branch(self):
        config = json.loads((ROOT / ".i2s-demo.json").read_text(encoding="utf-8"))
        self.assertEqual(config["context_repository"], "amithp-ust/shield-context")
        self.assertNotIn("context_ref", config)
        self.assertTrue((ROOT / "scripts/prepare-demo.ps1").is_file())
        setup = (ROOT / "scripts/prepare-demo.ps1").read_text(encoding="utf-8")
        self.assertIn("scripts\\context_snapshot.py @snapshotArgs", setup)
        self.assertIn("$env:I2S_CONTEXT_SHA", setup)

    def test_gate_fetches_context_once_and_reads_remote_application_sources(self):
        text = (ROOT / ".github/workflows/i2s-gate.yml").read_text(encoding="utf-8")
        self.assertNotIn("vars.I2S_CONTEXT_REF", text)
        self.assertIn("vars.I2S_CONTEXT_SHA", text)
        self.assertEqual(text.count("i2s context fetch --repository"), 1)
        self.assertNotIn("python scripts/context_snapshot.py", text)
        self.assertLess(text.index("uv tool install"), text.index("i2s context fetch"))
        self.assertIn("CONTEXT_REPOSITORY: amithp-ust/shield-context", text)
        self.assertIn('--ref "$CONTEXT_SHA" --out .tools/i2s-context', text)
        self.assertNotIn("gh repo clone", text)
        self.assertNotIn("repository: amithp-ust/shield-context", text)
        self.assertIn("actions/upload-artifact@v4", text)
        self.assertIn("include-hidden-files: true", text)
        self.assertIn("--require-build-ready --context .tools/i2s-context", text)
        self.assertIn("--github-apps", text)
        self.assertIn("GH_TOKEN: ${{ secrets.I2S_APPLICATION_TOKEN || github.token }}", text)

    def test_spaces_mcp_is_enabled_without_embedded_credentials(self):
        config = json.loads((ROOT / ".vscode/mcp.json").read_text(encoding="utf-8"))
        github = config["servers"]["github"]
        self.assertEqual(github["type"], "http")
        self.assertEqual(github["url"], "https://api.githubcopilot.com/mcp/")
        self.assertIn("copilot_spaces", github["headers"]["X-MCP-Toolsets"].split(","))
        self.assertNotIn("Authorization", github["headers"])

    def test_generated_files_have_no_machine_local_paths(self):
        for folder in (ROOT / ".specify", ROOT / ".github"):
            for path in folder.rglob("*"):
                if path.is_file() and path.suffix in (".json", ".yml", ".yaml", ".md"):
                    text = path.read_text(encoding="utf-8")
                    self.assertNotIn("C:\\Users\\", text, path)
                    self.assertNotIn("C:/Users/", text, path)


if __name__ == "__main__":
    unittest.main()
