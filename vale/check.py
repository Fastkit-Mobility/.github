#!/usr/bin/env python3
"""Run the organization's Vale rules on Markdown files.

With file arguments (pre-commit) it checks those files. Without them (CI) it
checks every tracked Markdown file in the current repository.

A repository can skip extra paths with a .valeignore file, one glob per line.
"""

import fnmatch
import hashlib
import io
import os
import platform
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

VERSION = "3.33.2"
# (system, machine) -> (release asset suffix, sha256 from the release checksums)
BUILDS = {
    ("Linux", "x86_64"): ("Linux_64-bit", "ef04b950da574cc8eda6bc51293e49efae84026a6a8df7928a7f8ca0333af706"),
    ("Linux", "aarch64"): ("Linux_arm64", "d2f15f127f6d495267775ca8ae86911adedff5f55792d53711470132ed933e69"),
    ("Darwin", "x86_64"): ("macOS_64-bit", "a04a27ebb579c58e6d33e283ad56a85bd01d695c2e1d5b8aa0c2b1594505ecb5"),
    ("Darwin", "arm64"): ("macOS_arm64", "a233d15282f7853ec3ffe6803ba6343e9c1278446e899a755cc4b01fe44b017e"),
}
# Legal text that this project does not author or should not reword.
SKIP = ["LICENSE*", "*/LICENSE*", "licenses/*", "*/licenses/*", "THIRD_PARTY*", "CODE_OF_CONDUCT*", "*/CODE_OF_CONDUCT*"]


def cache_dir() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(base) / "fastkit-vale"


def vale_binary() -> Path:
    target = cache_dir() / f"vale-{VERSION}" / "vale"
    if target.exists():
        return target
    key = (platform.system(), platform.machine())
    if key not in BUILDS:
        sys.exit(f"No pinned Vale build for {key}.")
    suffix, digest = BUILDS[key]
    url = f"https://github.com/vale-cli/vale/releases/download/v{VERSION}/vale_{VERSION}_{suffix}.tar.gz"
    with urllib.request.urlopen(url, timeout=60) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != digest:
        sys.exit("Vale download does not match its pinned checksum.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
        binary = archive.extractfile("vale").read()
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        handle.write(binary)
    os.chmod(handle.name, 0o755)
    os.replace(handle.name, target)
    return target


def config(vale: Path) -> Path:
    settings = (Path(__file__).resolve().parent / "vale.ini").read_text()
    home = cache_dir() / hashlib.sha256(f"{VERSION}\n{settings}".encode()).hexdigest()[:16]
    ini = home / ".vale.ini"
    if not (home / "synced").exists():
        home.mkdir(parents=True, exist_ok=True)
        ini.write_text(f"StylesPath = {home / 'styles'}\n{settings}")
        subprocess.run([vale, f"--config={ini}", "sync"], check=True, stdout=subprocess.DEVNULL)
        (home / "synced").touch()
    return ini


def skipped_globs() -> list[str]:
    ignore = Path(".valeignore")
    lines = ignore.read_text().splitlines() if ignore.exists() else []
    return SKIP + [line.strip() for line in lines if line.strip() and not line.startswith("#")]


def main(argv: list[str]) -> int:
    files = argv or subprocess.run(
        ["git", "ls-files", "-z", "--", "*.md"], check=True, capture_output=True, text=True
    ).stdout.split("\0")
    globs = skipped_globs()
    files = [
        name
        for name in files
        if name.endswith(".md") and os.path.isfile(name) and not any(fnmatch.fnmatch(name, glob) for glob in globs)
    ]
    if not files:
        return 0
    vale = vale_binary()
    return subprocess.run([vale, f"--config={config(vale)}", *files]).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
