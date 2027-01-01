"""Episode 050: where uploaded files live.
 
Today: a folder on the server's disk. In Episode 178 the same three methods will
talk to Amazon S3 — the rest of the code does not change, because it only uses
this small class (save, delete, url) and never touches the folder itself.
"""
from pathlib import Path
 
from .config import settings
 
 
class LocalStorage:
    def __init__(self, base_dir: str | Path, base_url: str):
        self.base_dir = Path(base_dir)
        self.base_url = base_url.rstrip("/")
 
    def _path(self, key: str) -> Path:
        path = (self.base_dir / key).resolve()
        # key comes from our own code (a random name), but be safe anyway:
        # "../../etc/passwd" must never leave the media folder.
        if self.base_dir.resolve() not in path.parents:
            raise ValueError(f"Invalid storage key: {key}")
        return path
 
    def save(self, key: str, data: bytes) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
 
    def delete(self, key: str) -> None:
        self._path(key).unlink(missing_ok=True)   # already gone? fine
 
    def url(self, key: str) -> str:
        return f"{self.base_url}/{key}"
 
storage = LocalStorage(settings.media_path, settings.media_url)
 
def get_storage() -> LocalStorage:
    """A dependency, so tests can swap in a temporary folder."""
    return storage