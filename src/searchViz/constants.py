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
PATH_THICKNESS = 3
PATH_TIME = 0.8             # seconds, to go back from the goal to the start

# Colors (R G B)
THEME_DARK = {
    "bg": (7, 8, 11),
    "edge": (62, 63, 68),
    "node": (125, 125, 150),
    "walked": (232, 235, 241),
    "open": (0, 235, 235),
    "closed": (255, 60, 60),
    "path": (255, 138, 43),
    "start": (255, 255, 153),
    "goal": (255, 60, 60),
}
THEME_LIGHT = {
    "bg": (255, 255, 255),
    "edge": (208, 211, 218),
    "node": (150, 154, 168),
    "walked": (40, 44, 54),
    "open": (0, 150, 170),
    "closed": (214, 32, 32),
    "path": (226, 92, 4),
    "start": (240, 180, 0),
    "goal": (214, 32, 32),
}
