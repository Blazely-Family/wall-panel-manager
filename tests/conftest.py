"""Lets the tests import the pure nodes directly, without Home Assistant."""

import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).parents[1] / "custom_components" / "wall_panel_manager" / "nodes")
)
