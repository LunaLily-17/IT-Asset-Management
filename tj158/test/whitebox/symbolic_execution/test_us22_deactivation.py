"""#22 Symbolic tests: Z3 picks each example input, then the real code is run with it and the result is checked."""

from tj158.test.accounts import Accounts


class GuardTree(Accounts):
    def test_observed_guard_tree(self):
        """SA22-SE-001 #22 symbolic deactivation • try each example input on fresh test data and check the result."""
        from tj158.test.whitebox.paths import explore

        explore(self, 22, "symbolic_execution")
