from wkpk1.test.discovery import Discovery, SEARCH, DETAIL, case
from wkpk1.test.whitebox.search_paths import filter_paths, inventory_paths


class SearchPaths(Discovery):
    @case("CO-001",SEARCH,"seven binary match predicates, concolic_testing","seven early exits and one accepted row",1)
    def test_first_rejection(self):
        filter_paths(self,concolic=True)

    @case("CO-002",DETAIL,"bounded ID, category and pagination, concolic_testing","five lookup, three listing and four page paths")
    def test_inventory_paths(self):
        inventory_paths(self,concolic=True)


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 4, "concolic_testing")
