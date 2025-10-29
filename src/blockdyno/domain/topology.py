from typing import Dict, List, Tuple
from .base import Block

Wiring = List[Tuple[str, str, str, str]]  # (src_block, src_port, dst_block, dst_port)


class Graph:
    def __init__(self):
        self.blocks: Dict[str, Block] = {}
        self.wiring: Wiring = []

    def add_block(self, name: str, block: Block):
        if name in self.blocks:
            raise KeyError(f"Block {name} already exists")
        self.blocks[name] = block

    def connect(self, src: Tuple[str, str], dst: Tuple[str, str]):
        src_block, src_port = src
        dst_block, dst_port = dst
        if src_block not in self.blocks or dst_block not in self.blocks:
            raise KeyError(f"Source or destination block missing")
        self.wiring.append((src_block, src_port, dst_block, dst_port))
