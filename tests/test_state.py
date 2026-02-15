"""Tests for the simulation state initialization module."""

import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.simulation.loader import load_model
from src.simulation.state import initialize_data


MODELS_DIR = PROJECT_ROOT / "models"


class TestInitializeData:
    """Tests for initialize_data function."""

    def test_creates_data_from_model(self):
        """initialize_data returns an MjData with consistent state."""
        model_path = MODELS_DIR / "humanoid.xml"
        if not model_path.exists():
            pytest.skip("Test model not found")

        model = load_model(str(model_path))
        data = initialize_data(model)

        assert data is not None
        assert data.time == 0.0
        # After mj_forward, qpos should be populated
        assert len(data.qpos) > 0
