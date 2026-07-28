"""Provider contract, Kimi CLI bridge, redaction, and honest labelling."""
from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

TEST_DIR = Path(__file__).resolve().parent
SKILL_ROOT = TEST_DIR.parent
SCRIPTS = SKILL_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import capabilities as CAP
import providers as PR
import si_projection as SP

IS_WINDOWS = os.name == "nt"


def write_kimi_stub(directory: Path, body: str) -> str:
    """Create a real executable that stands in for the kimi CLI.

    Using a genuine subprocess (not a mock) is the point: it exercises argv
    handling, exit codes, stdout/stderr capture and the timeout path for real.
    """
    script = directory / "kimi_stub.py"
    script.write_text(textwrap.dedent(body), encoding="utf-8")
    if IS_WINDOWS:
        launcher = directory / "kimi.cmd"
        launcher.write_text(f'@echo off\r\n"{sys.executable}" "{script}" %*\r\n', encoding="utf-8")
    else:
        launcher = directory / "kimi"
        launcher.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n', encoding="utf-8")
        launcher.chmod(launcher.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return str(launcher)


PROPOSAL = {
    "reasoningSummary": "Add the requested module.",
    "proposedActions": [{"kind": "filesystem.write", "path": "app.js"}],
    "files": {"app.js": "console.log('ok');\n"},
    "uncertainty": {"level": "low", "notes": "bounded task"},
}

STUB_OK = """
    import json, sys
    args = sys.argv[1:]
    assert "--output-format" in args and args[args.index("--output-format") + 1] == "stream-json"
    assert "--model" in args
    print(json.dumps({"type": "start"}))
    print("not json at all")
    print(json.dumps({"type": "result", "result": %s}))
""" % json.dumps(json.dumps(PROPOSAL))


class RedactionTests(unittest.TestCase):
    def test_credential_shapes_are_redacted_not_echoed(self):
        for secret in (
            "api_key = sk-abcdefghijklmnopqrstuvwx",
            "token: ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ012345",
            "AKIAIOSFODNN7EXAMPLE",
            "-----BEGIN RSA PRIVATE KEY-----",
        ):
            redacted = PR.redact(secret)
            self.assertIn("[REDACTED]", redacted, msg=secret)
            self.assertNotIn("EXAMPLE", PR.redact("AKIAIOSFODNN7EXAMPLE"))

    def test_packet_containing_a_secret_is_refused_before_the_provider(self):
        provider = PR.KimiCodeProvider(executable=__file__)  # any real file resolves
        with self.assertRaises(PR.ProviderRefused):
            provider.run({"context": "password = hunter2hunter2"})

    def test_find_secrets_reports_pattern_names_not_values(self):
        found = PR.find_secrets("secret=supersecretvalue123")
        self.assertTrue(found)
        self.assertFalse(any("supersecretvalue123" in name for name in found))


class StreamJsonTests(unittest.TestCase):
    def test_malformed_lines_are_skipped_and_counted(self):
        payload, note = PR.parse_stream_json(
            '{"type":"tick"}\ngarbage\n{"reasoningSummary":"x","proposedActions":[]}\n'
        )
        self.assertIsNotNone(payload)
        self.assertEqual(payload["reasoningSummary"], "x")
        self.assertIn("1 malformed", note)

    def test_result_string_is_unwrapped_once(self):
        payload, note = PR.parse_stream_json(json.dumps({"result": json.dumps(PROPOSAL)}))
        self.assertEqual(payload["files"], PROPOSAL["files"])
        self.assertIn("unwrapped", note)

    def test_output_with_no_proposal_fails_closed(self):
        payload, note = PR.parse_stream_json('{"type":"tick"}\n{"type":"done"}')
        self.assertIsNone(payload)
        self.assertIn("no event carried a proposal", note)

    def test_presentation_text_alone_is_not_scraped(self):
        payload, note = PR.parse_stream_json("Here is your code:\n\n  console.log(1)\n")
        self.assertIsNone(payload)
        self.assertIn("no JSON objects", note)


class KimiHealthTests(unittest.TestCase):
    def test_missing_executable_is_not_installed(self):
        provider = PR.KimiCodeProvider(executable=str(TEST_DIR / "definitely-not-here"))
        health = provider.health_check()
        self.assertEqual(health["status"], "not_installed")
        self.assertFalse(health["ready"])

    def test_file_existing_is_not_readiness(self):
        """A binary that exists but fails --version must never report ready."""
        with tempfile.TemporaryDirectory() as tmp:
            exe = write_kimi_stub(Path(tmp), "import sys; sys.exit(9)")
            health = PR.KimiCodeProvider(executable=exe).health_check()
            self.assertEqual(health["status"], "version_failed")
            self.assertFalse(health["ready"])

    def test_unauthenticated_is_detected_without_exposing_credentials(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = write_kimi_stub(
                Path(tmp),
                """
                import sys
                sys.stderr.write("Error: not logged in. Run `kimi login`.\\n")
                sys.exit(1)
                """,
            )
            health = PR.KimiCodeProvider(executable=exe).health_check()
            self.assertEqual(health["status"], "unauthenticated")
            self.assertIs(health["authenticated"], False)

    def test_quota_or_membership_limit_is_distinguished_from_auth(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = write_kimi_stub(
                Path(tmp),
                """
                import sys
                if "--version" in sys.argv:
                    print("kimi 1.2.3")
                    sys.exit(0)
                sys.stderr.write("K3 requires Moderato membership or above\\n")
                sys.exit(1)
                """,
            )
            health = PR.KimiCodeProvider(executable=exe).health_check()
            self.assertEqual(health["status"], "quota_exhausted")
            self.assertIs(health["authenticated"], True)

    def test_model_absent_from_listing_is_model_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = write_kimi_stub(
                Path(tmp),
                """
                import sys
                if "--version" in sys.argv:
                    print("kimi 1.2.3")
                else:
                    print("k2\\nk2-turbo")
                sys.exit(0)
                """,
            )
            health = PR.KimiCodeProvider(executable=exe, model="k3").health_check()
            self.assertEqual(health["status"], "model_unavailable")
            self.assertFalse(health["modelAvailable"])

    def test_ready_reports_hosted_inference_never_local(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = write_kimi_stub(
                Path(tmp),
                """
                import sys
                print("kimi 1.2.3" if "--version" in sys.argv else "k3")
                sys.exit(0)
                """,
            )
            health = PR.KimiCodeProvider(executable=exe, model="k3").health_check()
            self.assertEqual(health["status"], "ready")
            self.assertEqual(health["inferenceLocation"], "hosted")
            self.assertFalse(health["capabilities"]["localInference"])


class KimiRunTests(unittest.TestCase):
    def _provider(self, tmp: str, body: str, **kwargs) -> PR.KimiCodeProvider:
        return PR.KimiCodeProvider(executable=write_kimi_stub(Path(tmp), body), **kwargs)

    def test_stream_json_proposal_is_parsed_into_the_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            response = self._provider(tmp, STUB_OK).run({"taskId": "t-1"})
            self.assertEqual(response["schemaVersion"], PR.RESPONSE_SCHEMA)
            self.assertEqual(response["files"], PROPOSAL["files"])
            self.assertEqual(response["provider"]["providerId"], "kimi")
            self.assertEqual(response["transport"]["inferenceLocation"], "hosted")

    def test_prompt_body_is_never_written_into_logged_argv(self):
        with tempfile.TemporaryDirectory() as tmp:
            response = self._provider(tmp, STUB_OK).run({"taskId": "t-1", "marker": "SENTINEL_VALUE"})
            argv = json.dumps(response["transport"]["argv"])
            self.assertNotIn("SENTINEL_VALUE", argv)
            self.assertIn("<packet:", argv)

    def test_timeout_produces_a_blocker_not_a_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            provider = self._provider(tmp, "import time; time.sleep(30)")
            response = provider.run({"taskId": "t-1"}, timeout=2)
            self.assertTrue(response["transport"]["timedOut"])
            self.assertEqual(response["proposedActions"], [])
            self.assertIn("timed out", response["blockers"][0])

    def test_malformed_stream_json_yields_zero_proposed_actions(self):
        with tempfile.TemporaryDirectory() as tmp:
            response = self._provider(tmp, "print('{ this is not json')").run({"taskId": "t-1"})
            self.assertEqual(response["proposedActions"], [])
            self.assertEqual(response["files"], {})
            self.assertIn("could not be parsed", response["blockers"][0])

    def test_nonzero_exit_is_classified(self):
        cases = {
            "not logged in": "not authenticated",
            "429 rate limit exceeded": "quota or membership",
            "unknown model k3": "no access to model",
        }
        for stderr, expected in cases.items():
            with tempfile.TemporaryDirectory() as tmp:
                provider = self._provider(
                    tmp,
                    f"""
                    import sys
                    sys.stderr.write({stderr!r})
                    sys.exit(1)
                    """,
                )
                response = provider.run({"taskId": "t-1"})
                self.assertIn(expected, response["blockers"][0], msg=stderr)

    def test_permission_bypass_flags_are_refused(self):
        provider = PR.KimiCodeProvider(executable=__file__)
        with self.assertRaises(PR.ProviderRefused):
            provider._invoke([__file__, "--yolo"], timeout=5)

    def test_unrelated_credentials_are_stripped_from_the_child_env(self):
        provider = PR.KimiCodeProvider(executable=__file__)
        os.environ["ANTHROPIC_API_KEY"] = "sk-should-not-propagate-000000"
        try:
            self.assertNotIn("ANTHROPIC_API_KEY", provider._env())
        finally:
            os.environ.pop("ANTHROPIC_API_KEY", None)

    def test_kimi_code_home_isolates_platynum_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            provider = PR.KimiCodeProvider(executable=__file__, home=tmp)
            self.assertEqual(provider._env()["KIMI_CODE_HOME"], tmp)


class LocalProviderTests(unittest.TestCase):
    def test_nothing_listening_reports_not_running_not_a_fallback(self):
        health = PR.LocalOpenAICompatibleProvider(base_url="http://127.0.0.1:1/v1").health_check()
        self.assertEqual(health["status"], "not_running")
        self.assertIn("will not install", health["detail"])
        self.assertEqual(health["inferenceLocation"], "local")


class RegistryTests(unittest.TestCase):
    def test_unknown_provider_fails_closed(self):
        with self.assertRaises(PR.ProviderError):
            PR.get_provider("gpt-9")

    def test_manual_provider_is_always_available_and_human_gated(self):
        health = PR.ManualPacketProvider().health_check()
        self.assertTrue(health["ready"])
        self.assertEqual(health["inferenceLocation"], "human")
        response = PR.ManualPacketProvider().run({})
        self.assertIn("worker_input_required", response["blockers"][0])

    def test_health_all_covers_every_registered_provider(self):
        reports = PR.health_all()
        self.assertEqual({r["providerId"] for r in reports}, set(PR.PROVIDER_IDS))

    def test_kimi_adapter_is_registered_in_the_capability_inventory(self):
        ids = {a["adapterId"] for a in CAP.inventory()}
        self.assertIn("kimi_cli_binary", ids)
        kimi = next(a for a in CAP.inventory() if a["adapterId"] == "kimi_cli_binary")
        # Discovering the binary must not grant reasoning capability.
        self.assertEqual(kimi["declaredCapabilities"], ["agent_cli_binary"])


class CouncilLabellingTests(unittest.TestCase):
    def test_repeated_passes_over_one_provider_are_not_independent(self):
        runs = [{"providerId": "kimi", "model": "k3"} for _ in range(3)]
        label = PR.council_labeling(runs)
        self.assertEqual(label["councilMode"], "same_provider_sequential")
        self.assertFalse(label["independentSeats"])

    def test_three_distinct_providers_are_independent_seats(self):
        runs = [
            {"providerId": "kimi", "model": "k3"},
            {"providerId": "local", "model": "qwen"},
            {"providerId": "manual", "model": "human"},
        ]
        self.assertTrue(PR.council_labeling(runs)["independentSeats"])

    def test_human_authority_is_never_satisfied_by_model_agreement(self):
        note = PR.council_labeling([{"providerId": "kimi", "model": "k3"}] * 3)["note"]
        self.assertIn("RoundTable", note)


class ProjectionTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        first = SP.render(SP.canonical_version())
        second = SP.render(SP.canonical_version())
        self.assertEqual(first, second)

    def test_generated_files_declare_they_are_not_canonical(self):
        for path, content in SP.render(SP.canonical_version()).items():
            self.assertIn("NOT CANONICAL", content, msg=path)
            self.assertIn(SP.REGENERATE_COMMAND, content, msg=path)
            self.assertIn("sha256", content, msg=path)

    def test_projection_carries_the_authority_boundary(self):
        rendered = SP.render(SP.canonical_version())
        self.assertIn("You **propose**", rendered["SYSTEM.md"])
        self.assertIn("Hooks are not a security boundary", rendered["agents/worker.md"])

    def test_check_detects_drift_after_a_hand_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "kimi"
            SP.generate(out)
            self.assertTrue(SP.check(out)["inSync"])
            (out / "SYSTEM.md").write_text("hand edited", encoding="utf-8")
            result = SP.check(out)
            self.assertFalse(result["inSync"])
            self.assertIn("SYSTEM.md", result["drifted"])

    def test_council_roles_do_not_borrow_human_seat_names(self):
        rendered = json.dumps(SP.render(SP.canonical_version()))
        for human_seat in ("Gawain", "Lancelot", "Percival"):
            self.assertNotIn(human_seat, rendered)


if __name__ == "__main__":
    unittest.main()
