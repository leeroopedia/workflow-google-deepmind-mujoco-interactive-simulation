"""
GLFW window management for MuJoCo visualization.

Creates and manages the OpenGL window using GLFW. Corresponds to
Step 4 (Create_window_and_register_callbacks) and the windowing portion
of Step 5 (Run_simulation_loop) of the interactive simulation workflow.
"""

import logging
from typing import Optional

import glfw

logger = logging.getLogger(__name__)


class Window:
    """GLFW window wrapper for MuJoCo visualization.

    Initializes GLFW, creates an OpenGL window, and manages the
    window lifecycle including buffer swapping and event polling.

    Args:
        width: Window width in pixels.
        height: Window height in pixels.
        title: Window title string.
        vsync: Whether to enable vertical sync.
    """

    def __init__(
        self,
        width: int = 1200,
        height: int = 900,
        title: str = "MuJoCo Interactive Simulation",
        vsync: bool = True,
    ) -> None:
        if not glfw.init():
            raise RuntimeError("Could not initialize GLFW")

        self._window = glfw.create_window(width, height, title, None, None)
        if not self._window:
            glfw.terminate()
            raise RuntimeError("Could not create GLFW window")

        glfw.make_context_current(self._window)
        glfw.swap_interval(1 if vsync else 0)

        logger.info("Window created: %dx%d, vsync=%s", width, height, vsync)

    @property
    def handle(self) -> object:
        """Return the raw GLFW window handle."""
        return self._window

    def should_close(self) -> bool:
        """Check if the window close has been requested."""
        return glfw.window_should_close(self._window)

    def get_framebuffer_size(self) -> tuple:
        """Get the framebuffer size in pixels.

        Returns:
            Tuple of (width, height) in pixels.
        """
        return glfw.get_framebuffer_size(self._window)

    def swap_buffers(self) -> None:
        """Swap the front and back OpenGL buffers (blocking with vsync)."""
        glfw.swap_buffers(self._window)

    def poll_events(self) -> None:
        """Process pending GLFW events and trigger registered callbacks."""
        glfw.poll_events()

    def set_key_callback(self, callback) -> None:
        """Register a keyboard callback function."""
        glfw.set_key_callback(self._window, callback)

    def set_cursor_pos_callback(self, callback) -> None:
        """Register a mouse movement callback function."""
        glfw.set_cursor_pos_callback(self._window, callback)

    def set_mouse_button_callback(self, callback) -> None:
        """Register a mouse button callback function."""
        glfw.set_mouse_button_callback(self._window, callback)

    def set_scroll_callback(self, callback) -> None:
        """Register a scroll wheel callback function."""
        glfw.set_scroll_callback(self._window, callback)

    def close(self) -> None:
        """Terminate GLFW and release window resources.

        Note: glfwTerminate may crash on Linux with NVIDIA drivers.
        This is a known platform-specific issue.
        """
        import platform

        if platform.system() != "Linux":
            glfw.terminate()
        logger.info("Window closed")
