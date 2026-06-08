import os
from resources.config.settings import BASE_DATA_DIR, KNOWN_FACES_DIR, AVATAR_DIR

def ensure_project_dirs():
    """Tạo các thư mục dữ liệu cần thiết nếu chưa tồn tại"""
    dirs = [BASE_DATA_DIR, KNOWN_FACES_DIR, AVATAR_DIR]
    for d in dirs:
        if not os.path.exists(d):
            os.makedirs(d)

def get_person_face_dir(person_id, name):
    """Tạo đường dẫn thư mục lưu ảnh mặt cho một người"""
    folder_name = f"{person_id}_{name.replace(' ', '_')}"
    path = os.path.join(KNOWN_FACES_DIR, folder_name)
    if not os.path.exists(path):
        os.makedirs(path)
    return path