"""#24 Symbolic tests: Z3 picks each example input, then the real code is run with it and the result is checked."""

from tj158.test.accounts import Accounts
from tj158.test.user_search import Search


class GuardTree(Accounts):
    def test_observed_guard_tree(self):
        """SA24-SE-001 #24 symbolic user_search • try each example input on fresh test data and check the result."""
        from tj158.test.whitebox.paths import explore

        explore(self, 24, "symbolic_execution")


class SearchPaths(Search):
    def test_sy_002_search_filter_paths(self):
        """SA24-SY-002 #24 symbolic search_users • text, role and status filters tried one by one, with Z3 checking each choice."""
        from tj158.test.whitebox.search_paths import search_paths

        search_paths(self, concolic=False)
        self.assertEqual(len(self.trace), 5)
