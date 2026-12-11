from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

TEST_DIR = Path(__file__).resolve().parent
SKILL_ROOT = TEST_DIR.parent
SCRIPTS = SKILL_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import release  # noqa: E402

SKIPPED, PASSED = release.PLATFORM_CONTROL_VARIANTS[0]


class PlatformVariantNormalizationTests(unittest.TestCase):
    def test_linux_passed_variant_normalizes_to_recorded_skip(self):
        normalized, errors = release.normalize_executed_controls(
            ["a", PASSED, "b"], symlink_capable=True
        )
        self.assertEqual(errors, [])
        self.assertEqual(normalized, ["a", SKIPPED, "b"])

    def test_windows_skip_variant_is_unchanged(self):
        normalized, errors = release.normalize_executed_controls(
            ["a", SKIPPED, "b"], symlink_capable=False
        )
        self.assertEqual(errors, [])
        self.assertEqual(normalized, ["a", SKIPPED, "b"])

    def test_skip_on_symlink_capable_platform_is_an_error(self):
        _, errors = release.normalize_executed_controls(
            ["a", SKIPPED], symlink_capable=True
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("skipped on a platform that can create symlinks", errors[0])

    def test_pass_claim_without_symlink_capability_is_an_error(self):
        _, errors = release.normalize_executed_controls(
            ["a", PASSED], symlink_capable=False
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("cannot create symlinks", errors[0])

    def test_both_variants_claimed_is_an_error(self):
        _, errors = release.normalize_executed_controls(
            [SKIPPED, PASSED], symlink_capable=True
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("both the skipped and passed variants", errors[0])

    def test_recorded_evidence_binds_linux_executed_list(self):
        version = (SKILL_ROOT / "VERSION").read_text(encoding="utf-8").strip()
        record = json.loads(
            (SKILL_ROOT / "evals" / f"results-{version}.json").read_text(encoding="utf-8")
        )
        deterministic = record["deterministic_controls"]
        coverage = deterministic["coverage"]
        # Recorded evidence is self-consistent on its recording platform.
        self.assertEqual(
            deterministic["executed_controls_sha256"],
            release.string_list_sha256(coverage),
        )
        # The same controls executed on a symlink-capable platform (passed
        # variant instead of the recorded skip) normalize back to the
        # recorded identity; on a platform without symlink privilege the
        # recorded list executes unchanged.
        linux_executed = [PASSED if item == SKIPPED else item for item in coverage]
        normalized, errors = release.normalize_executed_controls(
            linux_executed, symlink_capable=True
        )
        self.assertEqual(errors, [])
        self.assertEqual(
            release.string_list_sha256(normalized),
            deterministic["executed_controls_sha256"],
        )
        normalized, errors = release.normalize_executed_controls(
            coverage, symlink_capable=False
        )
        self.assertEqual(errors, [])
        self.assertEqual(normalized, coverage)


if __name__ == "__main__":
    unittest.main()
