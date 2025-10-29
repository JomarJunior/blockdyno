from .base import Block
import numpy as np
from typing import Callable, Dict


class Constant(Block):
    input_ports = ()
    output_ports = ("out",)
    n_state = 0

    def __init__(self, value: float):
        super().__init__()
        self.value = float(value)

    def initial_state(self) -> np.ndarray:
        return np.zeros(0)

    def derivative(
        self, t: float, state: np.ndarray, inputs: Dict[str, float]
    ) -> np.ndarray:
        return np.zeros(0)

    def output(
        self, t: float, state: np.ndarray, inputs: Dict[str, float]
    ) -> Dict[str, float]:
        return {"out": float(self.value)}


class Adder(Block):
    input_ports = ("a", "b")
    output_ports = ("out",)
    n_state = 0

    def derivative(
        self, t: float, state: np.ndarray, inputs: Dict[str, float]
    ) -> np.ndarray:
        return np.zeros(0)

    def output(
        self, t: float, state: np.ndarray, inputs: Dict[str, float]
    ) -> Dict[str, float]:
        return {"out": float(inputs.get("a", 0.0) + inputs.get("b", 0.0))}


class FirstOrderPlant(Block):
    input_ports = ("u",)
    output_ports = ("y",)
    n_state = 1  # One state variable

    def __init__(
        self,
        a: float,
        b: float,
        x0: float = 0.0,
    ):
        super().__init__()
        self.a = float(a)
        self.b = float(b)
        self.x0 = float(x0)
        self.state = np.array([self.x0], dtype=float)

    def initial_state(self) -> np.ndarray:
        return self.state.copy()

    def derivative(
        self,
        t: float,
        state: np.ndarray,
        inputs: Dict[str, float],
    ) -> np.ndarray:
        x = state[0]
        u = inputs.get("u", 0.0)
        dxdt = -self.a * x + self.b * u
        return np.array([dxdt], dtype=float)

    def output(
        self,
        t: float,
        state: np.ndarray,
        inputs: Dict[str, float],
    ) -> Dict[str, float]:
        x = state[0]
        return {"y": float(x)}


class PIDController(Block):
    input_ports = ("e", "de")
    output_ports = ("u",)
    n_state = 1

    def __init__(
        self,
        kp: float,
        ki: float,
        kd: float,
        initial_integral: float = 0.0,
    ):
        super().__init__()
        self.kp = float(kp)
        self.ki = float(ki)
        self.kd = float(kd)
        self.initial_integral = float(initial_integral)
        self.state = np.array([self.initial_integral], dtype=float)

    def initial_state(self) -> np.ndarray:
        return self.state.copy()

    def derivative(
        self,
        t: float,
        state: np.ndarray,
        inputs: Dict[str, float],
    ) -> np.ndarray:
        e = inputs.get("e", 0.0)
        return np.array([e], dtype=float)

    def output(
        self,
        t: float,
        state: np.ndarray,
        inputs: Dict[str, float],
    ) -> Dict[str, float]:
        integral = state[0]
        e = inputs.get("e", 0.0)
        de = inputs.get("de", 0.0)
        u = self._pid_output(e, de, integral)
        return {"u": float(u)}

    def _pid_output(self, e: float, de: float, integral: float) -> float:
        return self.kp * e + self.ki * integral + self.kd * de


class SecondOrderPlant(Block):
    """
    x = [y, ydot]
    x1` = x2
    x2` = -f(ydot, y) + b * v
    outputs = 'y', 'ydot'
    input = 'v'
    """

    input_ports = ("v",)
    output_ports = ("y", "ydot")
    n_state = 2  # Two state variables

    def __init__(
        self,
        b: float,
        f: Callable[[float, float], float],
        y0: float = 0.0,
        ydot0: float = 0.0,
    ):
        super().__init__()
        self.b = float(b)
        self.f = f
        self.state = np.array([y0, ydot0], dtype=float)

    def initial_state(self) -> np.ndarray:
        return self.state.copy()

    def derivative(
        self,
        t: float,
        state: np.ndarray,
        inputs: Dict[str, float],
    ) -> np.ndarray:
        y = state[0]
        ydot = state[1]
        v = inputs.get("v", 0.0)
        dydotdt = -self.f(ydot, y) + self.b * v
        return np.array([ydot, dydotdt], dtype=float)

    def output(
        self,
        t: float,
        state: np.ndarray,
        inputs: Dict[str, float],
    ) -> Dict[str, float]:
        y = state[0]
        ydot = state[1]
        return {"y": float(y), "ydot": float(ydot)}


class FeedbackLinearizationController(Block):
    input_ports = ("y", "ydot", "r")
    output_ports = ("v",)
    n_state = 0

    def __init__(
        self,
        b: float,
        f: Callable[[float, float], float],
        k1: float,
        k2: float,
    ):
        super().__init__()
        self.b = float(b)
        self.f = f
        self.k1 = float(k1)
        self.k2 = float(k2)

    def derivative(
        self,
        t: float,
        state: np.ndarray,
        inputs: Dict[str, float],
    ) -> np.ndarray:
        return np.zeros(0)

    def output(
        self,
        t: float,
        state: np.ndarray,
        inputs: Dict[str, float],
    ) -> Dict[str, float]:
        y = inputs.get("y", 0.0)
        ydot = inputs.get("ydot", 0.0)
        r = inputs.get("r", 0.0)
        ydd_desired = -self.k1 * (y - r) - self.k2 * ydot
        v = (ydd_desired + self.f(ydot, y)) / self.b
        return {"v": float(v)}


# Create a simple integrator block
class Integrator(Block):
    input_ports = ("in",)
    output_ports = ("out",)
    n_state = 1  # One state variable

    def initial_state(self) -> np.ndarray:
        return np.array([0.0])

    def derivative(
        self, t: float, state: np.ndarray, inputs: Dict[str, float]
    ) -> np.ndarray:
        return np.array([inputs["in"]])

    def output(
        self, t: float, state: np.ndarray, inputs: Dict[str, float]
    ) -> Dict[str, float]:
        return {"out": float(state[0])}
