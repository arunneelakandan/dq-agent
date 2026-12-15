from dq_agent import checks


def test_profile_counts_nulls():
    df = checks.load_csv("claims_sample.csv")
    p = checks.profile(df)
    assert p["rows"] == 202
    assert p["null_counts"]["patient_id"] == 2


def test_duplicates_found():
    df = checks.load_csv("claims_sample.csv")
    assert checks.find_duplicates(df, ["claim_id"])["duplicate_rows"] == 2


def test_outlier_detected():
    df = checks.load_csv("claims_sample.csv")
    r = checks.find_outliers(df, "amount")
    assert 985000.0 in r["example_values"]


def test_invalid_status_values():
    df = checks.load_csv("claims_sample.csv")
    r = checks.check_allowed_values(df, "status", ["Approved", "Denied", "Pending"])
    assert r["invalid_count"] == 2


def test_path_traversal_blocked():
    import pytest
    with pytest.raises(ValueError):
        checks.load_csv("../README.md")
