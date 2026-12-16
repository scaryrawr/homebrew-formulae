import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
FORMULA = ROOT / "Formula/devpod.rb"
INSTALL_MACOS = """
require "formula"
require "download_strategy"

root = Pathname.new(ARGV.fetch(1))
formula = Formulary.from_path(Pathname.new(ARGV.fetch(0)))
formula.define_singleton_method(:prefix) { |*_args| root/"prefix" }
desktop = formula.resource("desktop")
desktop.define_singleton_method(:stage) do |&block|
  Dir.chdir(root/"stage") do
    AbstractDownloadStrategy.allocate.chdir(&block)
  end
end
OS.define_singleton_method(:mac?) { true }
Dir.chdir(root/"source") { formula.install }
"""


@unittest.skipUnless(shutil.which("brew"), "Homebrew is required")
class DevpodFormulaTest(unittest.TestCase):
    def test_macos_installs_from_inside_staged_app_bundle(self):
        with tempfile.TemporaryDirectory(prefix="devpod formula ") as directory:
            root = Path(directory)
            source = root / "source"
            source.mkdir()
            cli = source / "devpod-fixture"
            cli.write_text("#!/bin/sh\nexit 0\n")
            cli.chmod(0o755)
            app = root / "stage/DevPod.app"
            executable = app / "Contents/MacOS/DevPod Desktop"
            executable.parent.mkdir(parents=True)
            executable.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            executable.chmod(0o755)
            (app / "Contents/Info.plist").write_text("<plist/>")

            result = subprocess.run(
                ["brew", "ruby", "-e", INSTALL_MACOS, str(FORMULA), str(root)],
                env={**os.environ, "HOMEBREW_NO_AUTO_UPDATE": "1"},
                capture_output=True, text=True,
            )
            self.assertEqual(
                result.returncode, 0, result.stdout + result.stderr,
            )
            installed = root / "prefix/DevPod.app"
            self.assertTrue((installed / "Contents/Info.plist").is_file())
            self.assertTrue(
                (installed / "Contents/MacOS/DevPod Desktop").is_file(),
            )
            self.assertFalse((installed / "DevPod.app").exists())
            result = subprocess.run(
                [str(root / "prefix/bin/devpod-desktop"),
                 "argument with spaces", "--flag"],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                result.stdout.splitlines(), ["argument with spaces", "--flag"],
            )


if __name__ == "__main__":
    unittest.main()
