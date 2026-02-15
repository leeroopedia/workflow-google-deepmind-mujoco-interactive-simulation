#!/usr/bin/env python3
"""
Run an interactive MuJoCo physics simulation with 3D visualization.

Loads a MuJoCo model (MJCF XML, URDF, or MJB binary), opens a window,
and runs a real-time physics simulation with mouse/keyboard interaction.

Usage:
    python scripts/run_simulation.py models/humanoid.xml
    python scripts/run_simulation.py --config config/default.yaml models/humanoid.xml
    python scripts/run_simulation.py --help

Controls:
    Mouse left drag      Rotate camera
    Mouse right drag     Translate camera
    Scroll wheel         Zoom in/out
    Shift + drag         Horizontal rotate/translate
    Backspace            Reset simulation
    Space                Pause/resume
"""

import argparse
import logging
import sys
from pathlib import Path

import yaml

# Add project root to path so we can import src modules
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.simulation.loader import load_model
from src.simulation.state import initialize_data
from src.simulation.engine import SimulationEngine
from src.visualization.renderer import Renderer
from src.visualization.window import Window
from src.callbacks.input_handler import InputHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def load_config(config_path: str) -> dict:
    """Load configuration from a YAML file.

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        Configuration dictionary.
    """
    path = Path(config_path)
    if not path.exists():
        logger.warning("Config file not found: %s, using defaults", config_path)
        return {}
    with open(path) as f:
        return yaml.safe_load(f) or {}


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "model",
        type=str,
        help="Path to MuJoCo model file (.xml, .mjcf, .urdf, or .mjb)",
    )
    parser.add_argument(
        "--config",
        type=str,
        default=str(PROJECT_ROOT / "config" / "default.yaml"),
        help="Path to YAML configuration file (default: config/default.yaml)",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=None,
        help="Window width in pixels (overrides config)",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=None,
        help="Window height in pixels (overrides config)",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=None,
        help="Target rendering FPS (overrides config)",
    )
    args = parser.parse_args()

    # Load configuration
    config = load_config(args.config)
    window_cfg = config.get("window", {})
    vis_cfg = config.get("visualization", {})
    sim_cfg = config.get("simulation", {})
    cam_cfg = config.get("camera", {})

    # Apply CLI overrides
    width = args.width or window_cfg.get("width", 1200)
    height = args.height or window_cfg.get("height", 900)
    target_fps = args.fps or sim_cfg.get("target_fps", 60)

    logger.info("Starting MuJoCo Interactive Simulation")

    # Step 1: Load model
    model = load_model(args.model)

    # Step 2: Initialize simulation data
    data = initialize_data(model)

    # Step 3 & 4: Create window (must happen before renderer for OpenGL context)
    window = Window(
        width=width,
        height=height,
        title=window_cfg.get("title", "MuJoCo Interactive Simulation"),
        vsync=window_cfg.get("vsync", True),
    )

    # Step 3: Initialize visualization
    renderer = Renderer(
        model=model,
        max_geom=vis_cfg.get("max_geom", 2000),
        font_scale=vis_cfg.get("font_scale", 150),
    )

    # Configure camera from config
    renderer.configure_camera(
        distance=cam_cfg.get("distance", 4.0),
        azimuth=cam_cfg.get("azimuth", 90.0),
        elevation=cam_cfg.get("elevation", -20.0),
        lookat=tuple(cam_cfg.get("lookat", [0.0, 0.0, 0.75])),
    )

    # Create simulation engine
    engine = SimulationEngine(
        model=model,
        data=data,
        target_fps=target_fps,
        real_time_factor=sim_cfg.get("real_time_factor", 1.0),
    )

    # Step 4: Register input callbacks
    InputHandler(window, renderer, engine)

    logger.info("Entering simulation loop (target %d FPS)", target_fps)
    logger.info("Controls: mouse=camera, backspace=reset, space=pause, close window=quit")

    # Step 5: Run simulation loop
    try:
        while not window.should_close():
            # Advance physics
            engine.step_frame()

            # Get framebuffer size
            fb_width, fb_height = window.get_framebuffer_size()

            # Update scene and render
            renderer.update_scene(data)
            renderer.render(fb_width, fb_height)

            # Swap buffers and poll events
            window.swap_buffers()
            window.poll_events()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")

    # Step 6: Cleanup
    logger.info("Cleaning up resources")
    renderer.cleanup()
    window.close()
    logger.info("Simulation ended")


if __name__ == "__main__":
    main()
