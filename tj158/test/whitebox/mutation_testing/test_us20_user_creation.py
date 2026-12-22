from tj158.test.accounts import NEW_USER, REJECTED, CREATED, Accounts, rows


class MutationOracles(Accounts):
    """Checks that would fail if a validation or duplicate check in the code were removed or flipped."""


rows(
    MutationOracles,
    "M",
    [
        ("password_minimum_inclusive", dict(NEW_USER, password="abcdefg1"), CREATED, None),
        ("password_below_minimum", dict(NEW_USER, password="abcdef1"), REJECTED, None),
        ("case_insensitive_username", dict(NEW_USER, username="TINO"), REJECTED, None),
        ("case_insensitive_email", dict(NEW_USER, email="TINO@EXAMPLE.COM"), REJECTED, None),
        ("email_needs_domain_dot", dict(NEW_USER, email="sam@example"), REJECTED, None),
    ],
)


class PersistenceMutants(Accounts):
    def test_m_006_new_accounts_are_active_and_hashed(self):
        record = self.create()
        self.assertTrue(record.active)
        self.assertNotEqual(record.password_hash, "Secur3pass")
        self.assertEqual(self.events("USER_CREATED")[0][1], "1")
