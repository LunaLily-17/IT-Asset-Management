from pydantic import ValidationError

from models.system_admin_schema import UserUpdate
from tj158.test.account_edit import Edit

VALUES = dict(username="alex", full_name="Alex Morgan", email="alex@example.com", role="Employee")


class Limits(Edit):
    def test_lengths(self):
        """#21 Username 3..50 and full name 2..100 are inclusive."""
        for field, unit, low, high in (("username", "a", 3, 50), ("full_name", "a", 2, 100)):
            for size in (low, high):
                self.assertEqual(len(getattr(UserUpdate(**dict(VALUES, **{field: unit * size})), field)), size)
            for size in (low - 1, high + 1):
                with self.assertRaises(ValidationError):
                    UserUpdate(**dict(VALUES, **{field: unit * size}))

    def test_edit_keeps_boundary_values(self):
        changed = self.edit(username="abc", full_name="Al")
        self.assertEqual((changed.username, changed.full_name), ("abc", "Al"))
        changed = self.edit(username="z" * 50, full_name="B" * 100)
        self.assertEqual(len(self.user("z" * 50).full_name), 100)
