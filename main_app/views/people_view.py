from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QLabel
from main_app.views.widgets.people_table import PeopleTable

class PeopleView(QWidget):
    """Màn hình quản lý danh sách người - Phiên bản UI hiện đại"""
    def __init__(self, on_search, on_add, on_delete, on_edit, on_import):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Header: Tìm kiếm & Điều khiển
        header = QHBoxLayout()
        header.setSpacing(15)
        
        # Label tiêu đề
        title_lbl = QLabel("Quản lý danh sách thành viên")
        title_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #fff;")
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Nhập tên hoặc CCCD để tìm kiếm...")
        self.search_input.setFixedWidth(350)
        self.search_input.textChanged.connect(on_search)
        
        # Nút Thêm mới
        btn_add = QPushButton("➕ Thêm Người")
        btn_add.setObjectName("btn_add") # Ăn style màu xanh lá từ .qss
        btn_add.clicked.connect(on_add)

        # Nút Import hàng loạt
        btn_import = QPushButton("📥 Import Hàng Loạt")
        btn_import.setObjectName("btn_import") # Ăn style màu xanh dương từ .qss
        btn_import.clicked.connect(on_import)

        header.addWidget(title_lbl)
        header.addStretch()
        header.addWidget(self.search_input)
        header.addWidget(btn_import)
        header.addWidget(btn_add)
        
        layout.addLayout(header)

        # Bảng danh sách
        self.table = PeopleTable(on_delete, on_edit)
        layout.addWidget(self.table)

    def refresh_table(self, people_list):
        self.table.load_data(people_list)