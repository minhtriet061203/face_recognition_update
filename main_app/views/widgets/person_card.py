from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap


class PersonCard(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("person_card")
        self.setFixedWidth(350)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Avatar
        self.avatar_label = QLabel("No Image")
        self.avatar_label.setFixedSize(200, 200)
        self.avatar_label.setAlignment(Qt.AlignCenter)
        self.avatar_label.setStyleSheet(
            "background-color: #121212; border-radius: 100px; border: 2px solid #444;"
        )
        layout.addWidget(self.avatar_label, alignment=Qt.AlignCenter)

        # Các trường thông tin
        self.info_labels = {}
        fields = [
            ("ID",            "id"),
            ("Họ Tên",        "name"),
            ("Ngày Sinh",     "birthday"),
            ("CCCD",          "citizen_id"),
            ("Giới Tính",     "gender"),
            ("SĐT",           "phone"),
            ("Thời gian",     "time"),
            ("Độ tương đồng", "sim"),
            ("Trạng thái",    "status"),
        ]

        for label_text, key in fields:
            row = QHBoxLayout()
            title = QLabel(f"{label_text}:")
            title.setStyleSheet("font-weight: bold; color: #AAA;")

            val = QLabel("---")
            val.setStyleSheet("color: #FFF;")

            row.addWidget(title)
            row.addStretch()
            row.addWidget(val)

            layout.addLayout(row)
            self.info_labels[key] = val

    # ------------------------------------------------------------------
    def update_info(self, person, similarity: float, timestamp: str):
        """Hiển thị thông tin người vừa nhận diện được."""
        self.info_labels["id"].setText(person.id or "---")
        self.info_labels["name"].setText(person.name or "---")
        self.info_labels["birthday"].setText(person.birthday or "---")
        self.info_labels["citizen_id"].setText(person.citizen_id or "---")
        self.info_labels["gender"].setText(person.gender or "---")
        self.info_labels["phone"].setText(person.phone or "---")
        self.info_labels["time"].setText(timestamp)
        self.info_labels["sim"].setText(f"{similarity:.2%}")
        self.info_labels["status"].setText("✅ Recognized")
        self.info_labels["status"].setStyleSheet("color: #44ff44; font-weight: bold;")

        # Avatar
        if person.avatar_path and __import__("os").path.exists(person.avatar_path):
            pixmap = QPixmap(person.avatar_path).scaled(
                200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            self.avatar_label.setPixmap(pixmap)
            self.avatar_label.setText("")
        else:
            self.avatar_label.clear()
            self.avatar_label.setText("No Image")

    def clear_info(self):
        """Xóa trắng thông tin khi không nhận diện được ai."""
        for key, label in self.info_labels.items():
            label.setText("---")
            label.setStyleSheet("color: #FFF;")

        self.info_labels["status"].setText("Unknown")
        self.info_labels["status"].setStyleSheet("color: #ff4444; font-weight: bold;")

        self.avatar_label.clear()
        self.avatar_label.setText("No Image")