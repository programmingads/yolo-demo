"""
YOLO Live Detection Demo — AI Program Promotion Days
Press Q to quit cleanly.
"""

import sys
import time
import collections

import cv2
import numpy as np
from ultralytics import YOLO

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
MODEL_NAME = "yolov8n.pt"
CAMERA_INDEX = 0
CONF_THRESHOLD = 0.40
FPS_WINDOW = 30          # frames for rolling FPS average
WINDOW_TITLE = "AI Object Detection — Live Demo"

# HUD colours (BGR)
HUD_BG       = (20, 20, 20)
HUD_ACCENT   = (0, 200, 120)      # green-teal
HUD_TEXT     = (230, 230, 230)
HUD_DIM      = (140, 140, 140)
LABEL_TEXT   = (255, 255, 255)

# Corner-tick dimensions (fraction of box size, clamped)
TICK_LEN_FRAC = 0.18
TICK_THICKNESS = 3
BOX_THICKNESS  = 1          # thin inner ghost rectangle


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def class_color(class_id: int) -> tuple[int, int, int]:
    """Deterministic vivid BGR colour for a class id."""
    # Use golden-ratio hue spread, high saturation & value
    hue = int((class_id * 137.508) % 180)
    hsv = np.uint8([[[hue, 210, 230]]])
    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)[0][0]
    return (int(bgr[0]), int(bgr[1]), int(bgr[2]))


def draw_corner_ticks(img, x1, y1, x2, y2, color, tick_frac=TICK_LEN_FRAC, thickness=TICK_THICKNESS):
    """Draw L-shaped corner ticks instead of a full rectangle."""
    w, h = x2 - x1, y2 - y1
    lx = max(8, min(int(w * tick_frac), 30))
    ly = max(8, min(int(h * tick_frac), 30))
    t  = thickness

    corners = [
        # (start, end) pairs for horizontal & vertical arms
        ((x1, y1), (x1 + lx, y1), (x1, y1), (x1, y1 + ly)),         # top-left
        ((x2 - lx, y1), (x2, y1), (x2, y1), (x2, y1 + ly)),         # top-right
        ((x1, y2), (x1 + lx, y2), (x1, y2 - ly), (x1, y2)),         # bottom-left
        ((x2 - lx, y2), (x2, y2), (x2, y2 - ly), (x2, y2)),         # bottom-right
    ]
    for h_start, h_end, v_start, v_end in corners:
        cv2.line(img, h_start, h_end, color, t, cv2.LINE_AA)
        cv2.line(img, v_start, v_end, color, t, cv2.LINE_AA)

    # Subtle ghost rectangle
    cv2.rectangle(img, (x1, y1), (x2, y2), (*color[:3],), BOX_THICKNESS, cv2.LINE_AA)


def draw_label_chip(img, x1, y1, label: str, conf: float, color):
    """Pill-shaped label above the bounding box with a confidence bar."""
    font       = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.52
    font_thick = 1
    pad_x, pad_y = 7, 4
    bar_h = 4

    (tw, th), baseline = cv2.getTextSize(label, font, font_scale, font_thick)

    chip_w = tw + 2 * pad_x
    chip_h = th + 2 * pad_y + bar_h + 3

    # Place chip above box, clamped to frame top
    cy2 = max(y1, chip_h)
    cy1 = cy2 - chip_h
    cx1, cx2 = x1, x1 + chip_w

    # Chip background
    cv2.rectangle(img, (cx1, cy1), (cx2, cy2), color, -1)

    # Label text
    tx, ty = cx1 + pad_x, cy2 - pad_y - bar_h - 3
    cv2.putText(img, label, (tx, ty), font, font_scale, LABEL_TEXT, font_thick, cv2.LINE_AA)

    # Confidence bar (thin strip at bottom of chip)
    bar_y1 = cy2 - bar_h - 1
    bar_y2 = cy2 - 1
    bar_full_x2 = cx2 - 2
    bar_fill_x2 = cx1 + 2 + int((chip_w - 4) * conf)
    cv2.rectangle(img, (cx1 + 2, bar_y1), (bar_full_x2, bar_y2), (50, 50, 50), -1)
    cv2.rectangle(img, (cx1 + 2, bar_y1), (bar_fill_x2, bar_y2), (255, 255, 255), -1)


