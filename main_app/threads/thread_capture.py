from PySide6.QtCore import QThread, Signal
import cv2
from resources.config.settings import CAMERA_ID, FRAME_WIDTH, FRAME_HEIGHT
from main_app.utils.drawing_utils import FPSCounter


class CaptureThread(QThread):
    """Thread đọc frame từ webcam, tính CAM FPS thực."""
    frame_captured = Signal(object)
    fps_updated    = Signal(float)      # emit CAM FPS mỗi giây

    def __init__(self):
        super().__init__()
        self.running  = False
        self.cap      = None
        self._fps_cnt = FPSCounter(window_sec=1.0)
        self._last_emit = 0.0

    def run(self):
        import time
        self.running = True
        self.cap = cv2.VideoCapture(CAMERA_ID)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

        while self.running:
            ret, frame = self.cap.read()
            if ret:
                fps = self._fps_cnt.tick()
                self.frame_captured.emit(frame)

                # Emit FPS mỗi 0.5 giây để không spam signal
                now = time.perf_counter()
                if now - self._last_emit >= 0.5:
                    self.fps_updated.emit(fps)
                    self._last_emit = now
            else:
                break
            self.msleep(1)

    def stop(self):
        self.running = False
        if self.cap and self.cap.isOpened():
            self.cap.release()
        self.wait()