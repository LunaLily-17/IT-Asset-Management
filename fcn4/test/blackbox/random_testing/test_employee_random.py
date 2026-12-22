"""Deterministic random-based tests; seed is fixed for reproducibility."""
import random
import pytest
from services import employee_service as s

def test_random_rating_inputs_preserve_1_to_5_rule(employee_db, assigned_asset):
    rng=random.Random(4104)
    values=[rng.randint(-20,20) for _ in range(100)]
    for value in values:
        if 1 <= value <= 5:
            assert s.submit_condition_feedback("E001", assigned_asset, "Good", value, "Random sample")["rating"] == value
        else:
            with pytest.raises(ValueError): s.submit_condition_feedback("E001", assigned_asset, "Good", value, "Random sample")

def test_random_blank_and_nonblank_descriptions(employee_db, assigned_asset):
    rng=random.Random(4105)
    samples=["".join(rng.choice(" abcXYZ") for _ in range(rng.randint(0,20))) for _ in range(40)]
    for sample in samples:
        if sample.strip(): assert s.submit_support_request("E001", assigned_asset, sample)["description"] == sample.strip()
        else:
            with pytest.raises(ValueError): s.submit_support_request("E001", assigned_asset, sample)
