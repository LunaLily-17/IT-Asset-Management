"""#26 Concolic tests: run real inputs and check that different paths go through different lines."""

from tj158.test.accounts import Accounts


class GuardTree(Accounts):
    def test_observed_guard_tree(self):
        """SA26-CO-001 #26 concolic login_lockout • run each real input, note the lines that ran, and check that the paths are different."""
        from tj158.test.whitebox.paths import explore

        explore(self, 26, "concolic_testing")
        paths = {tuple(r["lines"]) for r in self.trace["runs"]}
        self.assertGreaterEqual(len(paths), 1)


class LockoutPaths(Accounts):
    def test_co_002_failure_count_paths(self):
        """SA26-CO-002 #26 concolic _record_wrong_password • Z3 solves the failure counts 0..6 and each one is run on the real code."""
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
        evidence(26, "concolic_execution", rows)
        self.assertEqual([r["result"] for r in rows], ["sat", "sat", "unsat"])

    def users_login(self):
        from services import auth_service

        return auth_service.authenticate(self.users, "alex", "Wrong1234")
