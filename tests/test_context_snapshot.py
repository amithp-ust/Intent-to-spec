import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("context_snapshot", ROOT / "scripts/context_snapshot.py")
snapshot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snapshot)
REPOSITORY = "amithp-ust/shield-context"
COMMIT = "a" * 40


class SnapshotTests(unittest.TestCase):
    def test_default_branch_is_resolved_once_even_with_legacy_environment_pin(self):
        with patch.dict(os.environ, {"I2S_CONTEXT_REF": "b" * 40}), patch.object(
            snapshot, "command", side_effect=[
                '{"default_branch": "release/approved"}', json.dumps({"sha": COMMIT}),
            ]
        ) as command:
            result = snapshot.resolve(REPOSITORY)
        self.assertEqual(result["sha"], COMMIT)
        self.assertEqual(result["selection"], "default-branch")
        self.assertEqual(command.call_args_list[1].args[0][-1],
                         f"repos/{REPOSITORY}/commits/release%2Fapproved")
        self.assertEqual(command.call_count, 2)

    def test_explicit_sha_override_is_validated_and_resolved(self):
        with patch.object(snapshot, "command", side_effect=[
            '{"default_branch": "main"}', json.dumps({"sha": COMMIT}),
        ]) as command:
            result = snapshot.resolve(REPOSITORY, COMMIT)
        self.assertEqual(result["selection"], "sha-override")
        self.assertTrue(command.call_args.args[0][-1].endswith(COMMIT))
        for invalid in ("main", "latest", "a" * 7, "A" * 40, " "):
            with self.subTest(invalid=invalid), patch.object(snapshot, "command") as command:
                with self.assertRaisesRegex(ValueError, "full lowercase"):
                    snapshot.resolve(REPOSITORY, invalid)
                command.assert_not_called()

    def test_invalid_repository_and_incomplete_api_results_are_refused(self):
        for invalid in ("", "../context", "owner/repo/extra", "owner/repo\n"):
            with self.subTest(repository=invalid), patch.object(snapshot, "command") as command:
                with self.assertRaises(ValueError):
                    snapshot.resolve(invalid)
                command.assert_not_called()
        for metadata, commit in (({}, {}), ({"default_branch": "main"}, {"sha": "short"}),
                                 ({"default_branch": "main"}, {"sha": "b" * 40})):
            with self.subTest(commit=commit), patch.object(snapshot, "command", side_effect=[
                json.dumps(metadata), json.dumps(commit),
            ]):
                with self.assertRaises(ValueError):
                    snapshot.resolve(REPOSITORY, COMMIT)

    def test_api_failure_refuses_without_writing_an_approval_shaped_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "snapshot.json"
            failure = subprocess.CalledProcessError(1, ["gh", "api"], stderr="authentication failed")
            with patch.object(snapshot, "command", side_effect=failure), \
                    contextlib.redirect_stderr(io.StringIO()) as stderr:
                result = snapshot.main(["--repository", REPOSITORY, "--snapshot", str(target)])
            self.assertEqual(result, 1)
            self.assertIn("authentication failed", stderr.getvalue())
            self.assertFalse(target.exists())

    def test_records_the_same_sha_in_local_snapshot_actions_output_and_summary(self):
        resolved = {"repository": REPOSITORY, "sha": COMMIT, "selection": "default-branch"}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target, output, summary = [root / name for name in ("snapshot.json", "output", "summary")]
            with patch.object(snapshot, "resolve", return_value=resolved), patch.dict(
                os.environ, {"GITHUB_OUTPUT": str(output), "GITHUB_STEP_SUMMARY": str(summary)}
            ), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(snapshot.main([
                    "--repository", REPOSITORY, "--snapshot", str(target),
                ]), 0)
            self.assertEqual(json.loads(target.read_text())["sha"], COMMIT)
            self.assertEqual(output.read_text(), f"sha={COMMIT}\n")
            self.assertIn(COMMIT, summary.read_text())

    def test_checkout_preserves_dirty_context_even_when_head_would_match(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(snapshot, "command", side_effect=[
                str(root), f"https://github.com/{REPOSITORY}.git", " M context/glossary.yaml",
            ]) as command:
                with self.assertRaisesRegex(ValueError, "local changes"):
                    snapshot.checkout({"repository": REPOSITORY, "sha": COMMIT}, root)
            self.assertFalse(any("fetch" in call.args[0] or "switch" in call.args[0]
                                 for call in command.call_args_list))

    def test_checkout_refuses_wrong_origin_before_fetch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(snapshot, "command", side_effect=[
                str(root), "https://github.com/someone/other.git",
            ]) as command:
                with self.assertRaisesRegex(ValueError, "not the expected"):
                    snapshot.checkout({"repository": REPOSITORY, "sha": COMMIT}, root)
            self.assertEqual(command.call_count, 2)

    def test_checkout_uses_only_the_already_resolved_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(snapshot, "command", side_effect=[
                str(root), f"git@github.com:{REPOSITORY}.git", "", "", "", COMMIT,
            ]) as command:
                snapshot.checkout({"repository": REPOSITORY, "sha": COMMIT}, root)
            self.assertEqual(command.call_args_list[3].args[0][-3:], ["fetch", "origin", COMMIT])
            self.assertEqual(command.call_args_list[4].args[0][-3:], ["switch", "--detach", COMMIT])

    def test_new_clone_has_a_working_tree_before_dirty_check(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "new-context"
            with patch.object(snapshot, "command", side_effect=[
                "", str(root), f"https://github.com/{REPOSITORY}.git", "", "", "", COMMIT,
            ]) as command:
                snapshot.checkout({"repository": REPOSITORY, "sha": COMMIT}, root)
            self.assertEqual(command.call_args_list[0].args[0],
                             ["git", "clone", f"https://github.com/{REPOSITORY}.git", str(root)])

    def test_changed_context_and_profile_invalidate_prior_approval(self):
        sys.path.insert(0, str(ROOT / "vendor/ust-i2s/src"))
        from i2s import scorecard
        from i2s.gate.engine import load_rubric

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            feature, context = root / "feature", root / "context"
            feature.mkdir()
            context.mkdir()
            (feature / "spec.md").write_text("# Test fixture\n", encoding="utf-8")
            glossary = context / "glossary.yaml"
            glossary.write_text("terms: []\n", encoding="utf-8")
            profile = {"test": "original"}
            scorecard.append(feature, {
                "passed": True, "ready_for_build": True,
                "judge": {"provider": "mock"},
                "fingerprint": scorecard.fingerprint(feature),
                "context_fingerprint": scorecard.context_fingerprint(context),
                "profile_fingerprint": scorecard.digest(profile),
                "rubric_fingerprint": scorecard.digest(load_rubric()),
            })
            self.assertIsNotNone(scorecard.latest_passing(
                feature, context_dir=context, profile=profile, require_build_ready=True))
            self.assertIsNone(scorecard.latest_passing(feature, profile={"test": "changed"}))
            glossary.write_text("terms: []\n# approved context changed\n", encoding="utf-8")
            self.assertIsNone(scorecard.latest_passing(feature, context_dir=context, profile=profile))


if __name__ == "__main__":
    unittest.main()
