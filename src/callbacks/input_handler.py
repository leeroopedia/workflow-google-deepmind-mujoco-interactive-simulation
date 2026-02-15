"""
Input handling callbacks for mouse and keyboard interaction.

Translates GLFW input events into camera movements and simulation
control commands. Corresponds to the callback registration in Step 4
and input processing in Step 5 of the interactive simulation workflow.
"""

import logging

import glfw
import mujoco

logger = logging.getLogger(__name__)


class InputHandler:
    """Manages keyboard and mouse input for interactive simulation.

    Registers GLFW callbacks that translate user input into camera
    manipulation (rotate, translate, zoom) and simulation control
    commands (reset, pause).

    Args:
        window: Window instance to register callbacks on.
        renderer: Renderer instance whose camera will be controlled.
        engine: SimulationEngine instance for reset/pause commands.
    """

    def __init__(self, window, renderer, engine) -> None:
        self._renderer = renderer
        self._engine = engine
        self._model = renderer.model

        # Mouse state tracking
        self._button_left = False
        self._button_middle = False
        self._button_right = False
        self._last_x = 0.0
        self._last_y = 0.0

        # Register GLFW callbacks
        window.set_key_callback(self._keyboard_callback)
        window.set_mouse_button_callback(self._mouse_button_callback)
        window.set_cursor_pos_callback(self._mouse_move_callback)
        window.set_scroll_callback(self._scroll_callback)

        logger.info("Input callbacks registered")

    def _keyboard_callback(
        self, window, key: int, scancode: int, action: int, mods: int
    ) -> None:
        """Handle keyboard events.

        Backspace: Reset simulation to initial state.
        Space: Toggle pause.
        """
        if action != glfw.PRESS:
            return

        if key == glfw.KEY_BACKSPACE:
            self._engine.reset()
        elif key == glfw.KEY_SPACE:
            self._engine.toggle_pause()

    def _mouse_button_callback(
        self, window, button: int, action: int, mods: int
    ) -> None:
        """Handle mouse button events. Track which buttons are pressed."""
        self._button_left = glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_LEFT) == glfw.PRESS
        self._button_middle = glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_MIDDLE) == glfw.PRESS
        self._button_right = glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_RIGHT) == glfw.PRESS

        self._last_x, self._last_y = glfw.get_cursor_pos(window)

    def _mouse_move_callback(self, window, xpos: float, ypos: float) -> None:
        """Handle mouse movement for camera control.

        Left button drag: Rotate camera.
        Right button drag: Translate camera.
        Middle button drag: Zoom camera.
        Shift modifier: Switch between horizontal and vertical modes.
        """
        if not (self._button_left or self._button_middle or self._button_right):
            return

        dx = xpos - self._last_x
        dy = ypos - self._last_y
        self._last_x = xpos
        self._last_y = ypos

        width, height = glfw.get_window_size(window)
        if height == 0:
            return

        mod_shift = (
            glfw.get_key(window, glfw.KEY_LEFT_SHIFT) == glfw.PRESS
            or glfw.get_key(window, glfw.KEY_RIGHT_SHIFT) == glfw.PRESS
        )

        if self._button_right:
            action = mujoco.mjtMouse.mjMOUSE_MOVE_H if mod_shift else mujoco.mjtMouse.mjMOUSE_MOVE_V
        elif self._button_left:
            action = mujoco.mjtMouse.mjMOUSE_ROTATE_H if mod_shift else mujoco.mjtMouse.mjMOUSE_ROTATE_V
        else:
            action = mujoco.mjtMouse.mjMOUSE_ZOOM

        mujoco.mjv_moveCamera(
            self._model,
            action,
            dx / height,
            dy / height,
            self._renderer.scene,
            self._renderer.camera,
        )

    def _scroll_callback(self, window, xoffset: float, yoffset: float) -> None:
        """Handle scroll wheel for camera zoom."""
        mujoco.mjv_moveCamera(
            self._model,
            mujoco.mjtMouse.mjMOUSE_ZOOM,
            0,
            -0.05 * yoffset,
            self._renderer.scene,
            self._renderer.camera,
        )
