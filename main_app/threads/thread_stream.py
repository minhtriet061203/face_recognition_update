from PySide6.QtCore import QThread, Signal
from main_app.utils.drawing_utils import draw_recognition_results, draw_fps
from main_app.utils.qimage_utils import cv_to_qimage


class StreamThread(QThread):
    stream_ready = Signal(object)

    def __init__(self):
        super().__init__()
        self.running         = False
        self.current_frame   = None
        self.current_results = []
        self.person_db       = None
        self._ai_fps         = 0.0

    def update_frame(self, frame):
        self.current_frame = frame

    def update_results(self, results):
        self.current_results = results

    def set_ai_fps(self, fps: float):
        self._ai_fps = fps

    def run(self):
        self.running = True
        while self.running:
            if self.current_frame is not None:
                display_frame = self.current_frame.copy()

                if self.current_results:
                    display_frame = draw_recognition_results(
                        display_frame, self.current_results, self.person_db
                    )

                draw_fps(display_frame, self._ai_fps)

                qimage = cv_to_qimage(display_frame)
                self.stream_ready.emit(qimage)

            self.msleep(33)

    def stop(self):
        self.running = False
        self.wait()