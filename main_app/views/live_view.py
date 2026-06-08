from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from main_app.views.widgets.camera_widget import CameraWidget
from main_app.views.widgets.person_card import PersonCard

class LiveView(QWidget):
    """Màn hình chính Liveview: Camera và Thông tin người"""
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Vùng trái: Camera
        self.camera_widget = CameraWidget()
        layout.addWidget(self.camera_widget, stretch=3)

        # Vùng phải: Person Card
        self.person_card = PersonCard()
        layout.addWidget(self.person_card, stretch=1)

    def update_camera(self, qimage):
        self.camera_widget.set_image(qimage)

    def update_person(self, person_data, similarity, timestamp):
        self.person_card.update_info(person_data, similarity, timestamp)

    def clear_person(self):
        self.person_card.clear_info()