from typing import Callable, Dict, Optional, Tuple
import numpy as np
from scipy.integrate import solve_ivp
from ..domain.topology import Graph
from .assembler import SystemAssembler


class ScipyRunner:
    def __init__(
        self,
        graph: Graph,
        solver: str = "RK45",
        tol: float = 1e-8,
        max_iter: int = 80,
        relaxation: float = 1.0,
    ):
        self.graph = graph
        self.solver = solver
        self.tol = tol
        self.max_iter = max_iter
        self.relaxation = relaxation
        self.assembler = SystemAssembler(graph)
        self._build_input_map()

    def _build_input_map(self):
        self.input_sources = {}
        for src_b, src_p, dst_b, dst_p in self.graph.wiring:
            self.input_sources.setdefault((dst_b, dst_p), []).append((src_b, src_p))

    def _build_states_dict(self, x: np.ndarray):
        d = {}
        for name in self.assembler.block_names:
            a, b = self.assembler.offsets[name]
            d[name] = x[a:b].copy() if b > a else np.zeros(0)
        return d

    def _resolve_algebraic_loop(
        self,
        t,
        states: Dict[str, np.ndarray],
        external_inputs: Dict[Tuple[str, str], float],
    ):
        outputs = {}
        inputs_for_block = {name: {} for name in self.graph.blocks}
        for name, blk in self.graph.blocks.items():
            for port in blk.input_ports:
                inputs_for_block[name][port] = float(
                    external_inputs.get((name, port), 0.0)
                )
        for name, blk in self.graph.blocks.items():
            out = blk.output(t, states[name], inputs_for_block[name])
            for port, value in out.items():
                outputs[(name, port)] = float(value)
        for iteration in range(self.max_iter):
            max_change = 0.0
            for (dst_b, dst_p), sources in self.input_sources.items():
                if (dst_b, dst_p) in external_inputs:
                    inputs_for_block[dst_b][dst_p] = float(
                        external_inputs[(dst_b, dst_p)]
                    )
                    continue
                val = sum(outputs.get((src_b, src_p), 0.0) for src_b, src_p in sources)
                old = inputs_for_block[dst_b].get(dst_p, 0.0)
                inputs_for_block[dst_b][dst_p] = val
                max_change = max(max_change, abs(val - old))
            for name, blk in self.graph.blocks.items():
                out = blk.output(t, states[name], inputs_for_block[name])
                for port, value in out.items():
                    key = (name, port)
                    old = outputs.get(key, 0.0)
                    new_val = old + self.relaxation * (float(value) - old)
                    outputs[key] = new_val
                    max_change = max(max_change, abs(new_val - old))
            if max_change < self.tol:
                break
        else:
            raise RuntimeError("Algebraic loop did not converge")
        return outputs

    def _compute_derivatives(
        self, t: float, x: np.ndarray, external_inputs: Dict[Tuple[str, str], float]
    ) -> np.ndarray:
        states = self._build_states_dict(x)
        ports = self._resolve_algebraic_loop(t, states, external_inputs)
        xdot = np.zeros_like(x)

        for name in self.assembler.block_names:
            blk = self.graph.blocks[name]
            a, b = self.assembler.offsets[name]
            in_dict = {}
            for port in blk.input_ports:
                if (name, port) in external_inputs:
                    in_dict[port] = float(external_inputs[(name, port)])
                else:
                    val = 0.0
                    for src_b, src_p in self.input_sources.get((name, port), []):
                        val += ports.get((src_b, src_p), 0.0)
                    in_dict[port] = val
            dx = blk.derivative(t, states[name], in_dict)
            if b > a:
                xdot[a:b] = dx
        return xdot

    def simulate(
        self,
        t_span: Tuple[float, float],
        x0: Optional[np.ndarray] = None,
        external_input_func: Optional[
            Callable[[float], Dict[Tuple[str, str], float]]
        ] = None,
        dense_output: bool = False,
        **solve_kwargs,
    ):
        if x0 is None:
            x0 = self.assembler.set_initial_states()
        else:
            self.assembler.unpack_states(x0)

        def fun(t, x):
            ext_inputs = (
                external_input_func(t) if external_input_func is not None else {}
            )
            return self._compute_derivatives(t, x, ext_inputs)

        sol = solve_ivp(
            fun,
            t_span,
            x0,
            method=self.solver,
            dense_output=dense_output,
            atol=solve_kwargs.get("atol", 1e-8),
            rtol=solve_kwargs.get("rtol", 1e-6),
            **solve_kwargs,
        )
        return sol
