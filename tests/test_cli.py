"""Tests for CLI interface."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch
import pytest

from cli.main import main, format_decision, process_single_file, process_batch_file
from credit_engine.models import Decision


def test_format_decision_approved():
    """Test formatting of approved decision."""
    decision = Decision(
        application_id=123,
        is_approved=True,
        max_loan_amount=150000.50,
        rejection_reason=None,
        monthly_disposable_amount=5000.75,
        interest_rate=0.1399,
        max_duration_years=8,
    )

    formatted = format_decision(decision)

    assert "Application 123: ✅ APPROVED" in formatted
    assert "150,000.50" in formatted
    assert "13.99%" in formatted
    assert "8 years" in formatted
    assert "5,000.75" in formatted


def test_format_decision_rejected():
    """Test formatting of rejected decision."""
    decision = Decision(
        application_id=124,
        is_approved=False,
        max_loan_amount=0.0,
        rejection_reason="Age below minimum requirement",
        monthly_disposable_amount=None,
        interest_rate=None,
        max_duration_years=None,
    )

    formatted = format_decision(decision)

    assert "Application 124: ❌ REJECTED" in formatted
    assert "Age below minimum requirement" in formatted


def test_format_decision_strict():
    """Test formatting with strict JSON output."""
    decision = Decision(
        application_id=123,
        is_approved=True,
        max_loan_amount=150000.50,
        rejection_reason=None,
        monthly_disposable_amount=5000.75,
        interest_rate=0.1399,
        max_duration_years=8,
    )

    formatted = format_decision(decision, strict=True)

    # Should be valid JSON
    parsed = json.loads(formatted)
    assert parsed["application_id"] == 123
    assert parsed["is_approved"] is True
    assert parsed["max_loan_amount"] == 150000.50


def test_process_single_file(capsys):
    """Test processing a single file."""
    # Create temporary file with valid application data
    app_data = {
        "application_id": 123,
        "product_type": "car_loan",
        "age": 30,
        "gross_income_annual": 500000,
        "total_sum_debt": 200000,
        "housing_cost_monthly": 8000,
        "debt_cost_monthly": 3000,
        "transportation_cost_monthly": 500,
        "number_of_children": 1,
        "credit_score": 400,
        "has_payment_remarks": False,
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(app_data, f)
        temp_path = f.name

    try:
        process_single_file(temp_path)
        captured = capsys.readouterr()
        assert "Application 123: ✅ APPROVED" in captured.out
    finally:
        Path(temp_path).unlink()


def test_process_single_file_strict(capsys):
    """Test processing a single file with strict output."""
    app_data = {
        "application_id": 123,
        "product_type": "car_loan",
        "age": 30,
        "gross_income_annual": 500000,
        "total_sum_debt": 200000,
        "housing_cost_monthly": 8000,
        "debt_cost_monthly": 3000,
        "transportation_cost_monthly": 500,
        "number_of_children": 1,
        "credit_score": 400,
        "has_payment_remarks": False,
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(app_data, f)
        temp_path = f.name

    try:
        process_single_file(temp_path, strict=True)
        captured = capsys.readouterr()

        # Should be valid JSON
        parsed = json.loads(captured.out)
        assert parsed["application_id"] == 123
        assert parsed["is_approved"] is True
    finally:
        Path(temp_path).unlink()


def test_process_batch_file(capsys):
    """Test processing a batch file."""
    apps_data = [
        {
            "application_id": 1,
            "product_type": "car_loan",
            "age": 30,
            "gross_income_annual": 500000,
            "total_sum_debt": 200000,
            "housing_cost_monthly": 8000,
            "debt_cost_monthly": 3000,
            "transportation_cost_monthly": 500,
            "number_of_children": 1,
            "credit_score": 400,
            "has_payment_remarks": False,
        },
        {
            "application_id": 2,
            "product_type": "car_loan",
            "age": 20,  # Should be rejected
            "gross_income_annual": 500000,
            "total_sum_debt": 200000,
            "housing_cost_monthly": 8000,
            "debt_cost_monthly": 3000,
            "transportation_cost_monthly": 500,
            "number_of_children": 1,
            "credit_score": 400,
            "has_payment_remarks": False,
        },
    ]

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(apps_data, f)
        temp_path = f.name

    try:
        process_batch_file(temp_path)
        captured = capsys.readouterr()

        assert "Processed 2 applications:" in captured.out
        assert "Approved: 1" in captured.out
        assert "Rejected: 1" in captured.out
        assert "Application 1: ✅ APPROVED" in captured.out
        assert "Application 2: ❌ REJECTED" in captured.out
    finally:
        Path(temp_path).unlink()


def test_process_batch_file_strict(capsys):
    """Test processing a batch file with strict output."""
    apps_data = [
        {
            "application_id": 1,
            "product_type": "car_loan",
            "age": 30,
            "gross_income_annual": 500000,
            "total_sum_debt": 200000,
            "housing_cost_monthly": 8000,
            "debt_cost_monthly": 3000,
            "transportation_cost_monthly": 500,
            "number_of_children": 1,
            "credit_score": 400,
            "has_payment_remarks": False,
        },
    ]

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(apps_data, f)
        temp_path = f.name

    try:
        process_batch_file(temp_path, strict=True)
        captured = capsys.readouterr()

        # Should be valid JSON array
        parsed = json.loads(captured.out)
        assert len(parsed) == 1
        assert parsed[0]["application_id"] == 1
        assert parsed[0]["is_approved"] is True
    finally:
        Path(temp_path).unlink()


def test_main_file_argument():
    """Test main function with file argument."""
    test_args = ["cli", "--file", "data/one_app.json"]

    with patch("sys.argv", test_args):
        with patch("cli.main.process_single_file") as mock_process:
            with patch("pathlib.Path.exists", return_value=True):
                main()
                mock_process.assert_called_once_with("data/one_app.json", False)


def test_main_batch_argument():
    """Test main function with batch argument."""
    test_args = ["cli", "--batch", "data/many_apps.json"]

    with patch("sys.argv", test_args):
        with patch("cli.main.process_batch_file") as mock_process:
            with patch("pathlib.Path.exists", return_value=True):
                main()
                mock_process.assert_called_once_with("data/many_apps.json", False)


def test_main_strict_flag():
    """Test main function with strict flag."""
    test_args = ["cli", "--file", "data/one_app.json", "--strict"]

    with patch("sys.argv", test_args):
        with patch("cli.main.process_single_file") as mock_process:
            with patch("pathlib.Path.exists", return_value=True):
                main()
                mock_process.assert_called_once_with("data/one_app.json", True)


def test_main_file_not_found():
    """Test main function with non-existent file."""
    test_args = ["cli", "--file", "nonexistent.json"]

    with patch("sys.argv", test_args):
        with patch("pathlib.Path.exists", return_value=False):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 1
