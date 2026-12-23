from tj158.test.user_search import Search, names


class MutationOracles(Search):
    def test_filters_are_conjunctive(self):
        """#24 If a bug joined the filters with OR instead of AND, extra rows would come back and this test would catch it."""
        self.assertEqual(names(self.find(search="alex", role="Auditor")), [])
        self.assertEqual(names(self.find(role="Employee", active=False)), [])

    def test_sorted_output(self):
        self.assertEqual([u.user_id for u in self.find()], [1, 2, 3, 4, 5])
