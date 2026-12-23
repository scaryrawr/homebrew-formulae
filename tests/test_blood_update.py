from contextlib import redirect_stdout
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "update_blood", ROOT / "scripts/update-blood.py",
)
UPDATER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(UPDATER)


class BloodUpdateTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.formula = Path(directory.name) / "blood.rb"
        formula_patch = patch.object(UPDATER, "FORMULA_PATH", self.formula)
        formula_patch.start()
        self.addCleanup(formula_patch.stop)

        self.output = io.StringIO()
        output_patch = redirect_stdout(self.output)
        output_patch.__enter__()
        self.addCleanup(output_patch.__exit__, None, None, None)

    def write_formula(self, version):
        self.formula.write_text(
            "class Blood < Formula\n"
            "  url \"https://github.com/anomalyco/blood/releases/download/"
            f"v{version}/blood-{version}-macos-arm64.tar.gz\"\n"
            f"  sha256 \"{'a' * 64}\"\n"
            "end\n"
        )

    def run_update(self, tag="v0.0.20"):
        with (
            patch.object(UPDATER, "get_latest_release", return_value=tag),
            patch.object(
                UPDATER, "get_sha256", return_value="b" * 64,
            ) as checksum,
        ):
            result = UPDATER.update_blood_formula()
        return result, checksum

    def test_updates_release_url_and_checksum(self):
        self.write_formula("0.0.19")

        result, checksum = self.run_update()

        self.assertTrue(result, self.output.getvalue())
        expected_url = (
            "https://github.com/anomalyco/blood/releases/download/v0.0.20/"
            "blood-0.0.20-macos-arm64.tar.gz"
        )
        checksum.assert_called_once_with(expected_url)
        content = self.formula.read_text()
        self.assertIn(f'url "{expected_url}"', content)
        self.assertIn(f'sha256 "{"b" * 64}"', content)
        self.assertNotIn("0.0.19", content)

    def test_current_release_does_not_download_or_write(self):
        self.write_formula("0.0.20")
        original = self.formula.read_text()

        result, checksum = self.run_update()

        self.assertFalse(result, self.output.getvalue())
        checksum.assert_not_called()
        self.assertEqual(self.formula.read_text(), original)

    def test_download_failure_leaves_formula_unchanged(self):
        self.write_formula("0.0.19")
        original = self.formula.read_text()

        with (
            patch.object(UPDATER, "get_latest_release", return_value="v0.0.20"),
            patch.object(
                UPDATER, "get_sha256", side_effect=RuntimeError("download failed"),
            ),
            self.assertRaisesRegex(RuntimeError, "download failed"),
        ):
            UPDATER.update_blood_formula()

        self.assertEqual(self.formula.read_text(), original)


if __name__ == "__main__":
    unittest.main()
