from tj158.test.user_search import Search, names


class Boundaries(Search):
    def test_empty_and_blank_search(self):
        """#24 Empty or blank search text returns every account."""
        for text in (None, "", "   "):
            self.assertEqual(len(self.find(search=text)), 5)

    def test_single_character_and_full_match(self):
        self.assertIn("alex", names(self.find(search="A")))
        self.assertEqual(names(self.find(search="Alex Morgan")), ["alex"])

    def test_first_and_last_ids(self):
        listed = self.users.list_users()
        self.assertEqual((listed[0].user_id, listed[-1].user_id), (1, 5))
        self.assertIsNone(self.users.get_user(len(listed) + 1))

    def test_menu_unknown_id(self):
        text = self.menu("1", "3", "6")
        self.assertIn("No user account has ID 6.", text)
        text = self.menu("1", "3", "5")
        self.assertIn("rohit", text)
