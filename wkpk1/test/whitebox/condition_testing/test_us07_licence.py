from itertools import product
from unittest import TestCase

from wkpk1.test.licence import TYPES, life


def expected(kind, seats, count, expired, conflict):
    if conflict:
        return "Inconclusive", "More than one"
    if kind != "Site" and seats is None:
        return "Inconclusive", "No entitlement"
    if expired and count:
        return "Non-Compliant", "expired"
    if kind == "Site":
        return "Compliant", "any number"
    if count <= seats:
        return "Compliant", "within"
    return "Non-Compliant", "exceed"


class TruthTable(TestCase):
    def test_decision_precedence(self):
        rows = product(TYPES, (None, 0, 5), (0, 4, 5, 6), (False, True), (False, True))
        for kind, seats, count, expired, conflict in rows:
            outcome, reason = expected(kind, seats, count, expired, conflict)
            actual, reasons = life.evaluate_compliance(seats, count, expired, conflict, kind)
            self.assertEqual(actual, outcome)
            self.assertIn(reason, reasons[0])
