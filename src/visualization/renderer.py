"""
Visualization renderer for MuJoCo.

Manages the abstract scene, rendering context, camera, and visualization
options. Corresponds to Step 3 (Initialize_visualization) and the rendering
portion of Step 5 (Run_simulation_loop) of the interactive simulation workflow.
"""

import logging
from typing import Optional, Tuple

import mujoco

logger = logging.getLogger(__name__)

# Map config values to MuJoCo font scale constants
FONT_SCALE_MAP = {
    50: mujoco.mjtFontScale.mjFONTSCALE_50,
    100: mujoco.mjtFontScale.mjFONTSCALE_100,
    150: mujoco.mjtFontScale.mjFONTSCALE_150,
    200: mujoco.mjtFontScale.mjFONTSCALE_200,
}


class Renderer:
    """Manages MuJoCo visualization: camera, options, scene, and rendering context.

    Args:
        model: Compiled MuJoCo model.
        max_geom: Maximum number of geometries in the scene.
        font_scale: Font scale for UI overlays (50, 100, 150, or 200).
    """

    def __init__(
        self,
        model: mujoco.MjModel,
        max_geom: int = 2000,
        font_scale: int = 150,
    ) -> None:
        self.model = model

        # Initialize camera with default free-camera settings
        self.camera = mujoco.MjvCamera()
        mujoco.mjv_defaultCamera(self.camera)

        # Initialize visualization options
        self.option = mujoco.MjvOption()
        mujoco.mjv_defaultOption(self.option)

        # Allocate abstract scene
        self.scene = mujoco.MjvScene(model, maxgeom=max_geom)

        # Initialize rendering context (requires active OpenGL context)
        self.context = mujoco.MjrContext(
            model,
            FONT_SCALE_MAP.get(font_scale, mujoco.mjtFontScale.mjFONTSCALE_150),
        )

        # Perturbation object for interactive mouse dragging
        self.perturbation = mujoco.MjvPerturb()

        logger.info(
            "Renderer initialized: max_geom=%d, font_scale=%d",
            max_geom,
            font_scale,
        )

    def configure_camera(
        self,
        distance: float = 4.0,
        azimuth: float = 90.0,
        elevation: float = -20.0,
        lookat: Optional[Tuple[float, float, float]] = None,
    ) -> None:
        """Configure the camera position and orientation.

        Args:
            distance: Distance from the look-at point.
            azimuth: Horizontal rotation angle in degrees.
            elevation: Vertical rotation angle in degrees.
            lookat: 3D point the camera looks at (x, y, z).
        """
        self.camera.distance = distance
        self.camera.azimuth = azimuth
        self.camera.elevation = elevation
        if lookat is not None:
            self.camera.lookat[0] = lookat[0]
            self.camera.lookat[1] = lookat[1]
            self.camera.lookat[2] = lookat[2]

    def update_scene(self, data: mujoco.MjData) -> None:
        """Update the abstract scene from the current simulation state.

        Extracts renderable geometry from the simulation data and populates
        the scene buffer for rendering.

        Args:
            data: Current simulation data.
        """
        mujoco.mjv_updateScene(
            self.model,
            data,
            self.option,
            self.perturbation,
            self.camera,
            mujoco.mjtCatBit.mjCAT_ALL,
            self.scene,
        )

    def render(self, viewport_width: int, viewport_height: int) -> None:
        """Render the scene to the active framebuffer.

        Args:
            viewport_width: Width of the render viewport in pixels.
            viewport_height: Height of the render viewport in pixels.
        """
        viewport = mujoco.MjrRect(0, 0, viewport_width, viewport_height)
        mujoco.mjr_render(viewport, self.scene, self.context)

    def cleanup(self) -> None:
        """Free visualization resources.

        Releases the scene and rendering context GPU resources.
        Must be called before destroying the OpenGL context.
        """
        self.scene = None
        self.context = None
        logger.info("Renderer resources freed")
