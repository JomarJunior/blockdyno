# 🦖 BlockDyno

[![Python](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A powerful Python package for simulating non-linear continuous-time systems using a block-graph approach, with built-in support for algebraic loops. Built on top of SciPy's robust numerical integration capabilities.

## 🌟 Features

- 📦 Block-based system modeling
- ⚡ Support for algebraic loop simulation
- 🔢 Built on SciPy's numerical integration
- 📊 Matplotlib-based visualization
- 🎛️ Feedback linearization control support
- 🔄 Second-order plant simulation
- 📈 Phase space and time series plotting

## 🛠️ Installation

Requires Python 3.13 or higher.

```bash
pip install blockdyno # NOT YET PUBLISHED
```

While the package is not yet published on PyPI, you can install it directly from the source code by cloning the repository and running:

### Clone the repository

```bash
git clone https://github.com/JomarJunior/blockdyno.git
```

### Navigate to the project directory

```bash
cd blockdyno
```

### Create the virtual environment

```bash
python -m venv .venv
```

### Activate the virtual environment

```bash
source .venv/bin/activate  # On Windows use .venv\Scripts\activate
```

### Install poetry for dependency management

```bash
pip install poetry
```

### Install the package dependencies

```bash
poetry install
```

## 📋 Dependencies

- NumPy >= 2.3
- SciPy >= 1.16
- Matplotlib >= 3.10

## 🚀 Quick Start

Here's a simple example of how to use BlockDyno for a non-linear control system:

```python
from typing import Dict
from blockdyno.domain.blocks import (
    Constant,
    Block,
    FeedbackLinearizationController,
    SecondOrderPlant,
)
from blockdyno.domain.topology import Graph
from blockdyno.engine.scipy_runner import ScipyRunner
from blockdyno.interfaces.matplotlib_viewer import plot_time_series, plot_state_phase
import numpy as np
import matplotlib.pyplot as plt


# Define a custom input function
def f_example(ydot, y):
    return 0.1 * ydot + 4 * y - y**3


# Reference
ref_point = 1.0


# Create the system
g = Graph()

# Add blocks
g.add_block("plant", SecondOrderPlant(1.0, f_example, y0=0.0))
g.add_block("ctrl", FeedbackLinearizationController(1.0, f_example, k1=1, k2=1))
g.add_block("ref", Constant(ref_point))

# Connect blocks
g.connect(("ref", "out"), ("ctrl", "r"))
g.connect(("plant", "y"), ("ctrl", "y"))
g.connect(("plant", "ydot"), ("ctrl", "ydot"))
g.connect(("ctrl", "v"), ("plant", "v"))

# Create runner and simulate
runner = ScipyRunner(g, solver="RK45")
sol = runner.simulate(
    (0.0, 10.0),
)

# Plot results using the provided viewer
fig, ax = plot_state_phase(sol.y.T, runner.assembler, "plant", (0, 1))
ax.set_xlabel("Position (y)")
ax.set_ylabel("Velocity (ydot)")
ax.set_title("Phase Plot of Second Order Plant with Feedback Linearization Control")

# Add the reference point
ax.plot(ref_point, 0, "ro", label="Reference Point")
ax.legend()

# Save the plot
plt.savefig("images/phase_plot_with_control.png")

# Clear figure for time series plot
plt.clf()
fig, ax = plot_time_series(sol.t, sol.y.T, runner.assembler, [("plant",)])
ax.set_title("Time Series of Second Order Plant with Feedback Linearization Control")

# Save the time series plot
plt.savefig("images/time_series_with_control.png")
```

This example sets up a second-order plant with a feedback linearization controller and simulates its response to a constant reference input. Below is the block diagram of the system:

```plantuml
@startuml "Block Diagram"
!theme plain
skinparam linetype ortho

rectangle Constant
rectangle FeedbackLinearizationController
rectangle SecondOrderPlant

circle "out" as out

Constant -r-> FeedbackLinearizationController : r
out -l-> FeedbackLinearizationController : y, y'
FeedbackLinearizationController -r-> SecondOrderPlant : v
SecondOrderPlant -r-> out: "y, y'"
@enduml
```

## 🏗️ Architecture

The package is organized into several key components:

- `domain/`: Core domain models and blocks
  - `base.py`: Base block definitions
  - `blocks.py`: Implemented block types
  - `topology.py`: Graph-based system topology
- `engine/`: Simulation engine
  - `scipy_runner.py`: SciPy-based numerical integration
  - `assembler.py`: System assembly utilities
- `interfaces/`: Visualization and I/O
  - `matplotlib_viewer.py`: Plotting utilities

## 📚 Documentation

Detailed documentation is available in the `docs/` directory:

- [Package Documentation](docs/package-documentation.md)

## 🔬 Use Cases

- Non-linear control system simulation
- Feedback linearization studies
- Dynamic system analysis
- Control algorithm prototyping
- Phase space analysis

## 👤 Author

**Jomar Junior**  
Email: [jomarjunior@poli.ufrj.br](mailto:jomarjunior@poli.ufrj.br)

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

## ⭐ Show your support

Give a ⭐️ if this project helped you!
