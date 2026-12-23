from itertools import product

from tj158.test.user_search import Search, names


class Conditions(Search):
    def test_filter_condition_combinations(self):
        """#24 Each combination of text, role and status filters."""
        self.users.deactivate_user(4)
        for text, role, status in product((False, True), (False, True), (False, True)):
            filters = {}
            if text:
                filters["search"] = "example"
            if role:
                filters["role"] = "Employee"
            if status:
                filters["active"] = True
            found = names(self.find(**filters))
            expected = ["alex", "franklin", "rohit", "tino", "win"]
            if role:
                expected = [n for n in expected if n in ("alex", "franklin")]
            if status:
                expected = [n for n in expected if n != "alex"]
            self.assertEqual(found, expected, filters)
