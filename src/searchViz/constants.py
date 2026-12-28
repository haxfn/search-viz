"""Defaults and colors"""

FRAME_RATE = 60
SCR_SIZE = (1500, 900)

# What it starts with. The menu of the web version changes these too, see web/index.html
SEARCH_METHOD = "dfs"       # one of METHODS in searchViz/Search.py
SPEED = 100                 # nodes looked at in a second
MAX_SPEED = 1000

# Graph configuration
NUM_NODES = 3000
MAX_NODES = 5000
NODE_MODEL = "gaussian"     # one of N_MODELS in graphViz/models.py
E_MODEL = "threshold"       # one of E_MODELS in graphViz/models.py
E_MIN_LEN = 13
E_MAX_LEN = 20
E_MAX_LEN_RANGE = (14, 36)  # what can be chosen for it

# The lengths above are for a field of this area. On a screen of another size all of it is scaled
FIELD_AREA = SCR_SIZE[0] * SCR_SIZE[1]

# How large things are drawn, on that field
NODE_RADIUS = 1.4
OPEN_RADIUS = 1.9
CLOSED_RADIUS = 1.9
END_RADIUS = 5
E_THICKNESS = 1
PATH_THICKNESS = 4
PATH_TIME = 0.8             # seconds, to go back from the goal to the start

# Colors (R G B). The graph is grey, the search is cool, and what it is about is warm: the path
# goes from the color of the start, through "path", to the color of the goal
THEME_DARK = {
    "bg": (7, 8, 11),
    "edge": (48, 51, 61),
    "node": (104, 109, 128),
    "walked": (74, 108, 190),
    "closed": (91, 141, 255),
    "open": (63, 224, 184),
    "start": (255, 212, 71),
    "path": (255, 147, 64),
    "goal": (255, 74, 94),
}
THEME_LIGHT = {
    "bg": (255, 255, 255),
    "edge": (214, 217, 224),
    "node": (164, 168, 181),
    "walked": (126, 155, 226),
    "closed": (47, 98, 217),
    "open": (0, 165, 131),
    "start": (196, 134, 0),
    "path": (224, 101, 26),
    "goal": (212, 31, 69),
}
