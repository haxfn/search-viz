"""Utils to create node locations and edges"""

from numpy import arange, argsort, column_stack, cumsum, hypot, repeat, searchsorted, sort
from numpy.random import default_rng
from numpy.typing import NDArray

from .._typing import NodeLocs
from ..constants import E_MIN_LEN
from .models import E_MODELS, E_REACH, N_MODELS


def create_node_locs(n: int, size: tuple, model: str, seed: int) -> NodeLocs:
    """
    Returns `n` points on a field of this size:
    [
      (5.0, 0.1)
      (2.1, 5.0)
          ...
      (3.1, 4.0)
    ]
    With the same seed and more of them, the first ones stay where they are
    """
    return N_MODELS[model](default_rng(seed), n) * size


def close_pairs(nodes: NodeLocs, reach: float) -> tuple:
    """
    Returns i, j and the distance, for every two nodes that are not further apart
    than `reach`. Each pair is there once
    """
    # From left to right, so that only the nodes in a narrow strip have to be compared
    order = argsort(nodes[:, 0])
    x = nodes[order, 0]
    n = len(nodes)
    ends = searchsorted(x, x + reach, side="right")
    counts = ends - arange(n) - 1               # how many there are in the strip after each one
    i = repeat(arange(n), counts)
    j = i + 1 + arange(len(i)) - repeat(cumsum(counts) - counts, counts)

    i, j = order[i], order[j]
    distance = hypot(*(nodes[i] - nodes[j]).T)
    close = distance <= reach
    return i[close], j[close], distance[close]


def create_edges(nodes: NodeLocs, model: str, max_len: float, seed: int) -> NDArray:
    """Returns the two nodes of each edge, the smaller number first"""
    i, j, distance = close_pairs(nodes, E_REACH[model] * max_len)
    confidence = E_MODELS[model](distance, E_MIN_LEN, max_len)

    # confidence number of times there will be an edge. A pair always tosses the
    # same number, so a small change of the settings is a small change of the graph
    luck = default_rng([seed, 1]).random(len(nodes))
    _toss = (luck[i] * luck[j] * 1e6) % 1
    is_edge = _toss < confidence
    return sort(column_stack((i[is_edge], j[is_edge])), axis=1)
