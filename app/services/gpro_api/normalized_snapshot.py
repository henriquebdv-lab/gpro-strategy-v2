from app.domain.account_snapshot import NormalizedAccountSnapshot, normalize_account_snapshot

from .snapshot import AccountSnapshotService


class NormalizedAccountSnapshotService:
    def __init__(self, snapshot_service: AccountSnapshotService):
        self.snapshot_service = snapshot_service

    def load(self) -> NormalizedAccountSnapshot:
        raw_snapshot = self.snapshot_service.load()
        return normalize_account_snapshot(raw_snapshot)
