"""#27 Symbolic tests: Z3 picks each example input, then the real code is run with it and the result is checked."""

from tj158.test.accounts import Accounts


class GuardTree(Accounts):
    def test_observed_guard_tree(self):
        """SA27-SE-001 #27 symbolic backup • try each example input on fresh test data and check the result."""
        from tj158.test.whitebox.paths import explore

        explore(self, 27, "symbolic_execution")
