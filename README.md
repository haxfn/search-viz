# searchViz - A Beautiful and ⚡️ Fast Search Visualizer

### [Open it in the browser](https://haxfn.pages.dev/search-viz/)

[![A graph with a long winding path through it, from the start to the goal](web/preview.png)](https://haxfn.pages.dev/search-viz/)

## Introduction

Search methods are boring and fruitless until they are visualised. Depth first search feels like a random walker on a lonely island. Breadth first search is like a slow but steady fire burning through a dense forest. Don't believe me? See for yourselves! Also, feel free to try writing [your very own search methods](#your-own-search-method).

## Usage

```sh
pip install -r requirements.txt  # numpy and pygame-ce
python src/main.py
```

If you have `pygame` installed, uninstall it first. `pygame-ce` takes its place, and the two do not work next to each other.

The start is yellow, and the goal is red. Blue nodes have been looked at, and green ones are up next. When the goal is found, the path to it goes from the color of the start to the color of the goal.

Click or tap anywhere to move the goal. Drag the start to move it too. On the web everything is also in the menu, and the settings are remembered.

| Key | What it does |
|---|---|
| `S` | Search: depth first or breadth first. What was found stays, and the search goes on with the other method |
| `I` | Drawing: live, node after node, or instant, all of it at once and again after every change |
| `SPACE` | Pause |
| `R` | Search again, on the same graph |
| `N` | New graph |
| `↑` / `↓` | Faster / slower |
| `→` / `←` | More / fewer nodes |
| `+` / `-` | Longer / shorter edges |
| `P` | How the nodes are placed: gaussian or uniform |
| `E` | Which edges there are: threshold (all between two lengths), or exponential (by chance, and shorter ones are more likely) |
| `L` | Light or dark |
| `M` | Menu (web) |

What it starts with is in `src/searchViz/constants.py`.

## Your own search method

There is a list of open nodes, which were seen but not looked at yet. The search always looks at the one in front. All that a method decides is where the new ones go. This is all of depth first and breadth first search, in `src/searchViz/searchViz/Search.py`:

```python
def depthfirst(open, new):
    open.extendleft(reversed(new))      # in front of the others

def breadthfirst(open, new):
    open.extend(new)                    # behind the others

METHODS = {"dfs": depthfirst, "bfs": breadthfirst}
```

Both `open` and `new` have pairs in them: a node, and the one it was reached from. Write a function like these, add it to `METHODS`, and `S` will switch to it. For the menu on the web, it needs a button in `web/index.html` too.

New ways to place nodes or connect them work the same way, in `src/searchViz/graphViz/models.py`.

## Building for the web

```sh
./web/build.sh
python3 -m http.server --directory build-web/site
```

The page loads Python itself from [Pyodide](https://pyodide.org), about 10 MB, and then runs the same `src/searchViz` as the desktop.

`python3 -m unittest discover test` checks the graph and the searches against slow and simple versions of them.

| File | What is in it |
|---|---|
| `src/searchViz/graphViz/` | Placing the nodes, and connecting them |
| `src/searchViz/searchViz/` | The search methods |
| `src/searchViz/View.py` | How a graph and a search look |
| `src/searchViz/Game.py` | The window, input, and settings |
| `web/index.html` | The page and menu around it, on the web |

## What makes it fast

1. A step only draws what is new, on top of what is already there.
2. Each node knows its neighbours, so there is no table with every pair of nodes.
3. To find the edges, nodes are sorted from left to right, and each is only compared with those in a narrow strip next to it. This uses vectorized functions in numpy.

## Videos of the first version

https://github.com/gyanantaran/searchViz/assets/95016059/8a3eab8e-1456-48a5-a91c-750cf1e47f12

[A long walkthrough](https://youtu.be/BKF-PEgd1PA?t=393), and [a short one](https://youtu.be/kNGsOoWh9fM?t=2).

## Contributions

All contributions/suggestions are welcome!

creative commons License, copyright, gyanantaran aka vishalpaudel 2022.
