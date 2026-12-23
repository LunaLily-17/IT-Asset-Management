from tj158.test.account_flows import Flow
from tj158.test.lockout import Lockout


class Statements(Lockout, Flow):
    def test_st_001_terminal_lockout(self):
        answers = []
        for _ in range(5):
            answers += ["alex", "Wrong1234"]
        _, text = self.session(*answers, login=())
        self.assertIn("Too many failed attempts. The account is locked for 15 minutes.", text)

    def test_st_002_list_and_unlock(self):
        text = self.admin("2", "1", "2", "4", "0", "0")
        self.assertIn("alex is unlocked.", text)
