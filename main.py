import sys
import os
from PySide6.QtWidgets import QApplication
from main_app.views.main_window import MainWindow
from main_app.controllers.main_controller import MainController
from main_app.utils.path_utils import ensure_project_dirs

def main():
    # 1. Đảm bảo các thư mục data tồn tại
    ensure_project_dirs()

    # 2. Khởi tạo ứng dụng PySide6
    app = QApplication(sys.argv)
    app.setApplicationName("Face Recognition AI")

    # 3. Khởi tạo Giao diện chính
    window = MainWindow()
    
    # 4. Khởi tạo Controller để điều phối logic (DI - Dependency Injection)
    # Controller sẽ nắm giữ window và kết nối mọi luồng xử lý
    controller = MainController(window)

    # 5. Hiển thị cửa sổ
    window.show()

    # 6. Chạy vòng lặp sự kiện
    sys.exit(app.exec())

if __name__ == "__main__":
    main()