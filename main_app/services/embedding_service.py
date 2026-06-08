import cv2
import os
import numpy as np
from typing import List, Tuple
from main_app.services.face_engine import FaceEngine
from resources.config.settings import KNOWN_FACES_DIR

class EmbeddingService:
    """Dịch vụ xử lý việc tạo embedding từ các ảnh lưu trong known_faces"""
    def __init__(self, face_engine: FaceEngine):
        self.face_engine = face_engine

    def extract_embedding_from_image(self, image_path: str):
        """Trích xuất embedding từ một file ảnh đơn lẻ"""
        img = cv2.imread(image_path)
        if img is None:
            return None
        
        faces = self.face_engine.detect_and_embed(img)
        if not faces:
            return None
        
        # Lấy khuôn mặt lớn nhất trong ảnh để đảm bảo chất lượng embedding
        best_face = max(faces, key=lambda x: (x['bbox'][2] - x['bbox'][0]) * (x['bbox'][3] - x['bbox'][1]))
        return best_face['embedding']

    def build_all_embeddings(self, people_list) -> List[Tuple[str, np.ndarray]]:
        """Quét toàn bộ folder known_faces để xây dựng lại danh sách embedding cho hệ thống"""
        all_embeddings = []
        for person in people_list:
            if person.face_folder and os.path.exists(person.face_folder):
                # Tìm tất cả ảnh hợp lệ trong folder của người đó
                images = [os.path.join(person.face_folder, f) for f in os.listdir(person.face_folder) 
                          if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
                
                for img_path in images:
                    emb = self.extract_embedding_from_image(img_path)
                    if emb is not None:
                        all_embeddings.append((person.id, emb))
                        # Lấy ảnh đầu tiên hợp lệ là đủ để định danh
                        break 
        return all_embeddings