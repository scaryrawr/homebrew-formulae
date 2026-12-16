from contextlib import redirect_stdout
import importlib.util
import io
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "update_devpod", ROOT / "scripts/update-devpod.py",
)
UPDATER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(UPDATER)


class DevpodUpdateTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "Formula").mkdir()
        self.formula = self.root / "Formula/devpod.rb"
        content = (ROOT / "Formula/devpod.rb").read_text()
        version = re.search(r'version "([^"]+)"', content).group(1)
        self.original = content.replace(version, "0.0.7")
        self.formula.write_text(self.original)
        self.output = io.StringIO()
        output_patch = redirect_stdout(self.output)
        output_patch.__enter__()
        self.addCleanup(output_patch.__exit__, None, None, None)

    def run_update(self, tag="v0.0.8-rc.1", download=None):
        with (
            patch.object(UPDATER, "get_latest_release", return_value=tag),
            patch.object(
                UPDATER, "get_sha256", side_effect=download,
                return_value="a" * 64,
            ) as checksum,
            patch("builtins.open", side_effect=self.open_fixture),
        ):
            result = UPDATER.update_devpod_formula()
        return result, checksum

    def open_fixture(self, path, *args, **kwargs):
        return (self.root / path).open(*args, **kwargs)

    def test_updates_cli_and_desktop_assets_together(self):
        result, checksum = self.run_update()
        self.assertTrue(result, self.output.getvalue())
        base = (
            "https://github.com/scaryrawr/devpod/releases/download/v0.0.8-rc.1/"
        )
        self.assertEqual(
            {call.args[0] for call in checksum.call_args_list},
            {base + asset for asset in (
                "devpod-darwin-arm64",
                "devpod-darwin-amd64",
                "devpod-linux-arm64",
                "devpod-linux-amd64",
                "desktop-darwin-arm64-DevPod_0.0.8-rc.1_aarch64.dmg",
                "desktop-darwin-amd64-DevPod_0.0.8-rc.1_x64.dmg",
                "desktop-linux-amd64-DevPod_0.0.8-rc.1_amd64.AppImage",
            )},
        )
        content = self.formula.read_text()
        self.assertIn('version "0.0.8-rc.1"', content)
        self.assertEqual(content.count(f'sha256 "{"a" * 64}"'), 7)
        self.assertNotIn("/v0.0.7/", content)
        self.assertNotIn("DevPod_0.0.7_", content)

    def test_current_release_does_not_download_or_write(self):
        result, checksum = self.run_update(tag="v0.0.7")
        self.assertFalse(result)
        checksum.assert_not_called()
        self.assertEqual(self.formula.read_text(), self.original)

    def test_desktop_download_failure_leaves_formula_unchanged(self):
        def download(url):
            if "desktop-" in url:
                raise RuntimeError("desktop asset is unavailable")
            return "a" * 64

        result, _ = self.run_update(download=download)
        self.assertFalse(result)
        self.assertIn("desktop asset is unavailable", self.output.getvalue())
        self.assertEqual(self.formula.read_text(), self.original)

    def test_missing_asset_leaves_formula_unchanged(self):
        content = self.original.replace(
            "https://github.com/scaryrawr/devpod/releases/download/"
            "v0.0.7/desktop-linux",
            "https://example.com/desktop-linux",
        )
        self.formula.write_text(content)
        result, _ = self.run_update()
        self.assertFalse(result)
        self.assertIn(
            "Expected four CLI and three desktop assets", self.output.getvalue(),
        )
        self.assertEqual(self.formula.read_text(), content)


if __name__ == "__main__":
    unittest.main()
