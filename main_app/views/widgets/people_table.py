from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QAbstractItemView, QPushButton, QHBoxLayout, QWidget, QHeaderView
from PySide6.QtCore import Qt

class PeopleTable(QTableWidget):
    def __init__(self, on_delete_callback, on_edit_callback):
        super().__init__()
        self.on_delete_callback = on_delete_callback
        self.on_edit_callback = on_edit_callback
        
        self.setColumnCount(5)
        self.setHorizontalHeaderLabels(["ID", "Họ Tên", "CCCD", "SĐT", "Hành động"])
        
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSortingEnabled(True)
        
        header = self.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Interactive)
        
        self.setColumnWidth(0, 100)
        self.setColumnWidth(1, 300)
        self.setColumnWidth(2, 150)
        self.setColumnWidth(3, 150)
        self.setColumnWidth(4, 150)

    def load_data(self, people_list):
        self.setRowCount(0)
        for p in people_list:
            row = self.rowCount()
            self.insertRow(row)
            
            def create_item(text, alignment=Qt.AlignCenter):
                item = QTableWidgetItem(text)
                item.setTextAlignment(alignment)
                # QUAN TRỌNG: Không set background ở đây, hãy để CSS lo
                return item
            
            self.setItem(row, 0, create_item(p.id, Qt.AlignCenter))
            self.setItem(row, 1, create_item(p.name, Qt.AlignLeft | Qt.AlignVCenter))
            self.setItem(row, 2, create_item(p.citizen_id or "---", Qt.AlignCenter))
            self.setItem(row, 3, create_item(p.phone or "---", Qt.AlignCenter))
            
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(5, 2, 5, 2)
            action_layout.setAlignment(Qt.AlignCenter)
            
            btn_edit = QPushButton("Sửa")
            btn_edit.setObjectName("btn_edit") # Ăn style màu cam
            btn_edit.clicked.connect(lambda checked=False, pid=p.id: self.on_edit_callback(pid))
            
            btn_del = QPushButton("Xóa")
            btn_del.setObjectName("btn_delete") # Ăn style màu đỏ
            btn_del.clicked.connect(lambda checked=False, pid=p.id: self.on_delete_callback(pid))
            
            action_layout.addWidget(btn_edit)
            action_layout.addWidget(btn_del)
            self.setCellWidget(row, 4, action_widget)