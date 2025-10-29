from abc import ABC, abstractmethod
from typing import Dict, Sequence
import numpy as np


class Block(ABC):
    """
    Base block interface.
    - input_ports/output_ports : port names
    - n_state: number of local states
    - state: numpy array with length n_state (instance-level)
    """

    input_ports: Sequence[str] = ()
    output_ports: Sequence[str] = ()
    n_state: int = 0

    def __init__(self):
        self.state = np.zeros(self.n_state, dtype=float)

    def initial_state(self) -> np.ndarray:
        return np.zeros(self.n_state, dtype=float)

    @abstractmethod
    def derivative(
        self, t: float, state: np.ndarray, inputs: Dict[str, float]
    ) -> np.ndarray:
        """Return dx/dt local state derivative (length n_state)"""

    @abstractmethod
    def output(
        self, t: float, state: np.ndarray, inputs: Dict[str, float]
    ) -> Dict[str, float]:
        """Return outputs as dict port->value"""
