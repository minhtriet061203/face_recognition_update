from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QFileDialog, QScrollArea, QWidget, QFormLayout)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
import cv2
import os

class PersonDialog(QDialog):
    def __init__(self, parent=None, camera_controller=None, person=None):
        super().__init__(parent)
        self.camera_controller = camera_controller
        self.editing_person = person # Nếu có person -> chế độ Sửa
        
        self.setWindowTitle("Cập Nhật Thông Tin" if person else "Đăng Ký Mới")
        self.setFixedSize(600, 700)
        self.setStyleSheet("background-color: #2b2b2b; color: white;")

        self.selected_image_paths = []

        layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        self.id_input = QLineEdit()
        self.name_input = QLineEdit()
        self.birthday_input = QLineEdit()
        self.citizen_input = QLineEdit()
        self.gender_input = QLineEdit()
        self.phone_input = QLineEdit()
        
        input_style = "padding: 8px; background-color: #1e1e1e; color: white; border: 1px solid #444; border-radius: 5px;"
        for widget in [self.id_input, self.name_input, self.birthday_input, 
                       self.citizen_input, self.gender_input, self.phone_input]:
            widget.setStyleSheet(input_style)

        if self.editing_person:
            self.id_input.setText(self.editing_person.id)
            self.id_input.setReadOnly(True)
            self.name_input.setText(self.editing_person.name)
            self.birthday_input.setText(self.editing_person.birthday or "")
            self.citizen_input.setText(self.editing_person.citizen_id or "")
            self.gender_input.setText(self.editing_person.gender or "")
            self.phone_input.setText(self.editing_person.phone or "")
            if self.editing_person.face_folder and os.path.exists(self.editing_person.face_folder):
                self.selected_image_paths = [os.path.join(self.editing_person.face_folder, f) 
                                             for f in os.listdir(self.editing_person.face_folder) 
                                             if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

        form_layout.addRow("Mã ID:", self.id_input)
        form_layout.addRow("Họ Tên:", self.name_input)
        form_layout.addRow("Ngày Sinh:", self.birthday_input)
        form_layout.addRow("Số CCCD:", self.citizen_input)
        form_layout.addRow("Giới Tính:", self.gender_input)
        form_layout.addRow("Số Điện Thoại:", self.phone_input)
        layout.addLayout(form_layout)

        layout.addWidget(QLabel("Ảnh khuôn mặt (có thể thêm nhiều ảnh):"))
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFixedHeight(250)
        self.preview_container = QWidget()
        self.preview_layout = QHBoxLayout(self.preview_container)
        self.preview_layout.setAlignment(Qt.AlignLeft)
        self.scroll.setWidget(self.preview_container)
        layout.addWidget(self.scroll)

        btn_layout = QHBoxLayout()
        self.btn_select = QPushButton("📂 Chọn Ảnh")
        self.btn_capture = QPushButton("📸 Chụp Ảnh")
        for btn in [self.btn_select, self.btn_capture]:
            btn.setStyleSheet("padding: 10px; background-color: #444; color: white; border-radius: 5px;")
            btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)

        self.btn_save = QPushButton("💾 Lưu Thông Tin")
        self.btn_save.setStyleSheet("padding: 15px; background-color: #2e7d32; color: white; font-weight: bold; border-radius: 5px; font-size: 16px;")
        layout.addWidget(self.btn_save)

        self.btn_select.clicked.connect(self.select_images)
        self.btn_capture.clicked.connect(self.capture_image)
        self.update_preview()

    def select_images(self):
        paths, _ = QFileDialog.getOpenFileNames(self, "Chọn ảnh", "", "Images (*.jpg *.jpeg *.png)")
        if paths:
            self.selected_image_paths.extend(paths)
            self.update_preview()

    def capture_image(self):
        if self.camera_controller and self.camera_controller.capture_thread.cap:
            ret, frame = self.camera_controller.capture_thread.cap.read()
            if ret:
                temp_path = f"resources/data/temp_cap_{len(self.selected_image_paths)}.jpg"
                cv2.imwrite(temp_path, frame)
                self.selected_image_paths.append(temp_path)
                self.update_preview()

    def update_preview(self):
        for i in reversed(range(self.preview_layout.count())):
            widget = self.preview_layout.itemAt(i).widget()
            if widget: widget.setParent(None)
        for path in self.selected_image_paths:
            lbl = QLabel()
            pix = QPixmap(path).scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            lbl.setPixmap(pix)
            lbl.setFixedSize(130, 130)
            lbl.setStyleSheet("border: 2px solid #555; background: #000;")
            self.preview_layout.addWidget(lbl)
        add_btn = QPushButton("+")
        add_btn.setFixedSize(130, 130)
        add_btn.clicked.connect(self.select_images)
        self.preview_layout.addWidget(add_btn)

    def get_data(self):
        return {
            "id": self.id_input.text().strip(),
            "name": self.name_input.text().strip(),
            "birthday": self.birthday_input.text().strip(),
            "citizen_id": self.citizen_input.text().strip(),
            "gender": self.gender_input.text().strip(),
            "phone": self.phone_input.text().strip(),
            "image_paths": self.selected_image_paths
        }