def draw_hud(img, fps: float, detections: list[tuple[str, float]], frame_h: int, frame_w: int):
    """Semi-transparent HUD panel in the top-left corner."""
    font       = cv2.FONT_HERSHEY_SIMPLEX
    title_font = cv2.FONT_HERSHEY_DUPLEX

    pad = 14
    line_h = 22
    panel_w = 260

    # Count by class
    class_counts: dict[str, int] = {}
    for name, _ in detections:
        class_counts[name] = class_counts.get(name, 0) + 1
    top_classes = sorted(class_counts.items(), key=lambda x: -x[1])[:3]

    n_lines = 3 + len(top_classes)          # title + fps + count + classes
    panel_h = pad * 2 + 28 + n_lines * line_h

    # Draw on overlay
    overlay = img.copy()
    cv2.rectangle(overlay, (10, 10), (10 + panel_w, 10 + panel_h), HUD_BG, -1)
    cv2.addWeighted(overlay, 0.72, img, 0.28, 0, img)

    # Accent top bar
    cv2.rectangle(img, (10, 10), (10 + panel_w, 16), HUD_ACCENT, -1)

    y = 10 + pad + 20
    # Title
    cv2.putText(img, "Object Detection", (10 + pad, y), title_font, 0.58,
                HUD_ACCENT, 1, cv2.LINE_AA)
    y += 6
    cv2.line(img, (10 + pad, y), (10 + panel_w - pad, y), (50, 50, 50), 1)

    y += line_h
    fps_str = f"FPS   {fps:5.1f}"
    cv2.putText(img, fps_str, (10 + pad, y), font, 0.50, HUD_TEXT, 1, cv2.LINE_AA)

    y += line_h
    det_str = f"Objects   {len(detections)}"
    cv2.putText(img, det_str, (10 + pad, y), font, 0.50, HUD_TEXT, 1, cv2.LINE_AA)

    if top_classes:
        y += line_h - 4
        cv2.line(img, (10 + pad, y), (10 + panel_w - pad, y), (50, 50, 50), 1)
        for cls_name, count in top_classes:
            y += line_h
            entry = f"  {cls_name[:18]:<18} {count}"
            cv2.putText(img, entry, (10 + pad, y), font, 0.46, HUD_DIM, 1, cv2.LINE_AA)


def draw_watermark(img, text: str):
    """Small watermark in the bottom-right corner."""
    font = cv2.FONT_HERSHEY_SIMPLEX
    (tw, th), _ = cv2.getTextSize(text, font, 0.40, 1)
    h, w = img.shape[:2]
    x = w - tw - 12
    y = h - 10
    cv2.putText(img, text, (x + 1, y + 1), font, 0.40, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.putText(img, text, (x, y),         font, 0.40, HUD_DIM,   1, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    # Device selection
    try:
        import torch
        device = "mps" if torch.backends.mps.is_available() else "cpu"
    except Exception:
        device = "cpu"

    print(f"Loading {MODEL_NAME} on {device}...")
    model = YOLO(MODEL_NAME)

    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("ERROR: Could not open camera.", file=sys.stderr)
        sys.exit(1)

    # Try to set a reasonable resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    cv2.namedWindow(WINDOW_TITLE, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_TITLE, 1280, 720)

    fps_times: collections.deque[float] = collections.deque(maxlen=FPS_WINDOW)
    last_time = time.perf_counter()

    print("Demo running — press Q in the window to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            raise RuntimeError("Camera read failed.")

        # YOLO inference
        results = model.predict(frame, conf=CONF_THRESHOLD, device=device,
                                stream=False, verbose=False)

        # Collect detections
        detections: list[tuple[str, float]] = []
        if results and results[0].boxes is not None:
            boxes  = results[0].boxes
            names  = model.names
            for box in boxes:
                cls_id = int(box.cls[0])
                conf   = float(box.conf[0])
                name   = names[cls_id]
                detections.append((name, conf))

                x1, y1, x2, y2 = map(int, box.xyxy[0])
                color = class_color(cls_id)

                draw_corner_ticks(frame, x1, y1, x2, y2, color)
                label = f"{name} {conf:.0%}"
                draw_label_chip(frame, x1, y1, label, conf, color)

        # FPS
        now = time.perf_counter()
        fps_times.append(now - last_time)
        last_time = now
        avg_fps = 1.0 / (sum(fps_times) / len(fps_times)) if fps_times else 0.0

        h, w = frame.shape[:2]
        draw_hud(frame, avg_fps, detections, h, w)
        draw_watermark(frame, f"YOLOv8n  |  Ultralytics")

        cv2.imshow(WINDOW_TITLE, frame)

        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), ord("Q")):
            break

    cap.release()
    cv2.destroyAllWindows()
    sys.exit(0)   # clean exit → run.sh will NOT restart


if __name__ == "__main__":
    main()
