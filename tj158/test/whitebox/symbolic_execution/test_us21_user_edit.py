"""#21 Symbolic tests: Z3 picks each example input, then the real code is run with it and the result is checked."""

from tj158.test.accounts import Accounts


class GuardTree(Accounts):
    def test_observed_guard_tree(self):
        """SA21-SE-001 #21 symbolic user_edit • try each example input on fresh test data and check the result."""
        from tj158.test.whitebox.paths import explore

        explore(self, 21, "symbolic_execution")
