import typing

import numpy as np
from numpy.typing import NDArray

NodeType = int                                              # the number of a node
NodeLocs = NDArray[np.float64]                              # one row (x, y) for each node
NodeList = typing.List[NodeType]
NodePair = typing.Tuple[NodeType, typing.Optional[NodeType]]    # a node, and the one it was reached from
