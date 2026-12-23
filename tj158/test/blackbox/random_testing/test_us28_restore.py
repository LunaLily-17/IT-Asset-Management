from random import Random

from tj158.test.restore import Restore


class RandomRestore(Restore):
    def test_random_backup_choice(self):
        """#28 Restoring a randomly chosen backup returns exactly the users saved in it."""
        rng = Random(28)
        saved = []
        for i in range(5):
            self.create(username=f"rnd{i}", email=f"rnd{i}@example.com")
            saved.append((self.make_backup()["backup_id"], self.usernames()))
        for _ in range(5):
            backup_id, expected = rng.choice(saved)
            self.restore(backup_id)
            self.assertEqual(self.usernames(), expected)
