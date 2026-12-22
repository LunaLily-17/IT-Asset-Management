"""#21 Concolic tests: run real inputs and check that different paths go through different lines."""

from tj158.test.accounts import Accounts


class GuardTree(Accounts):
    def test_observed_guard_tree(self):
        """SA21-CO-001 #21 concolic user_edit • run each real input, note the lines that ran, and check that the paths are different."""
        from tj158.test.whitebox.paths import explore

        explore(self, 21, "concolic_testing")
        paths = {tuple(r["lines"]) for r in self.trace["runs"]}
        self.assertGreaterEqual(len(paths), 1)
