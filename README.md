# FORMCRAFT

**FORMCRAFT is a Python-based Grasshopper toolkit for architectural facade design, solar shading analysis, and multi-objective optimization.**

It helps designers evaluate facade shading performance and explore alternative shading-panel dimensions through a Pareto optimization workflow.

## Features

### 1. Solar Shading Analysis

`FC_ShadingAnalysis`

Evaluates the shaded area produced by a facade shading panel over a selected time period.

**Inputs:**
- Latitude and longitude
- Date
- Start time and end time
- Sampling interval in minutes
- Facade width and height
- Panel width and depth
- Timezone

**Outputs:**
- Average shaded area
- Number of samples
- Shaded area at each sample

### 2. Pareto Optimization

`FC_ParetoOptimization`

Searches different combinations of shading-panel width and depth and evaluates their performance.

The optimization considers two objectives:

- Minimize panel area.
- Maximize average shaded area.

**Inputs:**
- Latitude and longitude
- Date and analysis time range
- Sampling interval
- Facade width and height
- Candidate panel widths
- Candidate panel depths

**Outputs:**
- All evaluated designs
- Pareto-optimal designs
- Pareto width values
- Pareto depth values
- Pareto panel areas
- Pareto average shaded areas

The component returns a Pareto front rather than selecting one universally best design. Designers can compare the trade-offs between material area and shading performance.

## Geometry and Solar Model

The current V1 model uses the following coordinate convention:

- X: East–West direction
- Y: North–South direction
- Z: Vertical direction
- Facade plane: Y = 0
- Facade exterior: Y-negative side
- Shading panel: Extends from Y = 0 toward negative Y

The model evaluates sunlight coming from the Y-negative side and above the horizon.

The current implementation assumes this fixed facade orientation.

## Project Structure

```text
FORMCRAFT/
├── components/
│   ├── FC_ParetoOptimization/
│   ├── FC_ShadingAnalysis/
│   └── ...
├── src/
│   └── my_tool/
│       ├── optimization.py
│       ├── shading.py
│       ├── solar.py
│       └── ...
├── tests/
├── scripts/
├── pyproject.toml
├── README.md
└── yak.json
```

The project separates the Python core from the Grasshopper component adapters:

- `src/my_tool/`: Core calculations and algorithms.
- `components/`: Grasshopper component interfaces and metadata.
- `tests/`: Automated tests for the Python core and component definitions.

## Requirements

- Windows 11
- Rhino 8
- Grasshopper
- Python 3.9 or later for the Python project environment
- `uv` for project dependency management and development

## Installation

The project is distributed as a Rhino 8 Yak package.

**Release package:**

`my-tool-0.1.2-rh8_0-any.yak`

To install the package using Rhino 8's Yak command-line tool on Windows:

```powershell
& "C:\Program Files\Rhino 8\System\Yak.exe" install ".\my-tool-0.1.2-rh8_0-any.yak"
```

Restart Rhino and open Grasshopper after installation.

The `FC_ParetoOptimization` and `FC_ShadingAnalysis` components should then be available in the Grasshopper component tabs.

## Development and Testing

Install the project dependencies:

```bash
uv sync
```

Run the automated test suite:

```bash
python -m pytest
```

The tests verify the Python core functions and Grasshopper component definitions without requiring the Rhino graphical interface.

## Build the Yak Package

To build the Grasshopper package:

```bash
uv run --no-project --python 3.11 scripts/ghuser.py --version 0.1.2
```

The generated package is placed in the `dist/` directory.

## Version

**Current release:** 0.1.2

**Target platform:** Rhino 8 on Windows

## Project Repository

[FORMCRAFT on GitHub](https://github.com/CCL208/FORMCRAFT)
