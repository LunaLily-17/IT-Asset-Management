from tj158.test.user_search import Search, names


class Partitions(Search):
    def test_case_insensitive_partial_match(self):
        self.assertEqual(names(self.find(search="FRANK")), ["franklin"])

    def test_lookup_by_id_username_and_missing(self):
        self.assertEqual(self.users.get_user(2).username, "win")
        self.assertEqual(self.users.get_by_username(" WIN ").username, "win")
        self.assertIsNone(self.users.get_by_username("nobody"))
        self.assertIsNone(self.users.get_by_username(None))

    def test_status_partition(self):
        self.users.deactivate_user(3)
        self.assertEqual(len(self.find(active=True)), 4)
        self.assertEqual(names(self.find(active=False)), ["franklin"])

    def test_menu_lists_and_views(self):
        text = self.menu("1", "1")
        self.assertIn("5 record(s)", text)
        self.assertNotIn("pbkdf2", text)
        text = self.menu("1", "2", "morgan", "", "")
        self.assertIn("1 record(s)", text)
