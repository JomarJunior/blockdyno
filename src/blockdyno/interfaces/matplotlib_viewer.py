import matplotlib.pyplot as plt
import numpy as np
from ..engine.assembler import SystemAssembler


def plot_time_series(
    times: np.ndarray, states: np.ndarray, assembler: SystemAssembler, blocks_to_plot
):
    """
    blocks_to_plot: list of (block_name, slice_key) where slice_key is derivable from assembler.offsets
    For example: [("plant", "y")]
    """
    fig, ax = plt.subplots()
    for (name,) in blocks_to_plot:
        a, b = assembler.offsets[name]
        y = states[:, a:b]
        if y.shape[1] == 1:
            ax.plot(times, y[:, 0], label=name)
        else:
            # multiple states: plot each with suffix
            for i in range(y.shape[1]):
                ax.plot(times, y[:, i], label=f"{name}[{i}]")
    ax.legend()
    ax.grid(True)
    return fig, ax


def plot_state_phase(
    states: np.ndarray,
    assembler: SystemAssembler,
    block_name: str,
    state_indices: tuple,
):
    """
    block_name: name of the block to plot
    state_indices: tuple of two indices within the block's state to plot against each other
    """
    a, b = assembler.offsets[block_name]
    y = states[:, a:b]
    x_index, y_index = state_indices
    fig, ax = plt.subplots()
    ax.plot(y[:, x_index], y[:, y_index], label=f"{block_name} Phase Plot")
    ax.set_xlabel(f"State {x_index}")
    ax.set_ylabel(f"State {y_index}")
    ax.legend()
    ax.grid(True)

    # Add the start point
    ax.plot(y[0, x_index], y[0, y_index], "go", label="Start Point")
    ax.legend()

    return fig, ax
