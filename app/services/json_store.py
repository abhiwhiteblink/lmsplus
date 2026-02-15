import json
import os
import threading
from pathlib import Path


class JsonStore:
    """Thread-safe JSON file storage.

    Uses a per-file threading.Lock to prevent concurrent writes to the same file.
    Uses atomic write (write to temp file, then os.replace) to prevent corruption.
    """

    _locks: dict[str, threading.Lock] = {}
    _locks_lock = threading.Lock()

    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def _get_lock(self, filepath: str) -> threading.Lock:
        with self._locks_lock:
            if filepath not in self._locks:
                self._locks[filepath] = threading.Lock()
            return self._locks[filepath]

    def _filepath(self, collection: str) -> Path:
        return self.data_dir / f"{collection}.json"

    def read_all(self, collection: str) -> list[dict]:
        fp = self._filepath(collection)
        lock = self._get_lock(str(fp))
        with lock:
            if not fp.exists():
                return []
            with open(fp, 'r') as f:
                return json.load(f)

    def write_all(self, collection: str, data: list[dict]) -> None:
        fp = self._filepath(collection)
        lock = self._get_lock(str(fp))
        tmp = fp.with_suffix('.tmp')
        with lock:
            with open(tmp, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            os.replace(tmp, fp)

    def find_by_id(self, collection: str, record_id: str) -> dict | None:
        records = self.read_all(collection)
        return next((r for r in records if r['id'] == record_id), None)

    def insert(self, collection: str, record: dict) -> dict:
        fp = self._filepath(collection)
        lock = self._get_lock(str(fp))
        tmp = fp.with_suffix('.tmp')
        with lock:
            if fp.exists():
                with open(fp, 'r') as f:
                    records = json.load(f)
            else:
                records = []
            records.append(record)
            with open(tmp, 'w') as f:
                json.dump(records, f, indent=2, default=str)
            os.replace(tmp, fp)
        return record

    def update(self, collection: str, record_id: str, updates: dict) -> dict | None:
        fp = self._filepath(collection)
        lock = self._get_lock(str(fp))
        tmp = fp.with_suffix('.tmp')
        with lock:
            if not fp.exists():
                return None
            with open(fp, 'r') as f:
                records = json.load(f)
            for i, r in enumerate(records):
                if r['id'] == record_id:
                    records[i].update(updates)
                    with open(tmp, 'w') as f:
                        json.dump(records, f, indent=2, default=str)
                    os.replace(tmp, fp)
                    return records[i]
        return None

    def delete(self, collection: str, record_id: str) -> bool:
        fp = self._filepath(collection)
        lock = self._get_lock(str(fp))
        tmp = fp.with_suffix('.tmp')
        with lock:
            if not fp.exists():
                return False
            with open(fp, 'r') as f:
                records = json.load(f)
            filtered = [r for r in records if r['id'] != record_id]
            if len(filtered) == len(records):
                return False
            with open(tmp, 'w') as f:
                json.dump(filtered, f, indent=2, default=str)
            os.replace(tmp, fp)
            return True

    def find_by_field(self, collection: str, field: str, value) -> list[dict]:
        return [r for r in self.read_all(collection) if r.get(field) == value]
