# MuJoCo Interactive Simulation

> Load a physics model and run a real-time interactive 3D simulation with mouse and keyboard controls.

## Overview

### What is this?

This project provides a complete workflow for launching an interactive physics simulation using [MuJoCo](https://github.com/google-deepmind/mujoco), Google DeepMind's physics engine. You point it at a model file, and it opens a window where you can watch the physics unfold in real time while controlling the camera with your mouse.

### Why use this?

Setting up a MuJoCo simulation from scratch requires coordinating several subsystems: model compilation, state allocation, OpenGL context creation, input callback wiring, and a correctly-timed render loop. This project handles all of that plumbing so you can focus on your model and experiment.

### When to use this?

Use this when you have an MJCF XML, URDF, or MJB model file and want to:

- Visually inspect a robot or mechanism configuration
- Debug joint limits, collision geometry, or contact behavior
- Demonstrate physics behavior interactively
- Get started with MuJoCo development

**Example use cases:**
- Visualizing a newly created robot URDF before training a policy
- Debugging why a simulated gripper isn't making contact correctly
- Demonstrating a MuJoCo model in a presentation or lecture

---

## Quick Start

### Prerequisites

- Python 3.10+
- A display server (X11, Wayland, or macOS — this is a graphical application)
- OpenGL 3.3+ capable GPU drivers

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-google-deepmind-mujoco-interactive-simulation.git
cd workflow-google-deepmind-mujoco-interactive-simulation
pip install -r requirements.txt
```

### Basic Usage

```bash
# Run with the included demo model
python scripts/run_simulation.py models/humanoid.xml

# Run with your own model
python scripts/run_simulation.py /path/to/your/model.xml

# Run with custom window size
python scripts/run_simulation.py --width 1920 --height 1080 models/humanoid.xml
```

### Controls

| Input | Action |
|-------|--------|
| Left mouse drag | Rotate camera |
| Right mouse drag | Translate camera |
| Scroll wheel | Zoom in/out |
| Shift + left drag | Horizontal rotate |
| Shift + right drag | Horizontal translate |
| Backspace | Reset simulation |
| Space | Pause / resume |
| Close window | Quit |

---

## Project Structure

```
workflow-google-deepmind-mujoco-interactive-simulation/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default simulation settings
├── models/
│   └── humanoid.xml              # Demo model for quick start
├── src/
│   ├── __init__.py
│   ├── simulation/
│   │   ├── __init__.py
│   │   ├── loader.py             # Model loading (MJCF, URDF, MJB)
│   │   ├── state.py              # Simulation state initialization
│   │   └── engine.py             # Physics stepping with real-time sync
│   ├── visualization/
│   │   ├── __init__.py
│   │   ├── renderer.py           # Camera, scene, and OpenGL rendering
│   │   └── window.py             # GLFW window lifecycle
│   └── callbacks/
│       ├── __init__.py
│       └── input_handler.py      # Mouse and keyboard input handling
├── scripts/
│   └── run_simulation.py         # Main entry point
└── tests/
    ├── __init__.py
    ├── test_loader.py
    └── test_state.py
```

**Why this structure?** The workflow has three distinct concerns — physics simulation, 3D visualization, and user input — that map cleanly to separate modules. The `scripts/` directory provides a clear entry point, `config/` externalizes tunable parameters, and `models/` gives users a working example out of the box.

---

## Configuration

Settings are loaded from `config/default.yaml`. You can create your own YAML file and pass it with `--config`.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `window.width` | Window width in pixels | `1200` |
| `window.height` | Window height in pixels | `900` |
| `window.vsync` | Enable vertical sync | `true` |
| `visualization.max_geom` | Max scene geometries | `2000` |
| `visualization.font_scale` | UI text scale (50/100/150/200) | `150` |
| `simulation.target_fps` | Target rendering frame rate | `60` |
| `simulation.real_time_factor` | Speed multiplier (1.0 = real-time) | `1.0` |
| `camera.distance` | Initial camera distance | `4.0` |
| `camera.azimuth` | Initial horizontal angle (degrees) | `90.0` |
| `camera.elevation` | Initial vertical angle (degrees) | `-20.0` |
| `camera.lookat` | Camera focus point [x, y, z] | `[0, 0, 0.75]` |

---

## Detailed Usage

### Step-by-Step Workflow

The simulation follows six steps, matching the MuJoCo programming pattern:

1. **Load Model** — Parse an MJCF/URDF XML file or load a pre-compiled MJB binary into an `mjModel` structure containing all static properties (body hierarchy, joint parameters, geometry).

2. **Initialize Simulation Data** — Allocate an `mjData` structure holding the full dynamic state (positions, velocities, forces, contacts). Run `mj_forward` to populate all derived quantities.

3. **Initialize Visualization** — Set up the camera, rendering options, abstract scene buffer, and GPU rendering context.

4. **Create Window & Register Callbacks** — Open a GLFW window with an OpenGL context and wire up keyboard/mouse handlers for interactive camera control.

5. **Run Simulation Loop** — Each frame: advance physics in sub-steps to maintain real-time pacing, update the scene from simulation state, render to the framebuffer, swap buffers, and poll input events.

6. **Cleanup** — Free the scene, rendering context, simulation data, and model in reverse allocation order.

### Advanced Options

```bash
# Use a custom config file
python scripts/run_simulation.py --config my_config.yaml models/humanoid.xml

# Override frame rate
python scripts/run_simulation.py --fps 30 models/humanoid.xml

# Load a URDF model
python scripts/run_simulation.py /path/to/robot.urdf

# Load a pre-compiled binary model
python scripts/run_simulation.py /path/to/model.mjb
```

### Using Your Own Models

Place any MJCF XML, URDF, or MJB file in the `models/` directory (or provide an absolute path). MuJoCo's built-in models can also be used:

```python
# In a Python script, you can find built-in model paths:
import mujoco
print(mujoco.mj_name2id)  # Use MuJoCo's model zoo
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses standard Python conventions:
- Type hints on all function signatures
- Docstrings with Args/Returns/Raises sections
- Logging instead of print statements

---

## References

- [MuJoCo GitHub Repository](https://github.com/google-deepmind/mujoco)
- [MuJoCo Documentation](https://mujoco.readthedocs.io)
- [MuJoCo Programming Guide](https://mujoco.readthedocs.io/en/stable/programming/index.html)
- [MJCF XML Reference](https://mujoco.readthedocs.io/en/stable/XMLreference.html)
- [`sample/basic.cc`](https://github.com/google-deepmind/mujoco/blob/main/sample/basic.cc) — The C reference implementation this workflow is based on

---

## License

Apache License 2.0 — See the [MuJoCo license](https://github.com/google-deepmind/mujoco/blob/main/LICENSE) for the underlying engine.
