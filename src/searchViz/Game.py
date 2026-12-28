"""The window, and everything that happens in it"""

import asyncio
import json
import sys
import time

import pygame as pg
from numpy import argsort, hypot
from numpy.random import default_rng

from .constants import (
    E_MAX_LEN,
    E_MAX_LEN_RANGE,
    E_MODEL,
    FRAME_RATE,
    MAX_NODES,
    MAX_SPEED,
    NODE_MODEL,
    NUM_NODES,
    PATH_TIME,
    SCR_SIZE,
    SEARCH_METHOD,
    SPEED,
)
from .graphViz.Graph import Graph
from .graphViz.models import E_MODELS, N_MODELS
from .searchViz.Search import METHODS, Search
from .View import View

ON_THE_WEB = sys.platform == "emscripten"


class Game:
    """A graph, a search on it, and the settings for both

    There are two ways to show a search:
    - live, one node after the other
    - instant, all of it at once, and again whenever anything changes
    """

    def __init__(self, width: int = SCR_SIZE[0], height: int = SCR_SIZE[1], pixel_ratio: float = 1):
        pg.init()
        pg.display.set_caption("Search Viz")
        self.running = True

        # Settings
        self.method = SEARCH_METHOD
        self.speed = SPEED
        self.instant = False
        self.paused = False
        self.light = False
        self.num_nodes = NUM_NODES
        self.node_model = NODE_MODEL
        self.edge_model = E_MODEL
        self.edge_len = E_MAX_LEN

        self.seed = int(default_rng().integers(1 << 30))
        self.graph = None
        self.held = None                # "start" or "goal", while it is being moved
        self.results = {}               # of the methods that were used on this graph, to compare them
        self.set_size(width, height, pixel_ratio)

    # ------------------------------------------------------------------------
    # Settings, these are also what the menu of the web version calls
    # ------------------------------------------------------------------------

    def set_size(self, width: int, height: int, pixel_ratio: float = 1) -> None:
        """The size of the window, in pixels"""
        # on the web, the page says when there is a new size
        self.screen = pg.display.set_mode((width, height), 0 if ON_THE_WEB else pg.RESIZABLE)
        self.layer = pg.Surface((width, height))    # the graph and the search, without the path
        self.pixel_ratio = pixel_ratio

        # The same graph is stretched to the new size, unless that would change how it looks
        shape = width / height
        if self.graph is None or not 2 / 3 < shape / (self.graph.size[0] / self.graph.size[1]) < 3 / 2:
            self._new_graph(shape)
        else:
            self._redraw(new_view=True)

    def set_method(self, method: str) -> None:
        """Live, what was found stays, and the next steps follow the new method"""
        self.method = method
        if self.instant or self.search.finished:
            self._start()
        else:
            self.search.set_method(method)

    def set_edges(self, model: str, max_len: float) -> None:
        """Live, the same as for the method"""
        self.edge_model, self.edge_len = model, _limit(max_len, *E_MAX_LEN_RANGE)
        finished = self.search.finished
        self.graph.set_edges(self.edge_model, self.edge_len)
        self.search.mixed = self.search.mixed or len(self.search.closed) > 0
        self.results = {}
        if self.instant or finished:
            self._start()
        else:
            self._redraw()

    def set_nodes(self, model: str, num_nodes: int) -> None:
        """The first ones stay where they are if there are more of them, but it is another graph"""
        self.node_model, self.num_nodes = model, _limit(num_nodes, 2, MAX_NODES)
        self._new_graph()

    def set_instant(self, instant: bool) -> None:
        self.instant = instant
        self._start()

    def set_speed(self, speed: float) -> None:
        self.speed = _limit(speed, 1, MAX_SPEED)

    def set_paused(self, paused: bool) -> None:
        self.paused = paused

    def set_light(self, light: bool) -> None:
        self.light = light
        self._redraw(new_view=True)

    def restart(self) -> None:
        """The same graph, from the start again"""
        self._start()

    def new_graph(self) -> None:
        self.seed += 1
        self._new_graph()

    # ------------------------------------------------------------------------
    # The graph and the search
    # ------------------------------------------------------------------------

    def _new_graph(self, shape: float = None) -> None:
        shape = shape or self.graph.size[0] / self.graph.size[1]
        self.graph = Graph(shape, self.num_nodes, self.node_model, self.edge_model, self.edge_len, self.seed)

        # Two nodes that can be reached from each other, unless the graph is all in pieces.
        # The goal is in the half that is further away
        random = default_rng([self.seed, 2])
        part = self.graph.largest_part()
        if len(part) < self.num_nodes / 5:
            part = list(range(self.num_nodes))
        self.start = part[random.integers(len(part))]
        distance = hypot(*(self.graph.N_locs[part] - self.graph.N_locs[self.start]).T)
        self.goal = part[argsort(distance)[random.integers(len(part) // 2, len(part))]]
        self.results = {}
        self._view = None
        self._start()

    def _start(self) -> None:
        """Searches from the start again"""
        self.search = Search(self.graph, self.start, self.goal, self.method)
        self.due = 0.0                  # nodes that should have been looked at by now
        if self.instant:
            while not self.search.finished:
                self.search.step()
            self._note_result()
        self._redraw()

    def _note_result(self) -> None:
        if not self.search.mixed:
            path = self.search.path()
            self.results[self.method] = (len(self.search.closed), len(path) - 1 if path else None)

    def _redraw(self, new_view: bool = False) -> None:
        """Everything has to be drawn again"""
        if new_view:
            self._view = None
        self.stale = True
        self._look_for_path()

    def _look_for_path(self) -> None:
        path = self.search.path()
        if path is None or path != getattr(self, "path", None):
            self.path_shown = 0.0       # how much of it, from 0 to 1
        self.path = path
        if self.instant or self.held:
            self.path_shown = 1.0
        self.fresh = True               # something on the screen has not been shown yet

    @property
    def view(self) -> View:
        """Made when it is needed, because a click can come before the next frame"""
        if self._view is None:
            self._view = View(self.screen.get_size(), self.graph, self.pixel_ratio, self.light)
        return self._view

    @property
    def state(self) -> str:
        """One of "searching", "found" and "cut off", if there is no way to the goal"""
        if self.search.found:
            return "found"
        return "cut off" if self.search.finished else "searching"

    def report(self) -> str:
        """For the page around it on the web. A result is how many nodes were looked at, and how many edges the path has"""
        return json.dumps({"state": self.state, "nodes": len(self.search.closed), "results": self.results})

    def update(self, dt: float) -> None:
        """Takes the steps for the time that has passed, in seconds"""
        if self.path and self.path_shown < 1:
            self.path_shown = min(1.0, self.path_shown + dt / PATH_TIME)
            self.fresh = True
        if self.paused or self.held == "start" or self.search.finished:
            return

        self.due += dt * self.speed
        while self.due >= 1 and not self.search.finished:
            self.due -= 1
            step = self.search.step()
            if not self.stale:
                self.view.draw_step(self.layer, *step)
            self.fresh = True
        if self.search.finished:
            self._note_result()
            self._look_for_path()

    # ------------------------------------------------------------------------
    # The mouse, or a finger
    # ------------------------------------------------------------------------

    def press(self, x: int, y: int) -> None:
        """Takes the start if it is there, and otherwise the goal, from wherever it is"""
        to_start = self.view.distance(self.start, x, y)
        near = to_start < 24 * self.pixel_ratio and to_start < self.view.distance(self.goal, x, y)
        self.held = "start" if near else "goal"
        self.drag(x, y)

    def drag(self, x: int, y: int) -> None:
        if self.held is None:
            return
        node = self.view.nearest(x, y)
        if node in (self.start, self.goal):
            return
        self.results = {}
        if self.held == "start":
            self.start = node
            self._start()
            return
        self.goal = node
        if self.instant:
            self._start()
        else:
            # it does not change what was found, only when the search is over
            self.search.goal = node
            self._look_for_path()

    def release(self) -> None:
        self.held = None

    # ------------------------------------------------------------------------
    # Draw
    # ------------------------------------------------------------------------

    def draw(self) -> bool:
        """Draws what is new on the screen, and returns if there was anything"""
        if self.stale:
            self.view.draw_graph(self.layer, self.graph)
            self.view.draw_search(self.layer, self.search)
            self.stale = False
            self.fresh = True
        if not self.fresh:
            return False

        self.screen.blit(self.layer, (0, 0))
        if self.path:
            # it is found by going back from the goal, so that is also how it appears
            shown = max(1, round(self.path_shown * len(self.path)))
            self.view.draw_path(self.screen, self.path[-shown:])
        self.view.draw_end(self.screen, self.start, "start")
        self.view.draw_end(self.screen, self.goal, "goal")
        pg.display.flip()
        self.fresh = False
        return True

    # ------------------------------------------------------------------------
    # Run
    # ------------------------------------------------------------------------

    def handle_events(self) -> None:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.running = False
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                self.press(*event.pos)
            elif event.type == pg.MOUSEMOTION:
                self.drag(*event.pos)
            elif event.type == pg.MOUSEBUTTONUP and event.button == 1:
                self.release()
            elif event.type == pg.VIDEORESIZE and not ON_THE_WEB:
                self.set_size(event.w, event.h)
            elif event.type == pg.KEYDOWN and not ON_THE_WEB:
                self.handle_key(event.key)

    def handle_key(self, key: int) -> None:
        """On the web, the page around the canvas has the same keys"""
        actions = {
            pg.K_SPACE: lambda: self.set_paused(not self.paused),
            pg.K_s: lambda: self.set_method(_next(METHODS, self.method)),
            pg.K_i: lambda: self.set_instant(not self.instant),
            pg.K_r: self.restart,
            pg.K_n: self.new_graph,
            pg.K_UP: lambda: self.set_speed(self.speed * 1.25),
            pg.K_DOWN: lambda: self.set_speed(self.speed / 1.25),
            pg.K_RIGHT: lambda: self.set_nodes(self.node_model, self.num_nodes + 100),
            pg.K_LEFT: lambda: self.set_nodes(self.node_model, self.num_nodes - 100),
            pg.K_EQUALS: lambda: self.set_edges(self.edge_model, self.edge_len + 1),
            pg.K_MINUS: lambda: self.set_edges(self.edge_model, self.edge_len - 1),
            pg.K_p: lambda: self.set_nodes(_next(N_MODELS, self.node_model), self.num_nodes),
            pg.K_e: lambda: self.set_edges(_next(E_MODELS, self.edge_model), self.edge_len),
            pg.K_l: lambda: self.set_light(not self.light),
        }
        if key in actions:
            actions[key]()

    async def run(self, next_frame=None) -> None:
        """
        next_frame: has to be awaited between two frames. On the web, the browser decides how long that is
        """
        clock = pg.time.Clock()
        pg.key.set_repeat(300, 40)
        last = time.perf_counter()
        while self.running:
            self.handle_events()
            now = time.perf_counter()
            self.update(min(now - last, 0.1))       # it does not jump ahead after a break
            last = now
            self.draw()

            if next_frame is not None:
                await next_frame()
            else:
                path = f", a path of {len(self.path) - 1}" if self.path else ""
                pg.display.set_caption(
                    f"searchViz, {self.method.upper()}: {len(self.search.closed)} nodes{path}, {self.state}"
                )
                clock.tick(FRAME_RATE)
                await asyncio.sleep(0)
        pg.quit()


def _limit(value, low, high):
    return max(low, min(value, high))


def _next(names, name: str) -> str:
    names = list(names)
    return names[(names.index(name) + 1) % len(names)]
