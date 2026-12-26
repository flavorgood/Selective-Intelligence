"""Run the exact canonical binding fixtures against the packaged adapter engine."""
from pathlib import Path
import os
import subprocess
import sys
import unittest


class AdapterWorkerBindingTests(unittest.TestCase):
    def test_adapter_engine_replays_canonical_worker_binding_suite(self):
        test_dir = Path(__file__).resolve().parent
        repo = test_dir.parents[2]
        adapter = repo / "adapters" / "chatgpt" / "selective-intelligence" / "scripts"
        self.assertTrue((adapter / "build_engine.py").is_file())
        env = {**os.environ, "SI_WORKER_BINDING_SCRIPT_DIR": str(adapter),
               "PYTHONDONTWRITEBYTECODE": "1"}
        proc = subprocess.run(
            [sys.executable, str(test_dir / "test_product_model_worker_binding.py"), "-v"],
            cwd=repo, env=env, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("test_explicit_manual_mode_remains_unattested_on_every_adapter_label",
                      proc.stderr + proc.stdout)


if __name__ == "__main__":
    unittest.main()
