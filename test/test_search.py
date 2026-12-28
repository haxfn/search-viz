"""Checks the graph and the searches against slow and simple versions of them

    python3 -m unittest discover test
"""

import asyncio
import os
import sys
import unittest
from itertools import product
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"     # no window
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import numpy
import pygame

from searchViz.constants import E_MIN_LEN
from searchViz.Game import Game
from searchViz.graphViz.Graph import Graph
from searchViz.graphViz.graph_utils import close_pairs, create_edges
from searchViz.searchViz.Search import METHODS, Search


def first_version(graph, start, goal, method):
    """The search as it was at first, with a table of all pairs of nodes. Returns the order and the path"""
    table = numpy.zeros((graph.N_num, graph.N_num), bool)
    table[graph.edges[:, 0], graph.edges[:, 1]] = True

    open, closed = [(start, None)], []
    while len(open) > 0:
        nodePair = open[0]
        node = nodePair[0]
        if node == goal:
            path, parent = [node], nodePair[1]
            while parent is not None:
                path = [parent] + path
                parent = next(link for link in closed if link[0] == parent)[1]
            return [pair[0] for pair in closed[::-1]], path
        closed.insert(0, nodePair)
        children = [n for n in range(graph.N_num) if table[n, node] or table[node, n]]
        seen = {pair[0] for pair in open} | {pair[0] for pair in closed}
        new = [(n, node) for n in children if n not in seen]
        if method == "dfs":
            open[0:1] = new
        else:
            open[0:] = open[1:] + new
    return [pair[0] for pair in closed[::-1]], None


def make_graph(seed, n=300, node_model="gaussian", edge_model="threshold", max_len=60):
    return Graph(5 / 3, n, node_model, edge_model, max_len, seed)


def finish(search):
    while not search.finished:
        search.step()
    return search


class TestGraph(unittest.TestCase):

    def test_close_pairs(self):
        for seed, reach in product(range(3), (5, 40, 3000)):
            nodes = numpy.random.default_rng(seed).uniform(0, 1000, (150, 2))
            i, j, distance = close_pairs(nodes, reach)
            pairs = {(min(a, b), max(a, b)): d for a, b, d in zip(i.tolist(), j.tolist(), distance)}
            self.assertEqual(len(pairs), len(i))        # each one once
            for a in range(150):
                for b in range(a + 1, 150):
                    d = numpy.linalg.norm(nodes[a] - nodes[b])
                    self.assertEqual((a, b) in pairs, bool(d <= reach))
                    if d <= reach:
                        self.assertAlmostEqual(pairs[a, b], d)

    def test_threshold(self):
        graph = make_graph(1)
        edges = set(map(tuple, graph.edges.tolist()))
        for a in range(graph.N_num):
            for b in range(a + 1, graph.N_num):
                d = numpy.linalg.norm(graph.N_locs[a] - graph.N_locs[b])
                self.assertEqual((a, b) in edges, bool(E_MIN_LEN <= d <= 60))

    def test_exponential(self):
        # as many edges as there should be, at each distance
        nodes = numpy.random.default_rng(5).uniform(0, 300, (3000, 2))
        edges = create_edges(nodes, "exponential", 40, seed=5)
        lengths = numpy.hypot(*(nodes[edges[:, 0]] - nodes[edges[:, 1]]).T)
        _, _, distance = close_pairs(nodes, 80)
        for low in range(0, 80, 10):
            of = distance[(low <= distance) & (distance < low + 10)]
            expected = (0.06 ** (of / 40)).sum()
            found = ((low <= lengths) & (lengths < low + 10)).sum()
            self.assertLess(abs(found - expected), 5 * expected ** 0.5)

    def test_neighbours(self):
        graph = make_graph(2)
        both_ways = {(a, b) for a, b in graph.edges.tolist()} | {(b, a) for a, b in graph.edges.tolist()}
        for node in range(graph.N_num):
            self.assertEqual(graph.neighbours(node), sorted(b for a, b in both_ways if a == node))

    def test_small_changes_are_small(self):
        for node_model, edge_model in product(("gaussian", "uniform"), ("threshold", "exponential")):
            few = make_graph(3, 200, node_model, edge_model, 40)
            more = make_graph(3, 300, node_model, edge_model, 40)
            self.assertTrue((few.N_locs == more.N_locs[:200]).all())
            edges = set(map(tuple, few.edges.tolist()))
            self.assertEqual(edges, {(a, b) for a, b in more.edges.tolist() if b < 200})
            few.set_edges(edge_model, 50)
            self.assertLessEqual(edges, set(map(tuple, few.edges.tolist())))

    def test_largest_part(self):
        for seed in range(5):
            graph = make_graph(seed, max_len=35)
            part = list(range(graph.N_num))             # of each node, the smallest number in its part
            for _ in part:
                for a, b in graph.edges.tolist():
                    part[a] = part[b] = min(part[a], part[b])
            largest = graph.largest_part()
            self.assertEqual(len(largest), max(map(part.count, part)))
            self.assertEqual(len({part[node] for node in largest}), 1)
            self.assertEqual(len(set(largest)), len(largest))

    def test_no_edges(self):
        graph = make_graph(0, 2, max_len=14)
        self.assertEqual(len(graph.largest_part()), 1)
        self.assertIsNone(finish(Search(graph, 0, 1, "dfs")).path())


