"""The ONE place the app version lives: backend/VERSION (Episode 033).
Read it:   from backend.app.core.version import read_version
Bump it (repository root, once per episode):
    python -m backend.app.core.version bump          0.19.0 -> 0.20.0
    python -m backend.app.core.version bump patch    0.20.0 -> 0.20.1
    python -m backend.app.core.version bump major    0.20.1 -> 1.0.0
    python -m backend.app.core.version               prints the current version
"""
import re
import sys
from pathlib import Path

VERSION_FILE = Path(__file__).resolve().parents[2] / "VERSION"   # backend/VERSION
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")                    # MAJOR.MINOR.PATCH


def read_version() -> str:
    version = VERSION_FILE.read_text(encoding="utf-8").strip()
    if not SEMVER.match(version):
        raise ValueError(f"backend/VERSION must look like 1.2.3, not {version!r}")
    return version

def bump(part: str = "minor") -> str:
    major, minor, patch = map(int, SEMVER.match(read_version()).groups())
    if part == "major":
        major, minor, patch = major + 1, 0, 0
    elif part == "minor":
        minor, patch = minor + 1, 0
    elif part == "patch":
        patch += 1
    else:
        raise ValueError("part must be major, minor or patch")
    new = f"{major}.{minor}.{patch}"
    VERSION_FILE.write_text(new + "\n", encoding="utf-8")
    return new

if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "bump":
        old = read_version()
        print(f"{old} -> {bump(sys.argv[2] if len(sys.argv) > 2 else 'minor')}")
    else:
        print(read_version())