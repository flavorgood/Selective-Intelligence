from __future__ import annotations

import subprocess
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TEST_DIR = Path(__file__).resolve().parent
SKILL_ROOT = TEST_DIR.parent
SCRIPTS = SKILL_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import progress_checkpoint  # noqa: E402


class ProgressCheckpointTests(unittest.TestCase):
    def make_repository(self, root):
        root.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-b", "task/save"], cwd=root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "SI Test"], cwd=root, check=True)
        subprocess.run(["git", "config", "user.email", "si@example.invalid"], cwd=root, check=True)
        (root / "owned.txt").write_text("before\n", encoding="utf-8")
        (root / "unrelated.txt").write_text("baseline\n", encoding="utf-8")
        (root / ".gitignore").write_text(".selective-intelligence/\n", encoding="utf-8")
        subprocess.run(["git", "add", ".gitignore", "owned.txt", "unrelated.txt"], cwd=root, check=True)
        subprocess.run(["git", "commit", "-m", "baseline"], cwd=root, check=True, capture_output=True)
        return root

    def save_at(self, root, timestamp, action, *, commit=False):
        with patch.object(progress_checkpoint, "_now", return_value=timestamp):
            return progress_checkpoint.save_checkpoint(
                root=root, outcome="Continue the existing repair",
                next_safe_action=action, commit=commit,
            )

    def test_resume_uses_newer_local_progress_after_committed_checkpoint(self):
        with tempfile.TemporaryDirectory(prefix="si-resume-local-") as temporary:
            root = self.make_repository(Path(temporary))
            self.save_at(root, "2026-01-01T10:00:00+00:00", "Old action", commit=True)
            self.save_at(root, "2026-01-01T11:00:00+00:00", "Continue the uncommitted repair")
            status = progress_checkpoint.checkpoint_status(root)
            self.assertEqual(status["latestCheckpoint"]["progress"]["nextSafeAction"],
                             "Continue the uncommitted repair")
            self.assertEqual(status["checkpointSelection"]["source"], "private")

    def test_resume_keeps_newer_committed_progress_and_compares_timezones(self):
        with tempfile.TemporaryDirectory(prefix="si-resume-committed-") as temporary:
            root = self.make_repository(Path(temporary))
            self.save_at(root, "2026-01-01T10:00:00+00:00", "First action", commit=True)
            self.save_at(root, "2026-01-01T04:30:00-06:00", "New local action")
            status = progress_checkpoint.checkpoint_status(root)
            self.assertEqual(status["latestCheckpoint"]["progress"]["nextSafeAction"], "New local action")
            saved = self.save_at(root, "2026-01-01T11:00:00+00:00", "Continue after commit", commit=True)
            status = progress_checkpoint.checkpoint_status(root)
            self.assertEqual(status["latestCheckpoint"]["checkpointId"], saved["checkpointId"])
            self.assertEqual(status["checkpointSelection"]["source"], "tracked")
            self.assertNotEqual(status["latestCheckpoint"]["repository"]["headBefore"], status["currentHead"])

    def test_resume_does_not_select_private_work_from_another_checkout_context(self):
        for context in ("other_branch", "detached_head", "advanced_head"):
            with self.subTest(context=context), tempfile.TemporaryDirectory(prefix="si-resume-context-") as temporary:
                root = self.make_repository(Path(temporary))
                saved = self.save_at(root, "2026-01-01T10:00:00+00:00", "Committed action", commit=True)
                self.save_at(root, "2026-01-01T11:00:00+00:00", "Branch-local action")
                args = {
                    "other_branch": ["switch", "-c", "task/other"],
                    "detached_head": ["checkout", "--detach"],
                    "advanced_head": ["commit", "--allow-empty", "-m", "Later revision"],
                }[context]
                subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)
                status = progress_checkpoint.checkpoint_status(root)
                self.assertEqual(status["latestCheckpoint"]["checkpointId"], saved["checkpointId"])
                candidates = status["checkpointSelection"]["candidates"]
                self.assertTrue(any(c["source"] == "private" and c["status"] == "rejected" for c in candidates))

    def test_resume_reports_conflicting_equal_time_checkpoints(self):
        with tempfile.TemporaryDirectory(prefix="si-resume-conflict-") as temporary:
            root = self.make_repository(Path(temporary))
            self.save_at(root, "2026-01-01T10:00:00+00:00", "Committed action", commit=True)
            self.save_at(root, "2026-01-01T04:00:00-06:00", "Different local action")
            status = progress_checkpoint.checkpoint_status(root)
            self.assertIsNone(status["latestCheckpoint"])
            self.assertEqual(status["checkpointSelection"]["status"], "conflict")

    def test_resume_reports_invalid_local_records_without_hiding_valid_progress(self):
        for invalid in ("{", "wrong_schema", "naive_time", "missing_progress",
                        "empty_next_action", "missing_identifier", "invalid_utf8"):
            with self.subTest(invalid=invalid), tempfile.TemporaryDirectory(prefix="si-resume-invalid-") as temporary:
                root = self.make_repository(Path(temporary))
                saved = self.save_at(root, "2026-01-01T10:00:00+00:00", "Committed action", commit=True)
                self.save_at(root, "2026-01-01T11:00:00+00:00", "New local action")
                private = root / ".git/selective-intelligence/progress/latest.json"
                record = json.loads(private.read_text())
                if invalid == "wrong_schema":
                    record["schemaVersion"] = "invalid"
                elif invalid == "naive_time":
                    record["createdAt"] = "2026-01-01T11:00:00"
                elif invalid == "missing_progress":
                    del record["progress"]
                elif invalid == "empty_next_action":
                    record["progress"]["nextSafeAction"] = " "
                elif invalid == "missing_identifier":
                    del record["checkpointId"]
                if invalid == "invalid_utf8":
                    private.write_bytes(b"\xff")
                else:
                    private.write_text("{" if invalid == "{" else json.dumps(record))
                status = progress_checkpoint.checkpoint_status(root)
                self.assertEqual(status["latestCheckpoint"]["checkpointId"], saved["checkpointId"])
                self.assertTrue(any(c["status"] == "rejected" for c in status["checkpointSelection"]["candidates"]))

    def test_resume_handles_non_git_project_and_empty_project(self):
        with tempfile.TemporaryDirectory(prefix="si-resume-no-git-") as temporary:
            root = Path(temporary)
            # Some restricted executors place temporary directories inside the
            # working repository. Keep this non-Git fixture genuinely separate.
            with patch.dict("os.environ", {"GIT_CEILING_DIRECTORIES": str(root.parent)}):
                self.assertIsNone(progress_checkpoint.checkpoint_status(root)["latestCheckpoint"])
                saved = self.save_at(root, "2026-01-01T10:00:00+00:00", "Continue local work")
                status = progress_checkpoint.checkpoint_status(root)
            self.assertEqual(status["latestCheckpoint"]["checkpointId"], saved["checkpointId"])
            self.assertEqual(len(status["checkpointSelection"]["candidates"]), 1)

    def test_resume_rejects_checkpoint_symlink(self):
        with tempfile.TemporaryDirectory(prefix="si-resume-symlink-") as temporary:
            root = self.make_repository(Path(temporary) / "repo")
            saved = self.save_at(root, "2026-01-01T10:00:00+00:00", "Committed action", commit=True)
            self.save_at(root, "2026-01-01T11:00:00+00:00", "Local action")
            private = root / ".git/selective-intelligence/progress/latest.json"
            outside = Path(temporary) / "outside.json"
            private.replace(outside)
            try:
                private.symlink_to(outside)
            except (NotImplementedError, OSError):
                self.skipTest("This platform cannot create symlinks")
            status = progress_checkpoint.checkpoint_status(root)
            self.assertEqual(status["latestCheckpoint"]["checkpointId"], saved["checkpointId"])
            self.assertTrue(any(c["status"] == "rejected" for c in status["checkpointSelection"]["candidates"]))

    def test_preserves_unrelated_staged_and_unstaged_work_with_ignored_state(self):
        with tempfile.TemporaryDirectory(prefix="si-progress-selective-") as temporary:
            root = self.make_repository(Path(temporary))
            (root / "owned.txt").write_text("after\n", encoding="utf-8")
            (root / "unrelated.txt").write_text("staged change\n", encoding="utf-8")
            subprocess.run(["git", "add", "unrelated.txt"], cwd=root, check=True)
            (root / "unrelated.txt").write_text("staged plus later work\n", encoding="utf-8")
            staged_before = subprocess.check_output(["git", "show", ":unrelated.txt"], cwd=root)
            result = progress_checkpoint.save_checkpoint(
                root=root, outcome="Save the owned change", next_safe_action="Continue",
                paths=["owned.txt"], commit=True,
            )
            self.assertTrue(result["committed"])
            self.assertEqual(subprocess.check_output(["git", "show", "HEAD:unrelated.txt"], cwd=root), b"baseline\n")
            self.assertEqual(subprocess.check_output(["git", "show", ":unrelated.txt"], cwd=root), staged_before)
            self.assertEqual((root / "unrelated.txt").read_text(), "staged plus later work\n")
            self.assertEqual(subprocess.check_output(["git", "show", "HEAD:owned.txt"], cwd=root), b"after\n")
            self.assertEqual(subprocess.check_output(["git", "status", "--porcelain"], cwd=root).decode().splitlines(), ["MM unrelated.txt"])

    def test_selected_filename_is_literal_and_directory_selection_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="si-progress-literal-") as temporary:
            root = self.make_repository(Path(temporary))
            (root / "owned[1].txt").write_text("selected\n")
            (root / "owned1.txt").write_text("unrelated\n")
            progress_checkpoint.save_checkpoint(
                root=root, outcome="Save one literal filename", next_safe_action="Continue",
                paths=["owned[1].txt"], commit=True,
            )
            self.assertEqual(subprocess.check_output(["git", "show", "HEAD:owned[1].txt"], cwd=root), b"selected\n")
            self.assertIn("?? owned1.txt", subprocess.check_output(["git", "status", "--porcelain"], cwd=root).decode())
            (root / "folder").mkdir()
            with self.assertRaises(progress_checkpoint.ProgressCheckpointError):
                progress_checkpoint.save_checkpoint(
                    root=root, outcome="Save selected work", next_safe_action="Select files",
                    paths=["folder"], commit=True,
                )

    def test_unverified_accepted_push_keeps_an_honest_receipt(self):
        with tempfile.TemporaryDirectory(prefix="si-progress-remote-") as temporary:
            root = self.make_repository(Path(temporary) / "work")
            remote = Path(temporary) / "remote.git"
            subprocess.run(["git", "init", "--bare", str(remote)], check=True, capture_output=True)
            subprocess.run(["git", "remote", "add", "origin", str(remote)], cwd=root, check=True)
            original_run = progress_checkpoint._run
            for verification in (
                subprocess.CompletedProcess([], 1, "", "verification unavailable"),
                subprocess.CompletedProcess([], 0, "0" * 40 + "\trefs/heads/task/save\n", ""),
            ):
                def unavailable(project_root, *args, **kwargs):
                    if args[:2] == ("git", "ls-remote"):
                        return verification
                    return original_run(project_root, *args, **kwargs)
                with patch.object(progress_checkpoint, "_run", side_effect=unavailable):
                    with self.assertRaises(progress_checkpoint.ProgressCheckpointError):
                        progress_checkpoint.save_checkpoint(
                            root=root, outcome="Save remotely", next_safe_action="Inspect remote state",
                            paths=["owned.txt"], commit=True, push=True,
                        )
                operation = json.loads((root / ".git/selective-intelligence/progress/last-operation.json").read_text())
                self.assertTrue(operation["committed"])
                self.assertTrue(operation["pushAccepted"])
                self.assertFalse(operation["pushed"])
                self.assertFalse(operation["remoteVerified"])
                remote_head = subprocess.check_output(["git", "--git-dir", str(remote), "rev-parse", "refs/heads/task/save"]).decode().strip()
                self.assertEqual(remote_head, operation["commitSha"])

    def test_self_test_preserves_pushes_and_bounds_usage(self):
        result = progress_checkpoint.self_test()
        self.assertEqual(result["status"], "pass")
        self.assertTrue(result["checkpoint"]["committed"])
        self.assertTrue(result["checkpoint"]["pushed"])
        self.assertEqual(result["remoteHead"], result["checkpoint"]["commitSha"])
        self.assertTrue(result["checkpoint"]["remoteVerified"])
        self.assertEqual(result["checkpoint"]["remoteHead"], result["checkpoint"]["commitSha"])
        self.assertEqual(result["tracked"], [".selective-intelligence/progress/latest.json"])
        self.assertTrue(any(line.endswith(" unrelated.txt") for line in result["workingTree"]))
        self.assertEqual(result["usage"]["limits"]["filesPerBatch"], 12)
        self.assertEqual(result["usage"]["limits"]["bytesPerBatch"], 65_536)
        self.assertEqual(result["usage"]["limits"]["batchesBeforeDecision"], 3)

    def test_protected_branch_requires_exact_authority(self):
        with tempfile.TemporaryDirectory(prefix="si-progress-protected-") as temporary:
            root = Path(temporary)
            subprocess.run(["git", "init", "-b", "main"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "SI Test"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "si@example.invalid"], cwd=root, check=True)
            (root / "owned.txt").write_text("before\n", encoding="utf-8")
            subprocess.run(["git", "add", "owned.txt"], cwd=root, check=True)
            subprocess.run(["git", "commit", "-m", "baseline"], cwd=root, check=True, capture_output=True)
            (root / "owned.txt").write_text("after\n", encoding="utf-8")
            with self.assertRaises(progress_checkpoint.ProgressCheckpointError):
                progress_checkpoint.save_checkpoint(
                    root=root,
                    outcome="Do not checkpoint directly to main",
                    completed=["Owned file changed"],
                    next_safe_action="Move work to a task branch",
                    paths=["owned.txt"],
                    commit=True,
                )

    def test_release_branch_prefix_is_also_protected(self):
        with tempfile.TemporaryDirectory(prefix="si-progress-release-") as temporary:
            root = Path(temporary)
            subprocess.run(["git", "init", "-b", "release/1.0.7"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "SI Test"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "si@example.invalid"], cwd=root, check=True)
            (root / "owned.txt").write_text("before\n", encoding="utf-8")
            subprocess.run(["git", "add", "owned.txt"], cwd=root, check=True)
            subprocess.run(["git", "commit", "-m", "baseline"], cwd=root, check=True, capture_output=True)
            (root / "owned.txt").write_text("after\n", encoding="utf-8")
            with self.assertRaises(progress_checkpoint.ProgressCheckpointError):
                progress_checkpoint.save_checkpoint(
                    root=root,
                    outcome="Do not checkpoint directly to a release branch",
                    completed=["Owned file changed"],
                    next_safe_action="Move work to a task branch",
                    paths=["owned.txt"],
                    commit=True,
                )

    def test_push_requires_commit(self):
        with tempfile.TemporaryDirectory(prefix="si-progress-no-git-") as temporary:
            with self.assertRaises(progress_checkpoint.ProgressCheckpointError):
                progress_checkpoint.save_checkpoint(
                    root=Path(temporary),
                    outcome="Invalid push request",
                    next_safe_action="Create a task branch",
                    push=True,
                )

    def test_usage_governor_blocks_fourth_batch_and_overlapping_owner(self):
        with tempfile.TemporaryDirectory(prefix="si-usage-") as temporary:
            root = self.make_repository(Path(temporary))
            progress_checkpoint.usage_start(root, "Inspect one bounded question")
            for index in range(3):
                status = progress_checkpoint.usage_record(
                    root,
                    kind="inspection",
                    question="Which module owns the public profile?",
                    owner="worker-1",
                    file_count=3,
                    byte_count=4096,
                    impact="proof",
                    result=f"batch {index + 1}",
                )
            self.assertTrue(status["decisionRequired"])
            with self.assertRaises(progress_checkpoint.ProgressCheckpointError):
                progress_checkpoint.usage_record(
                    root,
                    kind="search",
                    question="Which module owns the public profile?",
                    owner="worker-1",
                    file_count=1,
                    byte_count=100,
                    impact="proof",
                    result="fourth batch",
                )
            progress_checkpoint.usage_decide(root, action="narrow", summary="Use the selected route owner")
            with self.assertRaises(progress_checkpoint.ProgressCheckpointError):
                progress_checkpoint.usage_record(
                    root,
                    kind="inspection",
                    question="Which module owns the public profile?",
                    owner="worker-2",
                    file_count=1,
                    byte_count=100,
                    impact="proof",
                    result="duplicate owner",
                )


if __name__ == "__main__":
    unittest.main()
