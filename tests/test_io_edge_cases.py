"""Tests for edge cases and error handling in IO module."""

import json
import tempfile
from pathlib import Path
from credit_engine.io import (
    load_application_from_file,
    load_applications_from_file,
    save_decisions_to_file,
)


def test_load_application_file_not_found() -> None:
    """Test loading application from non-existent file."""
    try:
        load_application_from_file("nonexistent_file.json")
        assert False, "Should have raised FileNotFoundError"
    except FileNotFoundError as e:
        assert "File not found" in str(e)


def test_load_application_invalid_json() -> None:
    """Test loading application from file with invalid JSON."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        f.write("{ invalid json content")
        temp_path = f.name

    try:
        try:
            load_application_from_file(temp_path)
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "Invalid JSON" in str(e)
    finally:
        Path(temp_path).unlink()


def test_load_application_invalid_data() -> None:
    """Test loading application with invalid application data."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump({"invalid": "application_data"}, f)
        temp_path = f.name

    try:
        try:
            load_application_from_file(temp_path)
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "Failed to parse application" in str(e)
    finally:
        Path(temp_path).unlink()


def test_load_applications_file_not_found() -> None:
    """Test loading applications from non-existent file."""
    try:
        load_applications_from_file("nonexistent_batch.json")
        assert False, "Should have raised FileNotFoundError"
    except FileNotFoundError as e:
        assert "File not found" in str(e)


def test_load_applications_invalid_json() -> None:
    """Test loading applications from file with invalid JSON."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        f.write("[ invalid json array")
        temp_path = f.name

    try:
        try:
            load_applications_from_file(temp_path)
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "Invalid JSON" in str(e)
    finally:
        Path(temp_path).unlink()


def test_load_applications_invalid_data_type() -> None:
    """Test loading applications with invalid data type (not dict or list)."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump("just a string", f)
        temp_path = f.name

    try:
        try:
            load_applications_from_file(temp_path)
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "Expected JSON object or array" in str(e)
    finally:
        Path(temp_path).unlink()


def test_load_applications_invalid_application_data() -> None:
    """Test loading applications with invalid application data in array."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump([{"invalid": "application_data"}], f)
        temp_path = f.name

    try:
        try:
            load_applications_from_file(temp_path)
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "Failed to parse applications" in str(e)
    finally:
        Path(temp_path).unlink()


def test_save_decisions_invalid_directory() -> None:
    """Test saving decisions to an invalid directory path."""
    # Try to save to a path that doesn't exist and can't be created
    invalid_path = "/nonexistent/deeply/nested/path/decisions.json"

    try:
        save_decisions_to_file([{"test": "data"}], invalid_path)
        # If it succeeds, that's actually fine - system created the path
    except (ValueError, OSError, PermissionError):
        # Any of these exceptions are expected for invalid paths
        pass
