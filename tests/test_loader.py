"""Tests for the model loading module."""

import os
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.simulation.loader import load_model


MODELS_DIR = PROJECT_ROOT / "models"


class TestLoadModel:
    """Tests for load_model function."""

    def test_load_xml_model(self):
        """Loading a valid XML model returns an MjModel."""
        model_path = MODELS_DIR / "humanoid.xml"
        if not model_path.exists():
            pytest.skip("Test model not found")

        model = load_model(str(model_path))
        assert model is not None
        assert model.nbody > 0
        assert model.ngeom > 0

    def test_file_not_found_raises(self):
        """Loading a nonexistent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            load_model("/nonexistent/model.xml")

    def test_unsupported_extension_raises(self):
        """Loading a file with unsupported extension raises ValueError."""
        # Create a temporary file with unsupported extension
        tmp_path = "/tmp/_test_unsupported.txt"
        Path(tmp_path).touch()
        try:
            with pytest.raises(ValueError, match="Unsupported file extension"):
                load_model(tmp_path)
        finally:
            os.unlink(tmp_path)
