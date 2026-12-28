"""The models for nodes and edges

To add one, write a function like these and put it in N_MODELS or E_MODELS
"""

from numpy import exp, log
from numpy.random import Generator
from numpy.typing import NDArray

from .._typing import NodeLocs


# ---- nodes: `n` places on a field that goes from 0 to 1 in both directions


def nodes_uniform(random: Generator, n: int) -> NodeLocs:
    return random.uniform(0, 1, (n, 2))


def nodes_gaussian(random: Generator, n: int) -> NodeLocs:
    return random.normal(1 / 2, 1 / 5, (n, 2))


# ---- edges: the probability of one, from the distance between the two nodes


def edge_thresh(distance: NDArray, min_len: float, max_len: float) -> NDArray:
    return (min_len <= distance) & (distance <= max_len)


def edge_exp(distance: NDArray, min_len: float, max_len: float) -> NDArray:
    """Shorter ones are more likely. At `max_len` it is still 6%"""
    lam = -log(0.06) / max_len
    return exp(-lam * distance)


N_MODELS = {"gaussian": nodes_gaussian, "uniform": nodes_uniform}
E_MODELS = {"threshold": edge_thresh, "exponential": edge_exp}

# No edges are longer than this many `max_len`. For the exponential ones, less than 1 in 70000 would be
E_REACH = {"threshold": 1, "exponential": 4}