class TestSearch(unittest.TestCase):

    def test_same_as_the_first_version(self):
        found = 0
        for seed, method in product(range(12), METHODS):
            graph = make_graph(seed)
            start, goal = numpy.random.default_rng(seed).choice(300, 2, replace=False).tolist()
            search = finish(Search(graph, start, goal, method))
            order, path = first_version(graph, start, goal, method)
            self.assertEqual(list(search.closed), order)
            self.assertEqual(search.path(), path)
            found += path is not None
        self.assertGreater(found, 5)
        self.assertLess(found, 24)

    def test_breadth_first_is_shortest(self):
        for seed in range(5):
            graph = make_graph(seed)
            part = graph.largest_part()
            start, goal = part[0], part[-1]
            level, reached = 0, {start}
            while goal not in reached:
                reached |= {other for node in reached for other in graph.neighbours(node)}
                level += 1
            self.assertEqual(len(finish(Search(graph, start, goal, "bfs")).path()) - 1, level)

    def test_changes_on_the_way(self):
        graph = make_graph(4, max_len=60)
        part = graph.largest_part()
        search = Search(graph, part[0], part[-1], "dfs")
        for change in (lambda: search.set_method("bfs"), lambda: graph.set_edges("threshold", 80),
                       lambda: search.set_method("dfs"), lambda: graph.set_edges("exponential", 40)):
            for _ in range(10):
                if not search.finished:
                    search.step()
            before = dict(search.closed)
            change()
            self.assertEqual(before, search.closed)
        finish(search)
        self.assertEqual(search.seen, set(search.closed) | {node for node, _ in search.open})
        self.assertEqual(len(search.seen), len(search.closed) + len(search.open))
        for node, parent in search.closed.items():
            self.assertTrue(parent is None or parent in search.closed)

    def test_the_goal_moves(self):
        for method in METHODS:
            graph = make_graph(6)
            part = graph.largest_part()
            search = finish(Search(graph, part[0], part[len(part) // 2], method))
            search.goal = next(iter(search.closed))         # already there
            self.assertEqual(search.path(), [part[0]])
            for goal in part[1:]:
                search.goal = goal
                if goal not in search.closed:
                    finish(search)
                    self.assertEqual(list(search.closed), first_version(graph, part[0], goal, method)[0])
                    break
            else:
                self.fail("everything was looked at")


class TestGame(unittest.TestCase):

    def play(self, game, seconds):
        for _ in range(round(seconds * 60)):
            game.handle_events()
            game.update(1 / 60)
            game.draw()

    def test_live_is_instant(self):
        for method in METHODS:
            live, instant = Game(600, 400), Game(600, 400)
            for game in (live, instant):
                game.seed = 8
                game.set_method(method)
                game.new_graph()
                game.set_speed(1000)
            instant.set_instant(True)
            self.play(live, 4)
            self.assertEqual(live.results, instant.results)
            self.assertEqual(live.path, instant.path)
            self.assertEqual(live.state, "found")           # it chooses a goal that can be reached

    def test_speed(self):
        game = Game(600, 400)
        game.set_speed(100)
        self.play(game, 0.5)
        self.assertIn(len(game.search.closed), (49, 50, 51))
        game.set_paused(True)
        self.play(game, 0.5)
        self.assertIn(len(game.search.closed), (49, 50, 51))

    def test_steps_look_like_all_at_once(self):
        # only where edges cross over a node, it matters which was drawn first
        game = Game(900, 600)
        game.seed = 3
        game.new_graph()
        game.set_speed(1000)
        self.play(game, 0.5)
        steps = pygame.surfarray.array3d(game.layer).astype(int)
        game.set_light(False)
        game.draw()
        at_once = pygame.surfarray.array3d(game.layer).astype(int)
        game.view.draw_graph(game.layer, game.graph)
        nothing = pygame.surfarray.array3d(game.layer).astype(int)
        changed = (at_once != nothing).any(axis=2).sum()
        different = (abs(steps - at_once) > 60).any(axis=2).sum()
        self.assertGreater(changed, 3000)
        self.assertLess(different, changed * 0.03)

    def test_resize(self):
        game = Game(900, 600)
        self.play(game, 0.3)
        graph, closed = game.graph, dict(game.search.closed)
        game.set_size(1000, 600)                            # the same graph, and the search goes on
        self.assertIs(game.graph, graph)
        self.assertEqual(game.search.closed, closed)
        game.set_size(400, 800)                             # it would be far too narrow
        self.assertIsNot(game.graph, graph)
        self.play(game, 0.1)

    def test_mouse(self):
        game = Game(900, 600)
        game.new_graph()
        x, y = game.view.points[game.start]                 # even before the next frame
        game.press(x, y)
        self.assertEqual(game.held, "start")
        game.drag(450, 300)
        game.release()
        self.assertEqual(game.start, game.view.nearest(450, 300))
        self.assertEqual(len(game.search.closed), 0)
        self.play(game, 0.5)
        closed = len(game.search.closed)
        game.press(5, 5)
        self.assertEqual(game.held, "goal")
        self.assertEqual(game.goal, game.view.nearest(5, 5))
        self.assertEqual(len(game.search.closed), closed)   # what was found stays
        game.release()
        self.play(game, 0.1)

    def test_everything_with_keys(self):
        game = Game(700, 500)
        keys = [pygame.K_s, pygame.K_i, pygame.K_r, pygame.K_n, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT,
                pygame.K_EQUALS, pygame.K_MINUS, pygame.K_p, pygame.K_e, pygame.K_l, pygame.K_SPACE]
        frames = 0

        async def next_frame():
            nonlocal frames
            random = numpy.random.default_rng(frames)
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=keys[random.integers(len(keys))]))
            if frames % 7 == 0:
                pos = random.integers(0, (700, 500)).tolist()
                pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
            if frames % 7 == 3:
                pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, pos=random.integers(0, (700, 500)).tolist()))
            if frames % 7 == 5:
                pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(0, 0)))
            frames += 1
            if frames == 300:
                pygame.event.post(pygame.event.Event(pygame.QUIT))

        asyncio.run(game.run(next_frame))
        self.assertEqual(frames, 301)


if __name__ == "__main__":
    unittest.main()
