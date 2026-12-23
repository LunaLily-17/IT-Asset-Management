import random

from tj158.test.account_flows import CREATE, Flow, new_user_answers
from tj158.test.accounts import NEW_USER, REJECTED, Accounts, rows


class RandomOracles(Accounts):
    """Random checks (same random numbers each time) that capital letters and extra spaces still count as duplicates."""


def pairs():
    rng = random.Random(0)
    for i in range(8):
        name = "user" + str(rng.getrandbits(16))
        prior = dict(NEW_USER, username=name, email=f"{name}@example.com")
        if i % 2:
            data = dict(NEW_USER, username=" " + name.swapcase() + " ", email=f"other{i}@example.com")
        else:
            data = dict(NEW_USER, username=f"other{i}", email=" " + prior["email"].upper() + " ")
        yield "canonical_collision", data, REJECTED, prior


rows(RandomOracles, "R", pairs())


class StatefulRandom(Flow):
    def test_r_009_random_accounts(self):
        """SA20-R-009 #20 random run • random mix of valid and invalid accounts (same random numbers each time), compare the saved users with the expected list."""
        rng = random.Random(2026)
        model = {"tino", "win", "franklin", "alex", "rohit"}
        rejected = 0
        for i in range(20):
            name = f"rnd{rng.randint(0, 9)}"
            data = dict(NEW_USER, username=name, email=f"{name}@example.com")
            if rng.random() < 0.25:
                data["email"] = "broken"
                self.check_creation(data, REJECTED)
                rejected += 1
                continue
            if name in model:
                self.check_creation(data, REJECTED)
                rejected += 1
                continue
            self.assertIn("Created user", self.admin(*CREATE, *new_user_answers(data)))
            model.add(name)
        self.assertGreater(rejected, 0)
        self.assertEqual({u.username for u in self.users.list_users()}, model)
