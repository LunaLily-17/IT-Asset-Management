"""Boundary value analysis for rating, text lengths and loan date order."""
from datetime import date
import pytest
from services import employee_service as s

@pytest.mark.parametrize("rating", [1, 5])
def test_rating_valid_boundaries(employee_db, assigned_asset, rating):
    assert s.submit_condition_feedback("E001", assigned_asset, "Good", rating, "Works")["rating"] == rating

@pytest.mark.parametrize("rating", [0, 6, -1, 100, True, 2.5])
def test_rating_outside_boundaries_rejected(employee_db, assigned_asset, rating):
    with pytest.raises(ValueError): s.submit_condition_feedback("E001", assigned_asset, "Good", rating, "Works")

def test_description_length_at_limit(employee_db, assigned_asset):
    r=s.submit_support_request("E001", assigned_asset, "x"*2000)
    assert len(r["description"]) == 2000

def test_description_one_over_limit_rejected(employee_db, assigned_asset):
    with pytest.raises(ValueError): s.submit_support_request("E001", assigned_asset, "x"*2001)

def test_loan_same_day_boundary_is_valid(employee_db):
    r=s.request_temporary_loan("E001", "Laptop", "Training", date(2027,1,1), date(2027,1,1))
    assert r["details"]["needed_from"] == r["details"]["needed_until"]

def test_loan_end_before_start_boundary_rejected(employee_db):
    with pytest.raises(ValueError, match="before start"): s.request_temporary_loan("E001", "Laptop", "Training", date(2027,1,2), date(2027,1,1))
