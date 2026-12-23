from tj158.test.user_search import Search, names


class Partitions(Search):
    def test_match_each_field(self):
        """#24 Search matches username, full name, email and employee ID."""
        self.assertEqual(names(self.find(search="franklin")), ["franklin"])
        self.assertEqual(names(self.find(search="Morgan")), ["alex"])
        self.assertEqual(names(self.find(search="win@example")), ["win"])
        self.assertEqual(names(self.find(search="e002")), ["alex"])

    def test_no_match(self):
        self.assertEqual(self.find(search="zzz-nobody"), [])

    def test_role_and_status_filters(self):
        self.assertEqual(names(self.find(role="Employee")), ["alex", "franklin"])
        self.users.deactivate_user(self.user_id("alex"))
        self.assertEqual(names(self.find(active=False)), ["alex"])
        self.assertEqual(names(self.find(role="Employee", active=True)), ["franklin"])
