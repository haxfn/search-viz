"""Utility functions used in `Search.py`"""

from typing import Dict, List, Optional, Set

from .._typing import NodeList, NodePair, NodeType


def RemoveSeen(nodeList: NodeList, seen: Set[NodeType]) -> NodeList:
    return [node for node in nodeList if node not in seen]


def MakePairs(nodeList: NodeList, parent: NodeType) -> List[NodePair]:
    return [(node, parent) for node in nodeList]


def ReconstructPath(nodePair: NodePair, closed: Dict[NodeType, Optional[NodeType]]) -> NodeList:
    """From the start to this node, by going back from each one to its parent"""
    node, parent = nodePair
    path = [node]
    while parent is not None:
        path.append(parent)
        parent = closed[parent]
    return path[::-1]
