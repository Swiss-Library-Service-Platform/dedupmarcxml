import re
import sys
import subprocess
from pathlib import Path

import dedupmarcxml


version = dedupmarcxml.__version__
commit_message = dedupmarcxml.commit_message


# Update pyproject.toml
pyproject = Path("pyproject.toml")
content = pyproject.read_text(encoding="utf-8")

match = re.search(r'^version\s*=\s*"([^"]+)"', content, flags=re.MULTILINE)

if match is None:
    raise ValueError("Version not found in pyproject.toml")

if match.group(1) == version:
    print("The version is already up to date")
    sys.exit(0)

content = re.sub(
    r'^version\s*=\s*"[^"]+"',
    f'version = "{version}"',
    content,
    count=1,
    flags=re.MULTILINE
)

pyproject.write_text(content, encoding="utf-8")


# Update docs/conf.py
conf = Path("docs/conf.py")
content = conf.read_text(encoding="utf-8")

content = re.sub(
    r'^version\s*=\s*"[^"]+"',
    f'version = "{version}"',
    content,
    count=1,
    flags=re.MULTILINE
)

conf.write_text(content, encoding="utf-8")


# Build the new documentation
if sys.platform == "win32":
    subprocess.run(
        ["cmd", "/c", "make.bat", "html"],
        cwd="docs",
        check=True
    )
else:
    subprocess.run(
        ["make", "html"],
        cwd="docs",
        check=True
    )


# Delete all files from dist folder
dist = Path("dist")
dist.mkdir(exist_ok=True)

for file in dist.iterdir():
    if file.is_file():
        file.unlink()


# Build the new package
subprocess.run(
    [sys.executable, "-m", "build"],
    check=True
)


# Commit the new version
subprocess.run(["git", "add", "."], check=True)

subprocess.run(
    ["git", "commit", "-m", f"{commit_message} - Create version {version}"],
    check=True
)

subprocess.run(["git", "push"], check=True)


# Upload the package to PyPI
files = [str(file) for file in dist.iterdir() if file.is_file()]

if not files:
    raise RuntimeError("No distribution files found in dist/")

subprocess.run(
    [sys.executable, "-m", "twine", "upload", *files],
    check=True
)

print(f"Version {version} successfully published!")
