"""One version for the whole app: backend/VERSION (Episode 033)."""
import pytest

from backend.app.core import version
from backend.app.core.config import settings


def test_version_file_is_semver():
    assert version.SEMVER.match(version.read_version())


def test_settings_use_the_version_file():
    assert settings.app_version == version.read_version()
    
@pytest.mark.parametrize("part, expected", [("minor", "0.20.0"), ("patch", "0.19.1"), ("major", "1.0.0")])
def test_bump(tmp_path, monkeypatch, part, expected):
    fake = tmp_path / "VERSION"
    fake.write_text("0.19.0\n")
    monkeypatch.setattr(version, "VERSION_FILE", fake)   # never touch the real file in tests
    assert version.bump(part) == expected
    assert fake.read_text().strip() == expected

def test_bad_version_is_rejected(tmp_path, monkeypatch):
    fake = tmp_path / "VERSION"
    fake.write_text("version 20\n")
    monkeypatch.setattr(version, "VERSION_FILE", fake)
    with pytest.raises(ValueError):
        version.read_version()