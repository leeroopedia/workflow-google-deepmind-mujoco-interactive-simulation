"""
Model loading utilities for MuJoCo.

Supports loading models from MJCF XML files, URDF files, and pre-compiled
MJB binary files. Corresponds to Step 1 (Load_model) of the interactive
simulation workflow.
"""

import logging
from pathlib import Path
from typing import Optional

import mujoco

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".xml", ".mjcf", ".urdf", ".mjb"}


def load_model(
    model_path: str,
    vfs: Optional[dict] = None,
) -> mujoco.MjModel:
    """Load a MuJoCo model from a file.

    Supports MJCF XML (.xml, .mjcf), URDF (.urdf), and pre-compiled
    binary (.mjb) formats.

    Args:
        model_path: Path to the model file.
        vfs: Optional virtual file system dict (not commonly used in Python).

    Returns:
        Compiled MuJoCo model.

    Raises:
        FileNotFoundError: If the model file does not exist.
        ValueError: If the file extension is not supported.
        RuntimeError: If MuJoCo fails to compile or load the model.
    """
    path = Path(model_path)

    if not path.exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")

    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file extension '{ext}'. "
            f"Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    logger.info("Loading model from %s", model_path)

    if ext == ".mjb":
        model = mujoco.MjModel.from_binary_path(str(path))
    else:
        model = mujoco.MjModel.from_xml_path(str(path))

    logger.info(
        "Model loaded: %d bodies, %d joints, %d geoms, %d actuators",
        model.nbody,
        model.njnt,
        model.ngeom,
        model.nu,
    )
    return model
