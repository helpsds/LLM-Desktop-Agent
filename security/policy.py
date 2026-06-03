"""Risk policy for local desktop actions.

The original QQBot project lets the model call powerful desktop tools directly.
RemoteDesk-Agent keeps the same Agent idea, but every tool declares a risk level
and the runner decides whether approval is needed before execution.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RiskLevel(str, Enum):
    READ_ONLY = "read_only"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass(frozen=True)
class ApprovalDecision:
    allowed: bool
    reason: str
    requires_confirmation: bool = False


@dataclass(frozen=True)
class SecurityPolicy:
    """Decides whether a tool may run without user confirmation."""

    allow_high_risk_without_confirmation: bool = False
    allow_critical_without_confirmation: bool = False

    def evaluate(self, risk: RiskLevel, confirmed: bool = False) -> ApprovalDecision:
        if risk in (RiskLevel.READ_ONLY, RiskLevel.LOW):
            return ApprovalDecision(True, "Low-risk operation allowed.")

        if risk == RiskLevel.MEDIUM:
            if confirmed:
                return ApprovalDecision(True, "Medium-risk operation confirmed.")
            return ApprovalDecision(False, "Medium-risk operation requires confirmation.", True)

        if risk == RiskLevel.HIGH:
            if confirmed or self.allow_high_risk_without_confirmation:
                return ApprovalDecision(True, "High-risk operation approved.")
            return ApprovalDecision(False, "High-risk operation requires explicit confirmation.", True)

        if risk == RiskLevel.CRITICAL:
            if confirmed and self.allow_critical_without_confirmation:
                return ApprovalDecision(True, "Critical operation approved by policy and user.")
            return ApprovalDecision(False, "Critical operation is blocked by default.", True)

        return ApprovalDecision(False, f"Unknown risk level: {risk}")

