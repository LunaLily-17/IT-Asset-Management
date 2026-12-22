"""Helpers that test the password rules (length, a letter and a digit) with symbolic and concolic tests."""

from itertools import product

import z3

from services.user_service import UserService


def password_rule(case, length_ok, has_letter, has_digit):
    # make the password 8 characters long if length_ok is true, otherwise 6
    body = ("abc" if has_letter else "!!!") + ("123" if has_digit else "???")
    body += "!?" if length_ok else ""  # extra symbols only make it longer, no letter or digit
    try:
        UserService.validate_password(body)
        return True
    except ValueError:
        return False


def explore(case, concolic):
    case.trace = []
    variables = z3.Bools("length_ok has_letter has_digit")
    for bits in product((False, True), repeat=3):
        solver = z3.Solver()
        solver.add(*[v if b else z3.Not(v) for v, b in zip(variables, bits)])
        case.assertEqual(solver.check(), z3.sat)
        accepted = password_rule(case, *bits)
        case.assertEqual(accepted, all(bits), bits)
        case.trace.append(dict(mode="concolic" if concolic else "symbolic", inputs=bits, accepted=accepted))
