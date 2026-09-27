"""The versioned API contract must not capture the generator host's paths."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


SPEC = importlib.util.spec_from_file_location("manifest_generator", Path(__file__).with_name("gen_manifest.py"))
generator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generator)


class ManifestPortabilityTests(unittest.TestCase):
    def test_local_project_identity_is_not_written_to_manifest(self):
        with tempfile.TemporaryDirectory(prefix="bridge manifest ") as directory:
            root = Path(directory)
            project = root / "host" / "Host.uproject"
            plugin = project.parent / "Plugins/UnrealBridge/Plugin/UnrealBridge"
            plugin.mkdir(parents=True)
            (plugin / "UnrealBridge.uplugin").write_text("{}", encoding="utf-8")
            manifest = {
                "project_path": str(project), "ue_version": "5.8.3", "generated_at": "test",
                "libraries": {}, "enums": {}, "structs": {},
            }
            response = SimpleNamespace(returncode=0, stdout=json.dumps({
                "success": True, "output": json.dumps(manifest),
            }), stderr="")
            output = root / "contract.json"
            wrapper = root / "wrapper.py"
            with patch.object(generator.sys, "argv", [
                "gen_manifest.py", "--out", str(output), "--wrapper-out", str(wrapper),
            ]), patch("subprocess.run", return_value=response), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(generator._cli(), 0)
            saved = json.loads(output.read_text(encoding="utf-8"))
            self.assertNotIn("project_path", saved)
            self.assertEqual(saved["ue_version"], "5.8.3")
            self.assertNotIn(str(root), output.read_text(encoding="utf-8"))
            self.assertEqual(wrapper.read_bytes(), (plugin / "Content/Python/unreal_bridge.py").read_bytes())
            self.assertFalse((project.parent / "Plugins/UnrealBridge/Content").exists())


if __name__ == "__main__":
    unittest.main()
