import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import update  # noqa: E402

NAMES = [f"aisdlc_{o}_{a}.tar.gz" for o in ("darwin", "linux") for a in ("amd64", "arm64")] + [
    "aisdlc_windows_amd64.zip",
    "aisdlc_windows_arm64.zip",
]
SUMS = "".join(f"{format(i, 'x') * 64}  {n}\n" for i, n in enumerate(NAMES, 1))


class UpdateTest(unittest.TestCase):
    def test_parse_sums(self) -> None:
        sums = update.parse_sums(SUMS + "not a sum line\n")
        self.assertEqual(sorted(sums), sorted(NAMES))
        self.assertEqual(sums["aisdlc_darwin_amd64.tar.gz"], "1" * 64)

    def test_formula_points_each_platform_at_the_tagged_release(self) -> None:
        rb = update.formula("1.2.3", update.parse_sums(SUMS))
        self.assertIn('version "1.2.3"', rb)
        for name in NAMES[:4]:
            self.assertIn(f'url "https://github.com/AISDLCDEV/aisdlc-cli/releases/download/v1.2.3/{name}"', rb)
        self.assertEqual(rb.count("sha256 "), 4)
        self.assertIn('assert_match version.to_s, shell_output("#{bin}/aisdlc --version")', rb)

    def test_scoop_manifest(self) -> None:
        m = json.loads(update.scoop("1.2.3", update.parse_sums(SUMS)))
        self.assertEqual(m["version"], "1.2.3")
        self.assertEqual(m["bin"], "aisdlc.exe")
        self.assertEqual(m["architecture"]["64bit"]["hash"], "5" * 64)
        self.assertTrue(m["architecture"]["arm64"]["url"].endswith("/v1.2.3/aisdlc_windows_arm64.zip"))

    def test_refuses_a_missing_archive_or_a_bad_version(self) -> None:
        sums = update.parse_sums(SUMS)
        del sums["aisdlc_linux_arm64.tar.gz"]
        with self.assertRaisesRegex(ValueError, "aisdlc_linux_arm64"):
            update.formula("1.2.3", sums)
        with self.assertRaisesRegex(ValueError, "not a release version"):
            update.scoop("main", update.parse_sums(SUMS))

    def test_main_writes_both_files(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            sums = Path(d) / "SHA256SUMS.txt"
            sums.write_text(SUMS)
            self.assertEqual(update.main(["v1.2.3", str(sums), d]), 0)
            self.assertTrue((Path(d) / "Formula" / "aisdlc.rb").is_file())
            self.assertEqual(json.loads((Path(d) / "bucket" / "aisdlc.json").read_text())["version"], "1.2.3")


if __name__ == "__main__":
    unittest.main()
