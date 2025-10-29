from typing import Dict, Tuple
import numpy as np
from ..domain.topology import Graph


class SystemAssembler:
    def __init__(self, graph: Graph):
        self.graph = graph
        self.block_names = list(graph.blocks.keys())
        self.offsets: Dict[str, Tuple[int, int]] = {}
        idx = 0
        for name in self.block_names:
            n = graph.blocks[name].n_state
            self.offsets[name] = (idx, idx + n)
            idx += n
        self.n_state_total = idx

    def pack_states(self) -> np.ndarray:
        x = np.zeros(self.n_state_total, dtype=float)
        for name in self.block_names:
            a, b = self.offsets[name]
            if b > a:
                x[a:b] = self.graph.blocks[name].state
        return x

    def unpack_states(self, x: np.ndarray):
        for name in self.block_names:
            a, b = self.offsets[name]
            if b > a:
                self.graph.blocks[name].state = x[a:b].copy()

    def set_initial_states(self):
        x0 = np.zeros(self.n_state_total, dtype=float)
        for name in self.block_names:
            block = self.graph.blocks[name]
            a, b = self.offsets[name]
            if b > a:
                x0[a:b] = block.initial_state()
                block.state = x0[a:b].copy()
        return x0
