from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any


@dataclass(frozen=True)
class ArchivedResponse:
    path: Path
    sha256: str
    collected_at: str


class RawResponseArchive:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, endpoint_name: str, payload: Any) -> ArchivedResponse:
        collected_at = datetime.now(timezone.utc).isoformat()
        safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "_", endpoint_name).strip("_") or "endpoint"
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        target_dir = self.root / safe_name
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f"{timestamp}.json"

        document = {
            "endpoint_name": endpoint_name,
            "collected_at": collected_at,
            "payload": payload,
        }
        encoded = json.dumps(
            document,
            ensure_ascii=False,
            sort_keys=True,
            indent=2,
        ).encode("utf-8")
        digest = hashlib.sha256(encoded).hexdigest()
        target.write_bytes(encoded)
        return ArchivedResponse(path=target, sha256=digest, collected_at=collected_at)
