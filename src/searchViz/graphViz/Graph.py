from math import sqrt

from numpy import arange, concatenate, lexsort, searchsorted

from .._typing import NodeList, NodeType
from ..constants import FIELD_AREA
from .graph_utils import create_edges, create_node_locs


class Graph:
    """Nodes on a field, and edges between some of those that are close to each other"""

    def __init__(self, shape: float, n: int, node_model: str, edge_model: str, max_len: float, seed: int):
        """
        shape: the width of the field, divided by its height
        seed: with the same one, and the same settings, it is the same graph
        """
        self.seed = seed
        self.size = (sqrt(FIELD_AREA * shape), sqrt(FIELD_AREA / shape))
        self.N_num = n
        self.N_locs = create_node_locs(n, self.size, node_model, seed)
        self.set_edges(edge_model, max_len)

    def set_edges(self, model: str, max_len: float) -> None:
        """New edges between the same nodes"""
        self.edges = create_edges(self.N_locs, model, max_len, self.seed)

        # The neighbours of all nodes in one list, and where the ones of each node begin
        both_ways = concatenate((self.edges, self.edges[:, ::-1]))
        both_ways = both_ways[lexsort((both_ways[:, 1], both_ways[:, 0]))]
        self._neighbours = both_ways[:, 1]
        self._begins = searchsorted(both_ways[:, 0], arange(self.N_num + 1)).tolist()

    def neighbours(self, node: NodeType) -> NodeList:
        """The nodes with an edge to this one, the smallest number first"""
        return self._neighbours[self._begins[node]:self._begins[node + 1]].tolist()

    def largest_part(self) -> NodeList:
        """The largest set of nodes that can all be reached from each other"""
        largest, seen = [], set()
        for first in range(self.N_num):
            if first in seen:
                continue
            seen.add(first)
            part = [first]
            for node in part:                   # it grows while going through it
                new = [other for other in self.neighbours(node) if other not in seen]
                seen.update(new)
                part += new
            if len(part) > len(largest):
                largest = part
        return largest
