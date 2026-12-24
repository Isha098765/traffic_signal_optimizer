"""
ml/tracking/tracker.py

Vehicle tracker for maintaining persistent track IDs across video frames.
Matches each detection to the previous frame by bounding-box overlap (IoU).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Tuple
import numpy as np

from ml.detection.detector import DetectionRecord


@dataclass
class TrackedVehicle:
    """Tracked vehicle object with history and direction."""
    track_id: int
    class_name: str
    last_box: Tuple[float, float, float, float]
    history: List[Tuple[float, float, float]] = field(default_factory=list)  # (x, y, timestamp)
    direction: str = "UNKNOWN"                              # NORTH, SOUTH, EAST, WEST
    speed_kmh: float = 0.0
    is_stopped: bool = False
    stop_duration_sec: float = 0.0

    @property
    def current_position(self) -> Tuple[float, float]:
        return ((self.last_box[0] + self.last_box[2]) / 2.0, (self.last_box[1] + self.last_box[3]) / 2.0)

    def to_dict(self) -> dict:
        cx, cy = self.current_position
        return {
            "track_id": self.track_id,
            "class_name": self.class_name,
            "position": [round(cx, 1), round(cy, 1)],
            "direction": self.direction,
            "speed_kmh": round(self.speed_kmh, 1),
            "is_stopped": self.is_stopped,
            "stop_duration_sec": round(self.stop_duration_sec, 1),
        }


def compute_iou(boxA: Tuple[float, float, float, float], boxB: Tuple[float, float, float, float]) -> float:
    """Compute Intersection over Union (IoU) of two bounding boxes."""
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])

    interArea = max(0, xB - xA) * max(0, yB - yA)
    boxAArea = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
    boxBArea = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])

    iou = interArea / float(boxAArea + boxBArea - interArea + 1e-6)
    return iou


class VehicleTracker:
    """IoU-based persistent vehicle tracker."""

    def __init__(self, iou_threshold: float = 0.3, max_age_frames: int = 30):
        self.iou_threshold = iou_threshold
        self.max_age_frames = max_age_frames
        self.next_track_id = 1
        self.tracks: Dict[int, TrackedVehicle] = {}
        self.last_seen: Dict[int, int] = {}  # track_id -> frame_index

    def update(self, detections: List[DetectionRecord], frame_index: int, timestamp_sec: float) -> List[TrackedVehicle]:
        active_ids = list(self.tracks.keys())
        unmatched_dets = list(range(len(detections)))
        matched_tracks = set()

        if active_ids and detections:
            # Build IoU matrix
            iou_matrix = np.zeros((len(active_ids), len(detections)))
            for i, tid in enumerate(active_ids):
                for j, det in enumerate(detections):
                    iou_matrix[i, j] = compute_iou(self.tracks[tid].last_box, det.box)

            # Match greedily
            while True:
                if iou_matrix.size == 0:
                    break
                max_idx = np.unravel_index(np.argmax(iou_matrix), iou_matrix.shape)
                max_val = iou_matrix[max_idx]
                if max_val < self.iou_threshold:
                    break
                tid = active_ids[max_idx[0]]
                det_idx = max_idx[1]

                # Update track
                det = detections[det_idx]
                det.track_id = tid
                track = self.tracks[tid]
                cx, cy = det.center

                # Calculate speed estimate
                if track.history:
                    lx, ly, lts = track.history[-1]
                    dt = timestamp_sec - lts
                    if dt > 0:
                        dist_px = np.hypot(cx - lx, cy - ly)
                        speed_px_sec = dist_px / dt
                        # Scale factor: 1 pixel ~ 0.05 meters (approximate for 1080p traffic cam)
                        speed_kmh = (speed_px_sec * 0.05) * 3.6
                        track.speed_kmh = 0.7 * track.speed_kmh + 0.3 * speed_kmh
                        if speed_kmh < 3.0:
                            track.is_stopped = True
                            track.stop_duration_sec += dt
                        else:
                            track.is_stopped = False
                            track.stop_duration_sec = 0.0

                track.last_box = det.box
                track.history.append((cx, cy, timestamp_sec))
                self.last_seen[tid] = frame_index

                matched_tracks.add(tid)
                if det_idx in unmatched_dets:
                    unmatched_dets.remove(det_idx)
                iou_matrix[max_idx[0], :] = -1
                iou_matrix[:, max_idx[1]] = -1

        # Create new tracks for unmatched detections
        for det_idx in unmatched_dets:
            det = detections[det_idx]
            tid = self.next_track_id
            self.next_track_id += 1
            det.track_id = tid
            cx, cy = det.center
            track = TrackedVehicle(
                track_id=tid,
                class_name=det.class_name,
                last_box=det.box,
                history=[(cx, cy, timestamp_sec)],
            )
            self.tracks[tid] = track
            self.last_seen[tid] = frame_index

        # Clean up stale tracks
        stale_ids = [tid for tid, last_f in self.last_seen.items() if frame_index - last_f > self.max_age_frames]
        for tid in stale_ids:
            self.tracks.pop(tid, None)
            self.last_seen.pop(tid, None)

        return list(self.tracks.values())
