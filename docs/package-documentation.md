# Non-linear Control Simulation Package Documentation

## Overview

This package is designed for simulating non-linear continuous-time systems using a block-graph approach. It supports algebraic-loop simulation and is built on top of SciPy's numerical integration capabilities.

## Core Components

### 1. Base Classes

#### Block (Abstract Base Class)

Location: `domain/base.py`
Description: Fundamental building block for all system components.

Properties:

- `input_ports`: Sequence of input port names
- `output_ports`: Sequence of output port names
- `n_state`: Number of local states
- `state`: NumPy array holding current state values

Methods:

- `__init__()`: Initializes block with zero states
- `initial_state() -> np.ndarray`: Returns initial state vector
- `derivative(t: float, state: np.ndarray, inputs: Dict[str, float]) -> np.ndarray`: Abstract method for state derivatives
- `output(t: float, state: np.ndarray, inputs: Dict[str, float]) -> Dict[str, float]`: Abstract method for block outputs

### 2. Block Implementations

#### Constant Block

Location: `domain/blocks.py`
Description: Represents a constant value source in the system.

Properties:

- No input ports
- Single output port: "out"
- No states

Methods:

- `__init__(value: float)`: Sets constant output value
- `derivative()`: Returns empty array (stateless)
- `output()`: Returns constant value

#### Adder Block

Location: `domain/blocks.py`
Description: Performs addition of two input signals.

Properties:

- Input ports: "a", "b"
- Output port: "out"
- No states

Methods:

- `derivative()`: Returns empty array (stateless)
- `output()`: Returns sum of inputs "a" and "b"

#### FirstOrderPlant Block

Location: `domain/blocks.py`
Description: Implements a first-order linear dynamic system.

Properties:

- Input port: "u"
- Output port: "y"
- One state variable

Methods:

- `__init__(a: float, b: float, x0: float = 0.0)`: Initializes plant parameters
- `derivative()`: Computes state derivative dx/dt = -ax + bu
- `output()`: Returns current state as output

#### PIDController Block

Location: `domain/blocks.py`
Description: Implements a PID (Proportional-Integral-Derivative) controller.

Properties:

- Input ports: "e" (error), "de" (error derivative)
- Output port: "u"
- One state variable (integral term)

Methods:

- `__init__(kp: float, ki: float, kd: float, initial_integral: float = 0.0)`: Sets PID gains
- `derivative()`: Updates integral term
- `output()`: Computes control signal u = kp*e + ki*∫e + kd*de

#### SecondOrderPlant Block

Location: `domain/blocks.py`
Description: Implements a second-order nonlinear dynamic system.

Properties:

- Input port: "v"
- Output ports: "y" (position), "ydot" (velocity)
- Two state variables [y, ydot]

Methods:

- `__init__(b: float, f: Callable[[float, float], float], y0: float = 0.0, ydot0: float = 0.0)`:
  - Sets plant parameter b
  - Takes nonlinear function f(ydot, y)
  - Initial conditions y0, ydot0
- `derivative()`: Computes state derivatives [ydot, -f(ydot,y) + b*v]
- `output()`: Returns current position and velocity

#### FeedbackLinearizationController Block

Location: `domain/blocks.py`
Description: Implements feedback linearization control for nonlinear systems.

Properties:

- Input ports: "y" (output), "ydot" (output derivative), "r" (reference)
- Output port: "v"
- No states (static controller)

Methods:

- `__init__(b: float, f: Callable[[float, float], float], k1: float, k2: float)`:
  - Sets plant parameter b and nonlinear function f
  - Control gains k1, k2
- `derivative()`: Returns empty array (stateless)
- `output()`: Computes control law v = (ydd_desired + f(ydot,y))/b

#### Integrator Block

Location: `domain/blocks.py`
Description: Simple integration block.

Properties:

- Input port: "in"
- Output port: "out"
- One state variable

Methods:

- `derivative()`: Returns input value as state derivative
- `output()`: Returns current state value

### 3. System Topology

#### Graph Class

Location: `domain/topology.py`
Description: Manages the interconnection of blocks in the system.

Properties:

- `blocks`: Dictionary mapping block names to Block instances
- `wiring`: List of connections between blocks

Methods:

- `add_block(name: str, block: Block)`: Adds a new block to the system
- `connect(src: Tuple[str, str], dst: Tuple[str, str])`: Creates connection between blocks

### 4. System Assembly

#### SystemAssembler Class

Location: `engine/assembler.py`
Description: Handles the composition of the complete system state.

Properties:

- `graph`: Reference to the system Graph
- `block_names`: List of block names
- `offsets`: Dictionary mapping block names to state vector indices
- `n_state_total`: Total number of states in the system

Methods:

- `__init__(graph: Graph)`: Initializes assembler and computes state offsets
- `pack_states() -> np.ndarray`: Collects states from all blocks into single vector
- `unpack_states(x: np.ndarray)`: Distributes state vector back to blocks
- `set_initial_states()`: Initializes system with blocks' initial states

## Technical Details

### State Management

- The system uses a flat state vector approach where each block's states are assigned a specific range in the global state vector
- State packing and unpacking are handled efficiently using NumPy operations
- Zero-state blocks are handled gracefully in the assembler
- Support for both linear and nonlinear state-space representations

### Block Interface

- All blocks must implement the `derivative` and `output` methods
- The `derivative` method computes the rate of change of the block's states
- The `output` method computes the block's outputs based on current state and inputs
- Flexible port naming allows intuitive signal routing

### Control System Features

- Supports both linear (PID) and nonlinear control strategies
- Feedback linearization capabilities for nonlinear systems
- Built-in blocks for common control scenarios:
  - First and second-order plant dynamics
  - PID control with anti-windup
  - State feedback control
  - Reference tracking

### System Topology

- Blocks are connected through named ports
- Connections are unidirectional (source → destination)
- The system supports algebraic loops (requires SciPy solver)
- Flexible architecture supports both SISO and MIMO systems

### Numerical Integration

- Utilizes SciPy's robust ODE solvers
- Handles stiff systems and nonlinear dynamics
- Supports both fixed-step and variable-step integration
- Efficient state management for large-scale systems

### Dependencies

- Python ≥ 3.13
- NumPy ≥ 2.3
- SciPy ≥ 1.16
- Matplotlib ≥ 3.10

## Implementation Notes

- The system is designed for continuous-time simulation
- Block states are managed using NumPy arrays for efficient computation
- The architecture supports both stateful and stateless blocks
- Error checking is implemented for duplicate blocks and invalid connections
- The system supports complex non-linear dynamics through the flexible Block interface

This documentation represents the current state of the codebase and can be used as context for further development or analysis by other LLMs.
