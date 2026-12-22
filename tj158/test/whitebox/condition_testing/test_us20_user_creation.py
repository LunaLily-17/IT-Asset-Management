from itertools import product

from tj158.test.accounts import NEW_USER, REJECTED, CREATED, Accounts, rows


class Conditions(Accounts):
    """#20 Try different combinations of the four required fields in _validate."""


def combinations():
    fields = ("username", "full_name", "email", "role")
    for bits in product((False, True), repeat=4):
        data = dict(NEW_USER)
        for field, present in zip(fields, bits):
            if not present:
                data[field] = ""
        name = "fields_" + "".join(str(int(b)) for b in bits)
        yield name, data, CREATED if all(bits) else REJECTED, None


rows(Conditions, "CT", combinations())


class PasswordConditions(Accounts):
    def test_ct_letter_and_digit_conditions(self):
        """SA20-CT-017 #20 conditions validate_password • each combination of letter and digit."""
        for password, ok in (("abcdefgh", False), ("12345678", False), ("abcdefg1", True), ("!!!!!!!!", False)):
            if ok:
                self.users.validate_password(password)
            else:
                with self.assertRaises(ValueError):
                    self.users.validate_password(password)
