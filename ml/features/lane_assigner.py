"""
ml/features/lane_assigner.py

Polygon-based lane and approach direction assigner (NORTH, SOUTH, EAST, WEST).
Uses point-in-polygon geometry logic.
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, List, Tuple


def point_in_polygon(x: float, y: float, polygon: List[Tuple[float, float]]) -> bool:
    """Ray-casting algorithm to test if point (x, y) is inside a polygon."""
    n = len(polygon)
    inside = False
    p1x, p1y = polygon[0]
    for i in range(n + 1):
        p2x, p2y = polygon[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    return inside


class LaneAssigner:
    """Assigns vehicle coordinates to intersection approach directions."""

    DEFAULT_POLYGONS = {
        "NORTH": [(800, 0), (1120, 0), (1120, 400), (800, 400)],
        "SOUTH": [(800, 680), (1120, 680), (1120, 1080), (800, 1080)],
        "EAST":  [(1280, 350), (1920, 350), (1920, 730), (1280, 730)],
        "WEST":  [(0, 350), (640, 350), (640, 730), (0, 730)],
    }

    def __init__(self, config_path: Path | None = None):
        self.polygons = self.DEFAULT_POLYGONS.copy()
        if config_path and config_path.exists():
            self._load_config(config_path)

    def _load_config(self, path: Path):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            dirs = data.get("directions", {})
            for d_name, d_info in dirs.items():
                poly = d_info.get("polygon")
                if poly:
                    self.polygons[d_name] = [(pt[0], pt[1]) for pt in poly]
        except Exception as e:
            print(f"[LaneAssigner] Warning loading {path}: {e}")

    def assign(self, x: float, y: float) -> str:
        """
        Assign (x, y) coordinates to approach direction.
        Returns: 'NORTH', 'SOUTH', 'EAST', 'WEST', or 'CENTER' / 'UNKNOWN'
        """
        for direction, poly in self.polygons.items():
            if point_in_polygon(x, y, poly):
                return direction
        return "UNKNOWN"
