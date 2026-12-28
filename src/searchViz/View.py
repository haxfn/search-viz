"""How a graph and a search look on the screen"""

from math import ceil, sqrt

import pygame as pg
from numpy import argmin, hypot, rint

from ._typing import NodeList, NodeType
from .constants import (
    CLOSED_RADIUS,
    E_THICKNESS,
    END_RADIUS,
    NODE_RADIUS,
    OPEN_RADIUS,
    PATH_THICKNESS,
    THEME_DARK,
    THEME_LIGHT,
)


class View:
    """Puts the field of a graph on a screen of some size

    Everything that a search leaves behind is only drawn once, on top of the graph. So a step costs
    the same with 100 nodes as with 5000.
    """

    def __init__(self, size: tuple, graph, pixel_ratio: float = 1, light: bool = False):
        """pixel_ratio: how many pixels wide a thin line has to be, 2 on many phones and laptops"""
        self.colors = THEME_LIGHT if light else THEME_DARK
        self.pixel_ratio = pixel_ratio
        self.scale = sqrt(size[0] * size[1] / (graph.size[0] * graph.size[1]))
        self.locs = graph.N_locs * size / graph.size
        self.points = self.locs.tolist()

        # each kind of node is drawn once, and then copied to all of its places
        self.dots = {
            "node": self._dot(NODE_RADIUS, self.colors["node"]),
            "open": self._dot(OPEN_RADIUS, self.colors["open"]),
            "closed": self._dot(CLOSED_RADIUS, self.colors["closed"]),
        }
        self.corners = {
            kind: rint(self.locs - dot.get_width() / 2).astype(int).tolist()
            for kind, dot in self.dots.items()
        }

    def _length(self, length: float) -> float:
        """From the field to the screen, but never too thin to see"""
        return max(length * self.scale, 0.8 * length * self.pixel_ratio)

    def _dot(self, radius: float, color: tuple) -> pg.Surface:
        # these are only a few pixels wide, and only round if they are drawn larger first
        size = 2 * ceil(self._length(radius)) + 1
        large = pg.Surface((8 * size, 8 * size), pg.SRCALPHA)
        large.fill((*color, 0))
        pg.draw.circle(large, color, (4 * size, 4 * size), 8 * self._length(radius))
        return pg.transform.smoothscale(large, (size, size))

    def _draw_dots(self, surf: pg.Surface, kind: str, nodes) -> None:
        dot, corners = self.dots[kind], self.corners[kind]
        surf.fblits([(dot, corners[node]) for node in nodes])

    def _draw_edges(self, surf: pg.Surface, color: tuple, edges, thickness: float = E_THICKNESS) -> None:
        points, width, aaline = self.points, max(1, round(self._length(thickness))), pg.draw.aaline
        for i, j in edges:
            aaline(surf, color, points[i], points[j], width)

    def draw_graph(self, surf: pg.Surface, graph) -> None:
        surf.fill(self.colors["bg"])
        self._draw_edges(surf, self.colors["edge"], graph.edges.tolist())
        self._draw_dots(surf, "node", range(graph.N_num))

    def draw_step(self, surf: pg.Surface, node: NodeType, new: NodeList) -> None:
        """What `Search.step` returned"""
        self._draw_edges(surf, self.colors["walked"], [(node, child) for child in new])
        self._draw_dots(surf, "open", new)
        self._draw_dots(surf, "closed", [node])

    def draw_search(self, surf: pg.Surface, search) -> None:
        """All of the steps up to now"""
        pairs = [*search.closed.items(), *search.open]
        self._draw_edges(surf, self.colors["walked"], [pair for pair in pairs if pair[1] is not None])
        self._draw_dots(surf, "open", [node for node, _ in search.open])
        self._draw_dots(surf, "closed", search.closed)

    def _path_color(self, along: float) -> pg.Color:
        """From the start at 0 to the goal at 1, so that a tangled path still shows where it goes"""
        start, middle, goal = (pg.Color(self.colors[name]) for name in ("start", "path", "goal"))
        return start.lerp(middle, 2 * along) if along < 0.5 else middle.lerp(goal, 2 * along - 1)

    def draw_path(self, surf: pg.Surface, path: NodeList, shown: float = 1) -> None:
        """shown: how much of it, from 0 to 1. It is found by going back from the goal, so that is how it appears"""
        last = len(path) - 1
        for i in range(last, last - round(shown * last), -1):
            color = self._path_color(i / last)
            self._draw_edges(surf, color, [(path[i - 1], path[i])], PATH_THICKNESS)
            for node in path[i - 1:i + 1]:      # round corners
                pg.draw.aacircle(surf, color, self.points[node], self._length(PATH_THICKNESS) / 2)

    def draw_end(self, surf: pg.Surface, node: NodeType, name: str) -> None:
        """The start or the goal, with a gap around it so that it stands out"""
        radius = self._length(END_RADIUS)
        pg.draw.aacircle(surf, self.colors["bg"], self.points[node], 1.9 * radius)
        pg.draw.aacircle(surf, self.colors[name], self.points[node], 1.6 * radius, max(1, round(radius / 3)))
        pg.draw.aacircle(surf, self.colors[name], self.points[node], 0.8 * radius)

    def nearest(self, x: float, y: float) -> NodeType:
        """The node closest to a place on the screen"""
        return int(argmin(hypot(*(self.locs - (x, y)).T)))

    def distance(self, node: NodeType, x: float, y: float) -> float:
        return hypot(*(self.locs[node] - (x, y)))
