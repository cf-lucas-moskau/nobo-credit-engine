"""I/O utilities for the credit engine."""

import json
from pathlib import Path
from typing import List, Union, Any
from credit_engine.models import Application


def load_application_from_file(file_path: Union[str, Path]) -> Application:
    """Load a single application from a JSON file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return Application.model_validate(data)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in file {file_path}: {e}") from e
    except Exception as e:
        raise ValueError(f"Failed to parse application from {file_path}: {e}") from e


def load_applications_from_file(file_path: Union[str, Path]) -> List[Application]:
    """Load multiple applications from a JSON file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, dict):
            # Single application
            return [Application.model_validate(data)]
        elif isinstance(data, list):
            # Multiple applications
            return [Application.model_validate(item) for item in data]
        else:
            raise ValueError("Expected JSON object or array")

    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in file {file_path}: {e}") from e
    except Exception as e:
        raise ValueError(f"Failed to parse applications from {file_path}: {e}") from e


def save_decisions_to_file(decisions: List[dict[str, Any]], file_path: Union[str, Path]) -> None:
    """Save decisions to a JSON file."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(decisions, f, indent=2, ensure_ascii=False)
    except Exception as e:
        raise ValueError(f"Failed to save decisions to {file_path}: {e}") from e
