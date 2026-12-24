"""
Detect vehicles in a video with YOLOv8, link them between frames, and save a CSV.

    python ml/detection/detect.py --input traffic.mp4 --output detections.csv
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.detection.detector import Detector
from ml.tracking.tracker import VehicleTracker


def process_frames(frames, detector: Detector, fps: float) -> list[dict]:
    """Detect and track vehicles in an iterable of frames."""
    tracker, records = VehicleTracker(), []
    for index, frame in enumerate(frames):
        timestamp = index / fps
        detections = detector.detect(frame, index, timestamp)
        tracker.update(detections, index, timestamp)  # fills in each detection's track_id
        records.extend(d.to_dict() for d in detections)
    return records


def read_frames(capture, limit: int):
    for _ in range(limit):
        ok, frame = capture.read()
        if not ok:
            return
        yield frame


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect and track vehicles in a video")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="detections.csv")
    parser.add_argument("--max-frames", type=int, default=300)
    args = parser.parse_args()

    import cv2
    from ml.detection.yolo_detector import YOLOv8Detector

    capture = cv2.VideoCapture(args.input)
    if not capture.isOpened():
        raise SystemExit(f"Could not open {args.input}")
    fps = capture.get(cv2.CAP_PROP_FPS) or 30.0
    records = process_frames(read_frames(capture, args.max_frames), YOLOv8Detector(), fps)
    capture.release()
    if not records:
        raise SystemExit("No vehicles were found.")
    with open(args.output, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)
    vehicles = len({r["track_id"] for r in records})
    print(f"Saved {len(records)} detections of {vehicles} tracked vehicles to {args.output}")


if __name__ == "__main__":
    main()
