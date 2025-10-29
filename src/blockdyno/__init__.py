"""
BlockDyno - A Python package for simulating non-linear continuous time systems through block diagram modeling.
"""

from .domain.base import Block
from .domain.blocks import Constant, Adder
from .domain.topology import Graph
from .engine.assembler import SystemAssembler

__version__ = "0.1.0"
