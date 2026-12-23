"""#26 Symbolic tests: Z3 picks each example input, then the real code is run with it and the result is checked."""

from tj158.test.accounts import Accounts


class GuardTree(Accounts):
    def test_observed_guard_tree(self):
        """SA26-SE-001 #26 symbolic login_lockout • try each example input on fresh test data and check the result."""
        from tj158.test.whitebox.paths import explore

        explore(self, 26, "symbolic_execution")


class LockoutPaths(Accounts):
    def test_sy_002_failure_count_paths(self):
        """SA26-SY-002 #26 symbolic _record_wrong_password • Z3 solves the failure counts 0..6 and each one is run on the real code."""
        import z3
        from tj158.test.lockout_paths import evidence, solve_counts

        failures = z3.Int("failures")
        leaves = {
            "rejected": [failures < 5],
            "locked": [failures >= 5],
            "infeasible negative": [failures < 0],
        }

        def replay(inputs):
            count = inputs["failures"]
            self.users.unlock_user(self.user_id("alex"))
            result = "rejected"
            for _ in range(count):
                try:
                    self.users_login()
                except Exception as exc:
                    result = "locked" if type(exc).__name__ == "AccountLocked" else "rejected"
            return result

        rows = solve_counts([failures >= 0, failures <= 6], leaves, replay)
        evidence(26, "symbolic_execution", rows)
        self.assertEqual([r["result"] for r in rows], ["sat", "sat", "unsat"])

    def users_login(self):
        from services import auth_service

        return auth_service.authenticate(self.users, "alex", "Wrong1234")
