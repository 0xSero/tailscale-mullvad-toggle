import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


PLUGIN = Path(__file__).resolve().parents[1] / "swiftbar" / "mullvad-toggle.1m.sh"


@unittest.skipUnless(shutil.which("zsh"), "SwiftBar plugin needs zsh")
class SwiftBarTest(unittest.TestCase):
    def test_cli_lookup(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            prefix = home / "Custom Tools"
            override = home / "Other CLI"
            default = home / ".local" / "bin" / "ts-mullvad"
            for path in (default, prefix / "bin" / "ts-mullvad", override):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('#!/bin/sh\nprintf "%s:%s\\n" "$0" "$*"\n')
                path.chmod(0o700)

            def launch(**options):
                return subprocess.check_output(
                    ["zsh", "-f", str(PLUGIN)],
                    env={"HOME": tmp, "PATH": os.environ["PATH"], **options},
                    text=True,
                )

            self.assertEqual(launch(), f"{default}:menubar\n")
            self.assertEqual(launch(TS_MULLVAD_PREFIX=""), f"{default}:menubar\n")
            self.assertEqual(
                launch(TS_MULLVAD_PREFIX=str(prefix), TS_MULLVAD_CLI=str(override)),
                f"{override}:menubar\n",
            )
            self.assertEqual(
                launch(TS_MULLVAD_PREFIX=str(prefix)),
                f"{prefix}/bin/ts-mullvad:menubar\n",
            )
            self.assertIn("Mullvad Setup", launch(TS_MULLVAD_PREFIX=str(home / "missing")))


if __name__ == "__main__":
    unittest.main()
