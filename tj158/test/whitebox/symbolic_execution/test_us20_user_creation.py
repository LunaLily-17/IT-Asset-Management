"""#20 Symbolic tests: Z3 picks each example input, then the real code is run with it and the result is checked."""

from tj158.test.account_flows import Flow
from tj158.test.accounts import Accounts


class GuardTree(Accounts):
    def test_observed_guard_tree(self):
        """SA20-SE-001 #20 symbolic user_creation • try each example input on fresh test data and check the result."""
        from tj158.test.whitebox.paths import explore

        explore(self, 20, "symbolic_execution")


class CreationPaths(Flow):
    def test_sy_002_terminal_creation_paths(self):
        """SA20-SY-002 #20 symbolic terminal create_user • duplicate, weak password and bad email paths worked out by Z3 and then tried in the terminal."""
        from tj158.test.whitebox.registration_paths import FLAGS, replay, solve

        duplicate, weak, bad_email, employee = FLAGS
        self.trace = []
        for category in (duplicate, ~duplicate):
            paths = [[category]] if category is duplicate else []
            if category is not duplicate:
                for w in (weak, ~weak):
                    if w is weak:
                        paths.append([category, w])
                    else:
                        for e in (bad_email, ~bad_email):
                            for emp in (employee, ~employee):
                                paths.append([category, w, e, emp])
            for path in paths:
                status, values = solve(path)
                self.assertEqual(status, "sat")
                observed, actual, expected = replay(self, values)
                self.assertEqual(actual, expected)
                self.trace.append(dict(condition=[str(c) for c in path], result=status, inputs=values,
                                       expected=expected, observed=actual))

    def test_sy_003_password_contracts(self):
        """SA20-SY-003 #20 symbolic validate_password • all eight combinations of length, letter and digit."""
        from tj158.test.whitebox.helper_paths import explore

        explore(self, concolic=False)
        self.assertEqual(len(self.trace), 8)
