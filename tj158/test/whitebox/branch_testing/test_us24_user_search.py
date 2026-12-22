from tj158.test.user_search import Search, names


class Branches(Search):
    def test_br_001_each_filter_branch(self):
        self.users.deactivate_user(2)
        self.assertEqual(names(self.find(role="Asset Manager")), ["win"])
        self.assertEqual(names(self.find(active=False)), ["win"])
        self.assertEqual(names(self.find(search="win", active=True)), [])

    def test_br_002_non_numeric_lookup(self):
        self.assertIsNone(self.users.get_user("two"))
        self.assertIsNone(self.users.get_user(None))

    def test_br_003_menu_invalid_filter_choice(self):
        text = self.menu("1", "2", "", "9", "Employee", "")
        self.assertIn("Choose a number from 1 to 4.", text)
        self.assertIn("2 record(s)", text)
