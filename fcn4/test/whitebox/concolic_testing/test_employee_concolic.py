"""Concolic-style tests: concrete execution followed by solver-guided path flips.
The concrete calls exercise the implementation; Z3 solves alternate path constraints.
"""
import pytest
z3 = pytest.importorskip("z3", reason="Install z3-solver to run symbolic/concolic tests")
Int, Solver, sat = z3.Int, z3.Solver, z3.sat
import pytest
from services import employee_service as s

def test_concolic_rating_concrete_then_flip(employee_db, assigned_asset):
    concrete_rating=3
    assert s.submit_condition_feedback("E001", assigned_asset, "Good", concrete_rating, "Concrete seed")["rating"] == 3
    symbolic=Int("alternate_rating"); solver=Solver(); solver.add(symbolic < 1); assert solver.check() == sat
    alternate=solver.model()[symbolic].as_long()
    with pytest.raises(ValueError): s.submit_condition_feedback("E001", assigned_asset, "Good", alternate, "Flipped path")

def test_concolic_loan_concrete_then_flip(employee_db):
    from datetime import date
    assert s.request_temporary_loan("E001", "Laptop", "Concrete", date(2027,1,1), date(2027,1,2))["status"] == "Submitted"
    start,end=Int("start"),Int("end"); solver=Solver(); solver.add(end < start, start == 5, end == 4); assert solver.check() == sat
    with pytest.raises(ValueError): s.request_temporary_loan("E001", "Laptop", "Flipped", date(2027,1,5), date(2027,1,4))
