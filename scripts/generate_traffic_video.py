"""
scripts/generate_traffic_video.py

Generates a realistic 15-second 1080p AI Traffic Video MP4 file.
Renders moving vehicles on a 4-way urban traffic square synced with signal phases
and YOLOv8 detection overlays.
"""

from __future__ import annotations
import math
import sys
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "frontend" / "public"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / "traffic_simulation_15s.mp4"

WIDTH, HEIGHT = 1280, 720
FPS = 30
DURATION_SEC = 15
TOTAL_FRAMES = FPS * DURATION_SEC


class Vehicle:
    def __init__(self, v_id: int, v_type: str, direction: str, speed_px: float):
        self.v_id = v_id
        self.v_type = v_type  # 'car', 'bus', 'moto'
        self.direction = direction  # 'NORTH', 'SOUTH', 'EAST', 'WEST'
        self.speed_px = speed_px
        self.stopped = False

        # Initial positions
        if direction == "NORTH":
            self.x, self.y = 590.0, -50.0 - (v_id * 70.0)
        elif direction == "SOUTH":
            self.x, self.y = 690.0, 770.0 + (v_id * 70.0)
        elif direction == "EAST":
            self.x, self.y = 1330.0 + (v_id * 70.0), 390.0
        else:  # WEST
            self.x, self.y = -50.0 - (v_id * 70.0), 290.0

    def update(self, ns_green: bool, ew_green: bool):
        # Stop line positions
        # NS stop line Y: North=240, South=480
        # EW stop line X: West=480, East=800

        can_move = True
        if self.direction == "NORTH":
            if not ns_green and 200 <= self.y + self.speed_px <= 250:
                can_move = False
        elif self.direction == "SOUTH":
            if not ns_green and 430 <= self.y - self.speed_px <= 480:
                can_move = False
        elif self.direction == "WEST":
            if not ew_green and 430 <= self.x + self.speed_px <= 480:
                can_move = False
        elif self.direction == "EAST":
            if not ew_green and 800 <= self.x - self.speed_px <= 850:
                can_move = False

        self.stopped = not can_move
        if can_move:
            if self.direction == "NORTH": self.y += self.speed_px
            elif self.direction == "SOUTH": self.y -= self.speed_px
            elif self.direction == "WEST": self.x += self.speed_px
            elif self.direction == "EAST": self.x -= self.speed_px


def create_traffic_video():
    print(f"[GenerateVideo] Creating 15-second MP4 video: {OUT_PATH}")

    # Use mp4v or avc1 codec
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(str(OUT_PATH), fourcc, FPS, (WIDTH, HEIGHT))

    # Initialize vehicles
    vehicles = [
        Vehicle(1, "car", "NORTH", 6.0),
        Vehicle(2, "bus", "NORTH", 4.5),
        Vehicle(3, "car", "NORTH", 5.5),
        Vehicle(4, "moto", "NORTH", 8.0),
        Vehicle(5, "car", "SOUTH", 6.5),
        Vehicle(6, "car", "SOUTH", 5.0),
        Vehicle(7, "bus", "SOUTH", 4.0),
        Vehicle(8, "car", "EAST", 5.5),
        Vehicle(9, "moto", "EAST", 7.5),
        Vehicle(10, "car", "WEST", 6.0),
        Vehicle(11, "car", "WEST", 6.5),
    ]

    for frame_idx in range(TOTAL_FRAMES):
        t_sec = frame_idx / float(FPS)

        # Signal Phase: 0-7s NS Green, 7.5-15s EW Green
        ns_green = t_sec < 7.0 or t_sec > 14.5
        ew_green = 7.5 <= t_sec <= 14.0

        # Background: Dark Asphalt Road Square
        img = np.full((HEIGHT, WIDTH, 3), (18, 22, 32), dtype=np.uint8)

        # Draw Roads (Asphalt Gray)
        # Vertical Road
        cv2.rectangle(img, (540, 0), (740, HEIGHT), (40, 48, 60), -1)
        # Horizontal Road
        cv2.rectangle(img, (0, 240), (WIDTH, 480), (40, 48, 60), -1)

        # Intersection Box
        cv2.rectangle(img, (540, 240), (740, 480), (30, 36, 48), -1)
        cv2.rectangle(img, (540, 240), (740, 480), (60, 75, 95), 2)

        # Yellow Center Lines & Dashed Markings
        cv2.line(img, (640, 0), (640, 240), (0, 215, 255), 2)
        cv2.line(img, (640, 480), (640, HEIGHT), (0, 215, 255), 2)
        cv2.line(img, (0, 360), (540, 360), (0, 215, 255), 2)
        cv2.line(img, (740, 360), (WIDTH, 360), (0, 215, 255), 2)

        # Stop Lines
        cv2.rectangle(img, (540, 235), (640, 240), (255, 255, 255), -1)
        cv2.rectangle(img, (640, 480), (740, 485), (255, 255, 255), -1)
        cv2.rectangle(img, (535, 240), (540, 360), (255, 255, 255), -1)
        cv2.rectangle(img, (740, 360), (745, 480), (255, 255, 255), -1)

        # Signal Traffic Lights
        ns_color = (0, 220, 100) if ns_green else (50, 50, 235)
        ew_color = (0, 220, 100) if ew_green else (50, 50, 235)

        # Draw Signal Posts
        cv2.circle(img, (520, 220), 14, ns_color, -1)
        cv2.circle(img, (760, 500), 14, ns_color, -1)
        cv2.circle(img, (760, 220), 14, ew_color, -1)
        cv2.circle(img, (520, 500), 14, ew_color, -1)

        cv2.putText(img, "NS PHASE: " + ("GREEN" if ns_green else "RED"), (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, ns_color, 2)
        cv2.putText(img, "EW PHASE: " + ("GREEN" if ew_green else "RED"), (50, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, ew_color, 2)

        # Update & Draw Vehicles with Bounding Boxes
        for v in vehicles:
            v.update(ns_green, ew_green)
            vx, vy = int(v.x), int(v.y)

            w, h = 45, 30
            color = (246, 130, 59) if v.v_type == "car" else (68, 68, 239) if v.v_type == "bus" else (11, 158, 245)

            # Draw vehicle body
            cv2.rectangle(img, (vx - w//2, vy - h//2), (vx + w//2, vy + h//2), color, -1)

            # Draw YOLO Bounding Box Overlay
            cv2.rectangle(img, (vx - w//2 - 4, vy - h//2 - 4), (vx + w//2 + 4, vy + h//2 + 4), (255, 255, 255), 1)

            speed_kmh = 0.0 if v.stopped else round(v.speed_px * 5.2, 1)
            lbl = f"{v.v_type.upper()} #{v.v_id} | {speed_kmh}km/h"
            cv2.putText(img, lbl, (vx - w//2 - 4, vy - h//2 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1)

        # Overlay Telemetry Banner
        cv2.rectangle(img, (0, HEIGHT - 45), (WIDTH, HEIGHT), (10, 14, 20), -1)
        cv2.putText(img, f"LIVE AI TRAFFIC SIMULATION CAMERA FEED | T={t_sec:.2f}s | FPS: 30.0 | MODE: ADAPTIVE SIGNAL CONTROL",
                    (20, HEIGHT - 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 190, 200), 1)

        out.write(img)

    out.release()
    print(f"[GenerateVideo] Successfully generated 15-second MP4 video at {OUT_PATH}")


if __name__ == "__main__":
    create_traffic_video()
