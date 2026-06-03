import unittest

from security.policy import RiskLevel, SecurityPolicy


class SecurityPolicyTests(unittest.TestCase):
    def test_read_only_tools_are_allowed_without_confirmation(self):
        decision = SecurityPolicy().evaluate(RiskLevel.READ_ONLY)

        self.assertTrue(decision.allowed)
        self.assertFalse(decision.requires_confirmation)

    def test_medium_risk_tools_require_confirmation(self):
        decision = SecurityPolicy().evaluate(RiskLevel.MEDIUM)

        self.assertFalse(decision.allowed)
        self.assertTrue(decision.requires_confirmation)

    def test_critical_tools_are_blocked_by_default_even_when_confirmed(self):
        decision = SecurityPolicy().evaluate(RiskLevel.CRITICAL, confirmed=True)

        self.assertFalse(decision.allowed)
        self.assertTrue(decision.requires_confirmation)


if __name__ == "__main__":
    unittest.main()
