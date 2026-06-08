from PySide6.QtCore import QThread, Signal
from datetime import datetime
from main_app.services.face_engine import FaceEngine
from main_app.services.recognition_service import RecognitionService
from main_app.entities.recognition_result import RecognitionResult
from main_app.utils.drawing_utils import FPSCounter
from resources.config.settings import PROCESS_EVERY
import time


class ProcessThread(QThread):
    recognition_result = Signal(list)
    fps_updated        = Signal(float)   # emit AI FPS

    def __init__(self, face_engine: FaceEngine, recognition_service: RecognitionService):
        super().__init__()
        self.face_engine         = face_engine
        self.recognition_service = recognition_service
        self.running             = False
        self.current_frame       = None
        self.frame_counter       = 0
        self.process_every       = PROCESS_EVERY
        self._fps_cnt            = FPSCounter(window_sec=1.0)
        self._last_emit          = 0.0

    def update_frame(self, frame):
        self.current_frame = frame

    def run(self):
        self.running = True
        while self.running:
            if self.current_frame is not None:
                if self.frame_counter % self.process_every == 0:
                    frame_to_process = self.current_frame.copy()
                    results = self.process_frame(frame_to_process)
                    self.recognition_result.emit(results)

                    # Tính AI FPS
                    fps = self._fps_cnt.tick()
                    now = time.perf_counter()
                    if now - self._last_emit >= 0.5:
                        self.fps_updated.emit(fps)
                        self._last_emit = now

                self.frame_counter += 1
            self.msleep(1)

    def process_frame(self, frame) -> list:
        faces   = self.face_engine.detect_and_embed(frame)
        results = []

        for face in faces:
            person_id, similarity = self.recognition_service.identify_face(face['embedding'])

            if person_id is not None:
                status = "Recognized"
                name   = person_id
            else:
                person_id = "Unknown"
                name      = "Unknown"
                status    = "Unknown"

            results.append(RecognitionResult(
                bbox=face['bbox'].tolist(),
                person_id=person_id,
                name=name,
                similarity=float(similarity),
                status=status,
                timestamp=datetime.now().strftime("%H:%M:%S"),
            ))

        return results

    def stop(self):
        self.running = False
        self.wait()