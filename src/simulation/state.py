"""
Simulation state initialization.

Allocates and initializes the mjData structure that holds the complete
dynamic simulation state. Corresponds to Step 2 (Initialize_simulation_data)
of the interactive simulation workflow.
"""

import logging

import mujoco

logger = logging.getLogger(__name__)


def initialize_data(model: mujoco.MjModel) -> mujoco.MjData:
    """Allocate simulation data and run forward dynamics to initialize.

    Creates an mjData instance from the model, then runs a forward pass
    to ensure all derived quantities (positions, velocities, forces) are
    consistent with the initial state.

    Args:
        model: Compiled MuJoCo model.

    Returns:
        Initialized simulation data with all derived fields populated.
    """
    logger.info("Allocating simulation data")
    data = mujoco.MjData(model)

    # Run forward dynamics to populate all derived quantities from
    # the initial state (qpos, qvel set to defaults).
    mujoco.mj_forward(model, data)

    logger.info(
        "Simulation data initialized: time=%.3f, ncon=%d",
        data.time,
        data.ncon,
    )
    return data
