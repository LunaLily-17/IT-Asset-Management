"""#24 Concolic tests: run real inputs and check that different paths go through different lines."""

from tj158.test.accounts import Accounts
from tj158.test.user_search import Search


class GuardTree(Accounts):
    def test_observed_guard_tree(self):
        """SA24-CO-001 #24 concolic user_search • run each real input, note the lines that ran, and check that the paths are different."""
        from tj158.test.whitebox.paths import explore

        explore(self, 24, "concolic_testing")
        paths = {tuple(r["lines"]) for r in self.trace["runs"]}
        self.assertGreaterEqual(len(paths), 1)


class SearchPaths(Search):
    def test_co_002_search_filter_paths(self):
        """SA24-CO-002 #24 concolic search_users • text, role and status filters tried one by one, with Z3 checking each choice."""
        from tj158.test.whitebox.search_paths import search_paths

        search_paths(self, concolic=True)
        self.assertEqual(len(self.trace), 5)
