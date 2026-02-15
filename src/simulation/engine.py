"""
Physics simulation engine.

Manages the simulation loop timing, stepping the physics at the correct
rate to maintain real-time pacing. Corresponds to the physics portion of
Step 5 (Run_simulation_loop) of the interactive simulation workflow.
"""

import logging
import time

import mujoco

logger = logging.getLogger(__name__)


class SimulationEngine:
    """Manages physics stepping with real-time synchronization.

    The engine advances the simulation in sub-steps within each render
    frame to maintain real-time pacing. If the simulation is faster than
    real-time (typical for MuJoCo), sub-steps complete before the next
    frame deadline.

    Args:
        model: Compiled MuJoCo model.
        data: Initialized simulation data.
        target_fps: Target rendering frame rate.
        real_time_factor: Simulation speed relative to wall clock (1.0 = real-time).
    """

    def __init__(
        self,
        model: mujoco.MjModel,
        data: mujoco.MjData,
        target_fps: int = 60,
        real_time_factor: float = 1.0,
    ) -> None:
        self.model = model
        self.data = data
        self.target_fps = target_fps
        self.real_time_factor = real_time_factor
        self._paused = False
        self._wall_start = time.time()
        self._sim_start = data.time

    @property
    def paused(self) -> bool:
        """Whether the simulation is paused."""
        return self._paused

    def toggle_pause(self) -> None:
        """Toggle simulation pause state."""
        self._paused = not self._paused
        state = "paused" if self._paused else "resumed"
        logger.info("Simulation %s at time=%.3f", state, self.data.time)
        if not self._paused:
            self._wall_start = time.time()
            self._sim_start = self.data.time

    def reset(self) -> None:
        """Reset simulation to initial state."""
        mujoco.mj_resetData(self.model, self.data)
        mujoco.mj_forward(self.model, self.data)
        self._wall_start = time.time()
        self._sim_start = self.data.time
        logger.info("Simulation reset")

    def step_frame(self) -> None:
        """Advance simulation by one frame duration (1/target_fps seconds).

        Steps the physics in a loop until the simulation time has advanced
        by 1/target_fps * real_time_factor seconds. This maintains
        real-time synchronization with the rendering frame rate.
        """
        if self._paused:
            return

        frame_duration = self.real_time_factor / self.target_fps
        sim_target = self.data.time + frame_duration

        while self.data.time < sim_target:
            mujoco.mj_step(self.model, self.data)
