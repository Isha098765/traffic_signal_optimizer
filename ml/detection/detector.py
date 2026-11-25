"""
ml/detection/detector.py

Abstract base class for vehicle detectors and detection record data structures.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Tuple
import numpy as np


@dataclass
class DetectionRecord:
    """Detection bounding box and metadata for a single frame."""
    frame_index: int
    timestamp_sec: float
    box: Tuple[float, float, float, float]  # (xmin, ymin, xmax, ymax) in pixels
    confidence: float
    class_id: int
    class_name: str                         # car, truck, bus, motorcycle
    track_id: int | None = None

    @property
    def center(self) -> Tuple[float, float]:
        """(cx, cy) pixel coordinates of box center."""
        return (
            (self.box[0] + self.box[2]) / 2.0,
            (self.box[1] + self.box[3]) / 2.0,
        )

    @property
    def width(self) -> float:
        return self.box[2] - self.box[0]

    @property
    def height(self) -> float:
        return self.box[3] - self.box[1]

    def to_dict(self) -> dict:
        return {
            "frame_index": self.frame_index,
            "timestamp_sec": round(self.timestamp_sec, 3),
            "box": [round(v, 1) for v in self.box],
            "confidence": round(self.confidence, 3),
            "class_id": self.class_id,
            "class_name": self.class_name,
            "track_id": self.track_id,
        }


class Detector(ABC):
    """Abstract interface for vehicle detectors (YOLOv8, RT-DETR, etc.)."""

    VEHICLE_CLASSES = {"car", "truck", "bus", "motorcycle"}

    @abstractmethod
    def detect(self, frame: np.ndarray, frame_index: int = 0, timestamp_sec: float = 0.0) -> List[DetectionRecord]:
        """
        Detect vehicles in a BGR image frame.

        Args:
            frame: OpenCV BGR image frame (NumPy array).
            frame_index: Frame counter.
            timestamp_sec: Video timestamp in seconds.

        Returns:
            List of DetectionRecord instances.
        """
        pass
