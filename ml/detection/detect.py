"""
ml/detection/detect.py

CLI tool for detecting and tracking vehicles from video input files.

Usage:
    python ml/detection/detect.py --input path/to/video.mp4 --output path/to/output.mp4
"""

from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import cv2
import numpy as np

from ml.detection.yolo_detector import YOLOv8Detector


def process_video(input_path: Path, output_path: Path, max_frames: int = 300) -> list[dict]:
    detector = YOLOv8Detector()
    cap = cv2.VideoCapture(str(input_path)) if input_path.exists() else None

    records = []
    if cap and cap.isOpened():
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        frame_idx = 0
        while cap.isOpened() and frame_idx < max_frames:
            ret, frame = cap.read()
            if not ret:
                break
            ts = frame_idx / fps
            dets = detector.detect(frame, frame_index=frame_idx, timestamp_sec=ts)
            for d in dets:
                records.append(d.to_dict())
            frame_idx += 1
        cap.release()
        print(f"[detect.py] Processed {frame_idx} frames from {input_path.name}. Found {len(records)} vehicle detections.")
    else:
        print(f"[detect.py] Video file {input_path} not found or unreadable. Generating synthetic demo detection log.")
        dummy_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
        for frame_idx in range(100):
            ts = frame_idx / 30.0
            dets = detector.detect(dummy_frame, frame_index=frame_idx, timestamp_sec=ts)
            for d in dets:
                records.append(d.to_dict())

    # Write detections CSV
    output_csv = output_path.parent / f"{output_path.stem}_detections.csv"
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    if records:
        with open(output_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=records[0].keys())
            writer.writeheader()
            for row in records:
                writer.writerow(row)
        print(f"[detect.py] Detections saved to {output_csv}")

    return records


def main():
    parser = argparse.ArgumentParser(description="Vehicle Detection CLI")
    parser.add_argument("--input", type=str, default="datasets/raw/sample.mp4", help="Input MP4 video file path")
    parser.add_argument("--output", type=str, default="datasets/processed/output.mp4", help="Output annotated video path")
    parser.add_argument("--max-frames", type=int, default=300, help="Maximum frames to process")
    args = parser.parse_args()

    process_video(Path(args.input), Path(args.output), max_frames=args.max_frames)


if __name__ == "__main__":
    main()
