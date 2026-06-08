from PySide6.QtCore import QObject, Signal
from main_app.threads.thread_capture import CaptureThread

class CameraController(QObject):
    """Điều khiển trạng thái bật/tắt camera và quản lý CaptureThread"""
    camera_started = Signal()
    camera_stopped = Signal()

    def __init__(self):
        super().__init__()
        self.capture_thread = CaptureThread()
        self.is_running = False

    def start_camera(self):
        """Khởi động luồng capture"""
        if not self.is_running:
            self.capture_thread.start()
            self.is_running = True
            self.camera_started.emit()

    def stop_camera(self):
        """Dừng luồng capture"""
        if self.is_running:
            self.capture_thread.stop()
            self.is_running = False
            self.camera_stopped.emit()