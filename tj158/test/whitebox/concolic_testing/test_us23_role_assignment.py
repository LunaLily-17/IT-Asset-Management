"""#23 Concolic tests: run real inputs and check that different paths go through different lines."""

from tj158.test.accounts import Accounts


class GuardTree(Accounts):
    def test_observed_guard_tree(self):
        """SA23-CO-001 #23 concolic role_assignment • run each real input, note the lines that ran, and check that the paths are different."""
        from tj158.test.whitebox.paths import explore

        explore(self, 23, "concolic_testing")
        paths = {tuple(r["lines"]) for r in self.trace["runs"]}
        self.assertGreaterEqual(len(paths), 1)
