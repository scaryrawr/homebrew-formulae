#!/usr/bin/env python3

import subprocess
import hashlib
import re
import tempfile


def get_sha256(url):
    """Download file and calculate SHA256 checksum using curl."""
    with tempfile.NamedTemporaryFile() as temp_file:
        try:
            subprocess.run(["curl", "-fsSL", url, "-o", temp_file.name], check=True)

            sha256_hash = hashlib.sha256()
            with open(temp_file.name, "rb") as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    sha256_hash.update(chunk)

            return sha256_hash.hexdigest()
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to download {url}: {e}")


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


def update_navigit_formula():
    """Update the navigit formula with latest release."""
    repo = "scaryrawr/navigit"
    formula_path = "Formula/navigit.rb"

    try:
        latest_tag = get_latest_release(repo)

        with open(formula_path, "r") as f:
            content = f.read()

        platforms = [
            ("macos", "arm64"),
            ("linux", "x64"),
            ("linux", "arm64"),
        ]

        new_content = content

        for platform, arch in platforms:
            asset_name = f"navigit-{latest_tag}-{platform}-{arch}.tar.gz"
            new_url = (
                f"https://github.com/scaryrawr/navigit/releases/download/{latest_tag}/{asset_name}"
            )

            matches = list(re.finditer(
                r'url "(https://github\.com/scaryrawr/navigit/releases/download/'
                rf'[^/]+/navigit-[^"]+-{platform}-{arch}\.tar\.gz)"'
                r'\n([ \t]*)sha256 "[a-f0-9]{64}"',
                new_content,
            ))
            if len(matches) != 1:
                raise ValueError(f"Expected one URL/checksum pair for {platform}-{arch}")
            match = matches[0]
            if match[1] == new_url:
                continue
            replacement = f'url "{new_url}"\n{match[2]}sha256 "{get_sha256(new_url)}"'
            new_content = new_content[:match.start()] + replacement + new_content[match.end():]

        if new_content == content:
            print(f"navigit is already up to date at {latest_tag}")
            return False

        with open(formula_path, "w") as f:
            f.write(new_content)

        print(f"Updated navigit to {latest_tag}")
        return True

    except Exception as e:
        print(f"Error updating navigit: {e}")
        return False


if __name__ == "__main__":
    update_navigit_formula()
