from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

TEST_DIR = Path(__file__).resolve().parent
SKILL_ROOT = TEST_DIR.parent
SCRIPTS = SKILL_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.dont_write_bytecode = True
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

import eval as EVAL  # noqa: E402
import feedback  # noqa: E402
import release  # noqa: E402


def control_digest(names: list[str]) -> str:
    payload = json.dumps(names, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


class DeterministicControlIdentityTests(unittest.TestCase):
    def test_live_controls_use_canonical_symlink_identities(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "eval.py"), "controls", "--json", "--skip-release"],
            cwd=SKILL_ROOT,
            check=False,
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        names = payload["passed"]
        self.assertIn(EVAL.CANONICAL_FEEDBACK_SYMLINK_CONTROL, names)
        self.assertTrue(EVAL.PLATFORM_SKIP_CONTROL_NAMES.isdisjoint(names))
        version = (SKILL_ROOT / "VERSION").read_text(encoding="utf-8").strip()
        record = json.loads((SKILL_ROOT / "evals" / f"results-{version}.json").read_text(encoding="utf-8"))
        deterministic = record["deterministic_controls"]
        self.assertEqual(deterministic["coverage"], names)
        self.assertEqual(deterministic["executed_controls_sha256"], control_digest(names))
        self.assertEqual(deterministic["executed_controls_sha256"], release.string_list_sha256(names))
        self.assertTrue(release.PLATFORM_SKIP_CONTROL_NAMES.isdisjoint(deterministic["coverage"]))

    def test_directory_link_fixture_is_recognized(self) -> None:
        with tempfile.TemporaryDirectory(prefix="si-control-identity-") as temporary:
            root = Path(temporary)
            target = root / "target"
            target.mkdir()
            link = root / "link"
            EVAL.create_directory_link(link, target)
            self.assertTrue(EVAL.directory_link_recognized(link))
            self.assertTrue(feedback.is_link_component(link))
            self.assertTrue(release.is_link_component(link))
            self.assertTrue(feedback.has_symlink_component(link / "events.jsonl"))
            rejected, error = release.safe_release_file(root, Path("link"))
            self.assertIsNone(rejected)
            self.assertIn("symlink component is not allowed", error or "")

    def test_junction_predicate_is_treated_as_a_link_component(self) -> None:
        junction = Mock()
        junction.is_symlink.return_value = False
        junction.is_junction.return_value = True
        self.assertTrue(feedback.is_link_component(junction))
        self.assertTrue(release.is_link_component(junction))
        self.assertTrue(EVAL.directory_link_recognized(junction))

    def test_doctor_rejects_platform_skip_identity(self) -> None:
        version = (SKILL_ROOT / "VERSION").read_text(encoding="utf-8").strip()
        with tempfile.TemporaryDirectory(prefix="si-control-identity-doctor-") as temporary:
            copied = Path(temporary) / "selective-intelligence"
            shutil.copytree(SKILL_ROOT, copied, symlinks=True)
            record_path = copied / "evals" / f"results-{version}.json"
            mutated = json.loads(record_path.read_text(encoding="utf-8"))
            coverage = [
                "feedback symlink rejection skipped (platform cannot create symlinks)"
                if item == EVAL.CANONICAL_FEEDBACK_SYMLINK_CONTROL
                else item
                for item in mutated["deterministic_controls"]["coverage"]
            ]
            mutated["deterministic_controls"]["coverage"] = coverage
            mutated["deterministic_controls"]["executed_controls_sha256"] = control_digest(coverage)
            record_path.write_text(json.dumps(mutated, indent=2) + "\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", str(copied / "scripts" / "release.py"), "doctor", "--json"],
                cwd=copied,
                check=False,
                text=True,
                capture_output=True,
            )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        errors = json.loads(result.stdout).get("errors", [])
        self.assertTrue(
            any("platform-specific skip names" in error for error in errors),
            errors,
        )
        self.assertTrue(
            any("control identity does not match" in error for error in errors),
            errors,
        )


if __name__ == "__main__":
    unittest.main()
