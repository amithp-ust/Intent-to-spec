import json
import re
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACCELERATOR = "e3a548ead90205c495cc699a9f26623e2db0b382"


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
        interview = (ROOT / ".github/skills/i2s-interview/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Adapted grilling method", interview)
        self.assertIn("At most 3 questions per round", interview)
        self.assertIn("Copyright (c) 2026 Matt Pocock", interview)
        review = (ROOT / ".github/skills/i2s-clarity-review/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("four concurrent calls", review)
        self.assertIn("requirement tables", review)
        for name in ("interview", "context", "gate"):
            self.assertTrue((ROOT / f".github/skills/speckit-ust-i2s-{name}/SKILL.md").is_file())

    def test_workflows_install_the_committed_vendor_without_accelerator_tokens(self):
        for name in ("i2s-gate", "i2s-metrics", "copilot-setup-steps"):
            text = (ROOT / f".github/workflows/{name}.yml").read_text(encoding="utf-8")
            self.assertIn("uv tool install --from ./vendor/ust-i2s ust-i2s", text)
            self.assertNotIn("I2S_ACCELERATOR_TOKEN", text)
            self.assertNotIn("repository: UST-PACE", text)
            self.assertNotIn("__I2S_REF__", text)
        metrics = (ROOT / ".github/workflows/i2s-metrics.yml").read_text(encoding="utf-8")
        self.assertIn("contents: read", metrics)
        self.assertNotIn("git push", metrics)

    def test_vendor_manifest_and_generated_files_match_the_committed_source(self):
        sys.path.insert(0, str(ROOT / "vendor/ust-i2s/src"))
        from i2s.vendoring import verify
        from i2s.adapters.copilot import drift

        manifest = verify(ROOT / "vendor/ust-i2s")
        self.assertEqual(manifest["source_commit"], ACCELERATOR)
        self.assertEqual(manifest["source_repository"], "UST-PACE/Intent-to-spec-accelerator")
        self.assertEqual(drift(ROOT), [])
        self.assertIn("speckit/preset-ust-i2s/templates/tasks-template.md", manifest["files"])

    def test_local_demo_context_resolves_current_default_branch(self):
        config = json.loads((ROOT / ".i2s-demo.json").read_text(encoding="utf-8"))
        self.assertEqual(config["context_repository"], "amithp-ust/shield-context")
        self.assertNotIn("context_ref", config)
        self.assertTrue((ROOT / "scripts/prepare-demo.ps1").is_file())
        setup = (ROOT / "scripts/prepare-demo.ps1").read_text(encoding="utf-8")
        self.assertIn("scripts\\context_snapshot.py @snapshotArgs", setup)
        self.assertIn("$env:I2S_CONTEXT_SHA", setup)

    def test_gate_resolves_context_once_and_checks_out_the_resolved_sha(self):
        text = (ROOT / ".github/workflows/i2s-gate.yml").read_text(encoding="utf-8")
        self.assertNotIn("vars.I2S_CONTEXT_REF", text)
        self.assertIn("vars.I2S_CONTEXT_SHA", text)
        self.assertEqual(text.count("python scripts/context_snapshot.py"), 1)
        self.assertIn("ref: ${{ steps.context.outputs.sha }}", text)
        self.assertIn("Verify immutable context checkout", text)
        self.assertIn("actions/upload-artifact@v4", text)
        self.assertIn("include-hidden-files: true", text)
        self.assertIn("--require-build-ready --context .i2s-context", text)

    def test_generated_files_have_no_machine_local_paths(self):
        for folder in (ROOT / ".specify", ROOT / ".github"):
            for path in folder.rglob("*"):
                if path.is_file() and path.suffix in (".json", ".yml", ".yaml", ".md"):
                    text = path.read_text(encoding="utf-8")
                    self.assertNotIn("C:\\Users\\", text, path)
                    self.assertNotIn("C:/Users/", text, path)


if __name__ == "__main__":
    unittest.main()
