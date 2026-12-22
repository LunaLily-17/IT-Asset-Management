from tj158.test.user_search import Search, names


class Statements(Search):
    def test_st_001_list_search_view(self):
        text = self.menu("1", "1")
        self.assertIn("5 record(s)", text)
        text = self.menu("1", "2", "", "Employee", "Active")
        self.assertIn("2 record(s)", text)
        text = self.menu("1", "3", "1")
        self.assertIn("Tino Joseph", text)

    def test_st_002_service_filters(self):
        self.assertEqual(names(self.find(role="System Administrator")), ["tino"])
