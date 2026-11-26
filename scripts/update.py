"""Writes Formula/aisdlc.rb (Homebrew) and bucket/aisdlc.json (Scoop) for one aisdlc-cli release.

The workflow downloads the release, checks every archive against SHA256SUMS.txt and its build attestation, and only
then runs this with that version and SHA256SUMS.txt. Standard library only.

Usage: python3 scripts/update.py VERSION SHA256SUMS.txt [OUT_DIR]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = "AISDLCDEV/aisdlc-cli"
DESCRIPTION = "Command line for AISDLC.DEV missions: start, ask, hint, submit and report"
HOMEPAGE = "https://aisdlc.dev"
UNIX = {("darwin", "arm64"), ("darwin", "amd64"), ("linux", "arm64"), ("linux", "amd64")}
WINDOWS = {"amd64": "64bit", "arm64": "arm64"}


def parse_sums(text: str) -> dict[str, str]:
    """`<sha256>  <file>` lines → {file: sha256}."""
    sums: dict[str, str] = {}
    for line in text.splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})\s+\*?(\S+)", line.strip())
        if m:
            sums[m.group(2)] = m.group(1)
    return sums


def url(version: str, name: str) -> str:
    return f"https://github.com/{REPO}/releases/download/v{version}/{name}"


def _check(version: str, sums: dict[str, str]) -> None:
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"not a release version: {version!r}")
    need = [f"aisdlc_{o}_{a}.tar.gz" for o, a in sorted(UNIX)] + [f"aisdlc_windows_{a}.zip" for a in sorted(WINDOWS)]
    missing = [n for n in need if n not in sums]
    if missing:
        raise ValueError(f"SHA256SUMS.txt lacks {', '.join(missing)}")


def formula(version: str, sums: dict[str, str]) -> str:
    _check(version, sums)

    def block(os_: str, arch: str) -> str:
        name = f"aisdlc_{os_}_{arch}.tar.gz"
        return f'      url "{url(version, name)}"\n      sha256 "{sums[name]}"\n'

    return f'''# Written by scripts/update.py from the aisdlc-cli v{version} release. Don't edit by hand.
class Aisdlc < Formula
  desc "{DESCRIPTION}"
  homepage "{HOMEPAGE}"
  version "{version}"
  license "Apache-2.0"

  on_macos do
    on_arm do
{block("darwin", "arm64")}    end
    on_intel do
{block("darwin", "amd64")}    end
  end

  on_linux do
    on_arm do
{block("linux", "arm64")}    end
    on_intel do
{block("linux", "amd64")}    end
  end

  def install
    bin.install "aisdlc"
  end

  test do
    assert_match version.to_s, shell_output("#{{bin}}/aisdlc --version")
  end
end
'''


def scoop(version: str, sums: dict[str, str]) -> str:
    _check(version, sums)
    manifest = {
        "version": version,
        "description": DESCRIPTION,
        "homepage": HOMEPAGE,
        "license": "Apache-2.0",
        "architecture": {
            key: {"url": url(version, f"aisdlc_windows_{arch}.zip"), "hash": sums[f"aisdlc_windows_{arch}.zip"]}
            for arch, key in sorted(WINDOWS.items())
        },
        "bin": "aisdlc.exe",
        "checkver": {"github": f"https://github.com/{REPO}"},
    }
    return json.dumps(manifest, indent=4) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    version, sums_file = argv[0].removeprefix("v"), Path(argv[1])
    out = Path(argv[2]) if len(argv) == 3 else Path(__file__).resolve().parent.parent
    sums = parse_sums(sums_file.read_text())
    (out / "Formula").mkdir(parents=True, exist_ok=True)
    (out / "bucket").mkdir(parents=True, exist_ok=True)
    (out / "Formula" / "aisdlc.rb").write_text(formula(version, sums))
    (out / "bucket" / "aisdlc.json").write_text(scoop(version, sums))
    print(f"aisdlc {version}: Formula/aisdlc.rb and bucket/aisdlc.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
