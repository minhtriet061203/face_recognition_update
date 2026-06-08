import cv2
import time
from collections import deque


def draw_recognition_results(frame, results, person_db=None):
    for result in results:
        x1, y1, x2, y2 = result.bbox

        if result.status == "Recognized":
            color = (0, 255, 0)
            label = f"{result.name} ({result.similarity:.2%})"
        else:
            color = (0, 0, 255)
            label = "Unknown"

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        (lw, lh), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (x1, y1 - lh - 10), (x1 + lw, y1), color, -1)
        cv2.putText(frame, label, (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    return frame


class FPSCounter:
    """Đếm số sự kiện trong cửa sổ 1 giây gần nhất."""
    def __init__(self, window_sec: float = 1.0):
        self._window = window_sec
        self._times  = deque()
        self._fps    = 0.0

    def tick(self) -> float:
        now = time.perf_counter()
        self._times.append(now)
        cutoff = now - self._window
        while self._times and self._times[0] < cutoff:
            self._times.popleft()
        self._fps = len(self._times) / self._window
        return self._fps

    @property
    def fps(self) -> float:
        return self._fps


def draw_fps(frame, ai_fps: float):
    """Vẽ số frame AI xử lý trong 1 giây ở góc trên trái."""
    text = f"AI: {ai_fps:.1f} f/s"

    if ai_fps >= 20:   color = (0, 255, 0)
    elif ai_fps >= 10: color = (0, 255, 255)
    else:              color = (0, 0, 255)

    font, scale, thick = cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2
    (tw, th), baseline = cv2.getTextSize(text, font, scale, thick)

    # Nền đen
    cv2.rectangle(frame, (8, 8), (8 + tw + 8, 8 + th + baseline + 8), (0, 0, 0), -1)
    cv2.putText(frame, text, (12, 10 + th), font, scale, color, thick, cv2.LINE_AA)

    return frame