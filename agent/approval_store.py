"""In-memory pending approval store."""
from __future__ import annotations

from dataclasses import dataclass, field

from security.approval import ApprovalRequest


@dataclass
class ApprovalStore:
    _pending: dict[str, ApprovalRequest] = field(default_factory=dict)
    _latest_id: str | None = None

    def add(self, request: ApprovalRequest) -> None:
        self._pending[request.request_id] = request
        self._latest_id = request.request_id

    def latest(self) -> ApprovalRequest | None:
        if not self._latest_id:
            return None
        return self._pending.get(self._latest_id)

    def pop_latest(self) -> ApprovalRequest | None:
        request = self.latest()
        if request:
            self._pending.pop(request.request_id, None)
        self._latest_id = None
        return request

    def clear_latest(self) -> ApprovalRequest | None:
        return self.pop_latest()


CONFIRM_WORDS = {"confirm", "yes", "y", "ok", "approve", "确认", "同意", "继续", "执行"}
CANCEL_WORDS = {"cancel", "no", "n", "stop", "abort", "取消", "停止", "不要"}


def parse_approval_reply(text: str) -> str | None:
    normalized = text.strip().lower()
    if normalized in CONFIRM_WORDS:
        return "confirm"
    if normalized in CANCEL_WORDS:
        return "cancel"
    return None

