"""
ml/detection/yolo_detector.py

YOLOv8 vehicle detector implementation.
"""

from __future__ import annotations
from typing import List
import numpy as np

from ml.detection.detector import Detector, DetectionRecord


class YOLOv8Detector(Detector):
    """
    YOLOv8 vehicle detector wrapper.
    Filters detections to vehicle COCO classes: car (2), motorcycle (3), bus (5), truck (7).
    """

    COCO_VEHICLE_MAP = {
        2: "car",
        3: "motorcycle",
        5: "bus",
        7: "truck",
    }

    def __init__(self, model_name: str = "yolov8n.pt", conf_threshold: float = 0.25):
        self.model_name = model_name
        self.conf_threshold = conf_threshold
        self.model = None
        self._init_model()

    def _init_model(self):
        try:
            from ultralytics import YOLO
        except ImportError as error:
            raise RuntimeError("Video detection needs: pip install -r ml/requirements-video.txt") from error
        self.model = YOLO(self.model_name)

    def detect(self, frame: np.ndarray, frame_index: int = 0, timestamp_sec: float = 0.0) -> List[DetectionRecord]:
        records: List[DetectionRecord] = []
        for box in self.model(frame, conf=self.conf_threshold, verbose=False)[0].boxes:
            cls_id = int(box.cls[0].item())
            if cls_id in self.COCO_VEHICLE_MAP:
                records.append(DetectionRecord(
                    frame_index=frame_index,
                    timestamp_sec=timestamp_sec,
                    box=tuple(box.xyxy[0].tolist()),
                    confidence=float(box.conf[0].item()),
                    class_id=cls_id,
                    class_name=self.COCO_VEHICLE_MAP[cls_id],
                ))
        return records
