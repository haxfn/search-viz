"""The search methods, and what they have in common

There is a list of nodes that are open: seen, but not looked at yet. The search always looks at
the one in front. So all that a method decides is where the new ones go.

To write your own, add a function like these two and put it in METHODS
"""

from collections import deque
from typing import List, Optional, Tuple

from .._typing import NodeList, NodePair, NodeType
from ..graphViz.Graph import Graph
from .search_utils import MakePairs, ReconstructPath, RemoveSeen


def depthfirst(open: deque, new: List[NodePair]) -> None:
    """In front of the others, so it goes on from the node it has just found"""
    open.extendleft(reversed(new))


def breadthfirst(open: deque, new: List[NodePair]) -> None:
    """Behind the others, so it finishes everything that is close first"""
    open.extend(new)


METHODS = {"dfs": depthfirst, "bfs": breadthfirst}


class Search:
    """One search from a start to a goal

    The method, the goal and even the edges can change on the way. What was found stays, and the
    next steps follow the new ones.
    """

    def __init__(self, graph: Graph, start: NodeType, goal: NodeType, method: str):
        self.graph = graph
        self.start = start
        self.goal = goal
        self.method = method
        self.mixed = False                      # if the method or the edges changed on the way

        self.open = deque([(start, None)])
        self.closed = {}                        # each node that was looked at, and its parent
        self.seen = {start}                     # both of the above

    def MoveGen(self, state: NodeType) -> NodeList:
        """Takes a state and returns a list of neighbors"""
        return self.graph.neighbours(state)

    def GoalTest(self, state: NodeType) -> bool:
        return state == self.goal

    def set_method(self, method: str) -> None:
        self.mixed = self.mixed or (method != self.method and len(self.closed) > 0)
        self.method = method

    @property
    def found(self) -> bool:
        # it can also have been there before, if the goal was somewhere else at that time
        return self.goal in self.closed or (len(self.open) > 0 and self.GoalTest(self.open[0][0]))

    @property
    def finished(self) -> bool:
        return len(self.open) == 0 or self.found

    def step(self) -> Tuple[NodeType, NodeList]:
        """Looks at one node, and returns it with the new ones that it leads to"""
        node, parent = self.open.popleft()
        self.closed[node] = parent

        noLoops = RemoveSeen(self.MoveGen(node), self.seen)
        self.seen.update(noLoops)
        METHODS[self.method](self.open, MakePairs(noLoops, node))
        return node, noLoops

    def path(self) -> Optional[NodeList]:
        """From the start to the goal, once it is found"""
        if not self.found:
            return None
        if self.goal in self.closed:
            return ReconstructPath((self.goal, self.closed[self.goal]), self.closed)
        return ReconstructPath(self.open[0], self.closed)
