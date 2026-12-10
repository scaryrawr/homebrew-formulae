#!/usr/bin/env python3

import hashlib
import re
import subprocess
import tempfile
import zipfile

REPO = "anomalyco/openmono"

# Each cask tracks one OpenMono font family from the same GitHub release.
CASKS = {
    "Casks/openmono.rb": "OpenMono",
    "Casks/openmono-nerd.rb": "OpenMonoNerd",
    "Casks/openmono-kinky.rb": "OpenMonoKinky",
}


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
        raise Exception(f"Failed to get latest release for {repo}: {e}")


def download_asset(url):
    """Download a release asset; return its SHA256 and sorted TTF entry names."""
    with tempfile.NamedTemporaryFile(suffix=".zip") as temp_file:
        try:
            subprocess.run(["curl", "-sLf", url, "-o", temp_file.name], check=True)

            sha256_hash = hashlib.sha256()
            with open(temp_file.name, "rb") as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    sha256_hash.update(chunk)

            with zipfile.ZipFile(temp_file.name) as archive:
                ttf_entries = sorted(
                    name
                    for name in archive.namelist()
                    if name.endswith(".ttf") and "/ttf/" in name
                )

            return sha256_hash.hexdigest(), ttf_entries
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to download {url}: {e}")


def update_cask(cask_path, family, latest_tag, latest_version):
    """Update one font cask in place; return True when the file changed."""
    with open(cask_path, "r") as f:
        content = f.read()

    version_match = re.search(r'^  version "([^"]+)"$', content, re.MULTILINE)
    if not version_match:
        print(f"Could not find version in {cask_path}")
        return False

    current_version = version_match.group(1)
    if current_version == latest_version:
        print(f"{family} is already up to date at {latest_version}")
        return False

    url = (
        f"https://github.com/{REPO}/releases/download/"
        f"{latest_tag}/{family}-{latest_version}.zip"
    )
    new_sha256, ttf_entries = download_asset(url)

    if not ttf_entries:
        print(f"No TTF files found in {url}")
        return False

    expected_prefix = f"{family}-{latest_version}/ttf/"
    if not all(name.startswith(expected_prefix) for name in ttf_entries):
        print(f"Unexpected TTF layout in {url}, expected {expected_prefix}*")
        return False

    # Keep the version interpolated in the font paths so the lines are stable
    # across releases; regenerate them so new upstream styles are installed.
    font_lines = [
        f'  font "{family}-#{{version}}/ttf/{name.rsplit("/", 1)[-1]}"'
        for name in ttf_entries
    ]
    lines = content.split("\n")
    font_indexes = [i for i, line in enumerate(lines) if line.startswith('  font "')]
    if not font_indexes:
        print(f"Could not find font stanza in {cask_path}")
        return False
    lines[font_indexes[0] : font_indexes[-1] + 1] = font_lines
    new_content = "\n".join(lines)

    new_content = re.sub(
        r'^  version "[^"]+"$',
        f'  version "{latest_version}"',
        new_content,
        count=1,
        flags=re.MULTILINE,
    )
    new_content = re.sub(
        r'^  sha256 "[^"]+"$',
        f'  sha256 "{new_sha256}"',
        new_content,
        count=1,
        flags=re.MULTILINE,
    )

    with open(cask_path, "w") as f:
        f.write(new_content)

    print(f"Updated {family} from {current_version} to {latest_version}")
    return True


def update_openmono_casks():
    """Update the OpenMono font casks with the latest release."""
    try:
        latest_tag = get_latest_release(REPO)
        if not latest_tag.startswith("v") or len(latest_tag) < 2:
            print(f"Unexpected release tag {latest_tag!r} for {REPO}")
            return False
        latest_version = latest_tag[1:]

        updated = False
        for cask_path, family in CASKS.items():
            updated = update_cask(cask_path, family, latest_tag, latest_version) or updated
        return updated

    except Exception as e:
        print(f"Error updating openmono casks: {e}")
        return False


if __name__ == "__main__":
    update_openmono_casks()
