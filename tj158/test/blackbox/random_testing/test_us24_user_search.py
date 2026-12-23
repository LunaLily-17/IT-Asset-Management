from random import Random

from tj158.test.user_search import Search, names


class RandomSearch(Search):
    def test_random_substrings(self):
        """#24 Random substrings of stored fields always return the owning account."""
        rng = Random(24)
        users = self.users.list_users()
        for _ in range(40):
            user = rng.choice(users)
            field = rng.choice(["username", "full_name", "email"])
            value = getattr(user, field)
            start = rng.randrange(len(value))
            piece = value[start:start + rng.randint(1, len(value) - start)]
            found = names(self.find(search=piece.swapcase() if rng.random() < 0.5 else piece))
            self.assertIn(user.username, found)
