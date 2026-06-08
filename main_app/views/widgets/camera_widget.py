from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

class CameraWidget(QLabel):
    """Widget chuyên dụng để hiển thị frame camera"""
    def __init__(self):
        super().__init__()
        self.setText("Đang khởi động Camera...")
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(640, 480)
        self.setStyleSheet("background-color: black; border-radius: 10px; border: 2px solid #333;")

    def set_image(self, qimage):
        """Cập nhật hình ảnh từ QImage"""
        pixmap = QPixmap.fromImage(qimage)
        # Scale ảnh để fit với widget mà vẫn giữ tỷ lệ
        scaled_pixmap = pixmap.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.setPixmap(scaled_pixmap)