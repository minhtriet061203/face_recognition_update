from PySide6.QtWidgets import QMainWindow, QTabWidget, QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from main_app.views.live_view import LiveView
from main_app.views.people_view import PeopleView

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Face Recognition AI - Desktop App")
        self.resize(1280, 720)

        # LOAD STYLE SHEET
        try:
            with open("resources/styles/style.qss", "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print(f"⚠️ Lỗi load style: {e}")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("HỆ THỐNG NHẬN DIỆN KHUÔN MẶT AI")
        title.setObjectName("main_title") # Sử dụng objectName để ăn style CSS
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)

        self.tabs = QTabWidget()
        self.live_view = LiveView()
        self.tabs.addTab(self.live_view, "🎥 Liveview")
        self.people_view = None 
        
        main_layout.addWidget(self.tabs)

    def set_people_view(self, view):
        self.people_view = view
        self.tabs.addTab(self.people_view, "👥 Quản lý người")

    def update_camera_display(self, qimage):
        self.live_view.update_camera(qimage)