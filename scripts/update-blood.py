#!/usr/bin/env python3

import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

REPO = "anomalyco/blood"
FORMULA_PATH = Path(__file__).resolve().parents[1] / "Formula/blood.rb"
FORMULA_URL_PATTERN = re.compile(
    r'url "https://github\.com/anomalyco/blood/releases/download/'
    r'(?P<tag>[^/]+)/blood-(?P<version>[^"]+)-macos-arm64\.tar\.gz"\n'
    r'(?P<indent>[ \t]*)sha256 "[^"]+"'
)


def get_latest_release(repo):
    """Get the latest release tag from GitHub using gh CLI."""
    try:
        result = subprocess.run(
            ["gh", "api", f"repos/{repo}/releases/latest", "--jq", ".tag_name"],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        detail = e.stderr.strip() or e.stdout.strip() or str(e)
        raise RuntimeError(f"Failed to get latest release for {repo}: {detail}") from e


def get_sha256(url):
    """Download a file and calculate its SHA256 checksum."""
    with tempfile.NamedTemporaryFile() as temp_file:
        try:
            subprocess.run(
                ["curl", "-fsSL", url, "-o", temp_file.name],
                capture_output=True,
                text=True,
                check=True,
            )
        except subprocess.CalledProcessError as e:
            detail = e.stderr.strip() or str(e)
            raise RuntimeError(f"Failed to download {url}: {detail}") from e

        sha256_hash = hashlib.sha256()
        with open(temp_file.name, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()


def update_blood_formula():
    """Update the blood formula with the latest macOS ARM64 release."""
    latest_tag = get_latest_release(REPO)
    if not latest_tag.startswith("v") or len(latest_tag) < 2 or "/" in latest_tag:
        raise ValueError(f"Unexpected release tag {latest_tag!r} for {REPO}")
    latest_version = latest_tag[1:]

    content = FORMULA_PATH.read_text()
    match = FORMULA_URL_PATTERN.search(content)
    if not match:
        raise ValueError(f"Could not find the macOS ARM64 release URL in {FORMULA_PATH}")

    current_version = match.group("version")
    if current_version == latest_version:
        print(f"blood is already up to date at {latest_version}")
        return False

    asset_name = f"blood-{latest_version}-macos-arm64.tar.gz"
    new_url = (
        f"https://github.com/{REPO}/releases/download/{latest_tag}/{asset_name}"
    )
    new_sha256 = get_sha256(new_url)

    new_content, replacements = FORMULA_URL_PATTERN.subn(
        lambda m: (
            f'url "{new_url}"\n{m.group("indent")}sha256 "{new_sha256}"'
        ),
        content,
        count=1,
    )
    if replacements != 1:
        raise ValueError(f"Could not update the release URL and checksum in {FORMULA_PATH}")

    FORMULA_PATH.write_text(new_content)
    print(f"Updated blood from {current_version} to {latest_version}")
    return True


if __name__ == "__main__":
    try:
        update_blood_formula()
    except Exception as e:
        print(f"Error updating blood: {e}", file=sys.stderr)
        raise SystemExit(1) from e
