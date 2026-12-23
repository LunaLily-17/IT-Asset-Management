from tj158.test.user_search import Search


class Loops(Search):
    def test_zero_one_many_matches(self):
        self.assertEqual(self.find(search="nobody-here"), [])
        self.assertEqual(len(self.find(search="tino")), 1)
        self.assertEqual(len(self.find()), 5)
        self.repository.replace_all([])
        self.assertEqual(self.find(), [])
