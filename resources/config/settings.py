import os

# Cấu hình Camera
CAMERA_ID = 0 #"rtsp://root:Atin%40123@192.168.82.134/axis-media/media.amp"
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720

# Cấu hình AI & Xử lý
PROCESS_EVERY = 3  # Cứ mỗi 3 frame thì xử lý AI một lần
SIMILARITY_THRESHOLD = 0.45  # Ngưỡng cosine similarity

# Đường dẫn dữ liệu (Nằm trong resources/data)
BASE_DATA_DIR = os.path.join("resources", "data")
DB_PATH = os.path.join(BASE_DATA_DIR, "people.db")
ENCODING_PATH = os.path.join(BASE_DATA_DIR, "encodings.pkl")
KNOWN_FACES_DIR = os.path.join(BASE_DATA_DIR, "known_faces")
AVATAR_DIR = os.path.join(BASE_DATA_DIR, "avatars")

# Cấu hình giao diện
APP_NAME = "Hệ Thống Nhận Diện Khuôn Mặt AI"
STYLE_SHEET_PATH = os.path.join("resources", "styles", "style.qss")