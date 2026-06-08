import pickle
import os
from typing import Dict
import numpy as np
from resources.config.settings import ENCODING_PATH

class EncodingStore:
    """Quản lý lưu trữ vector khuôn mặt bằng Dictionary chuẩn"""
    def __init__(self):
        self.encodings: Dict[str, np.ndarray] = {}
        self.load_encodings()

    def load_encodings(self):
        if os.path.exists(ENCODING_PATH):
            try:
                with open(ENCODING_PATH, 'rb') as f:
                    data = pickle.load(f)
                    # Đảm bảo data là một dictionary {id: vector}
                    if isinstance(data, dict):
                        self.encodings = data
                    else:
                        print("⚠️ Định dạng file encodings.pkl không hợp lệ, khởi tạo mới.")
                        self.encodings = {}
                print(f"✅ Load thành công {len(self.encodings)} khuôn mặt.")
            except Exception as e:
                print(f"❌ Lỗi load encodings: {e}")
                self.encodings = {}

    def save_encodings(self):
        try:
            with open(ENCODING_PATH, 'wb') as f:
                # Lưu trực tiếp dictionary {id: numpy_array}
                pickle.dump(self.encodings, f)
        except Exception as e:
            print(f"❌ Lỗi save encodings: {e}")

    def update_embedding(self, person_id: str, embedding: np.ndarray):
        # Đảm bảo embedding là numpy array float32
        self.encodings[person_id] = np.array(embedding, dtype='float32')
        self.save_encodings()

    def remove_embedding(self, person_id: str):
        if person_id in self.encodings:
            del self.encodings[person_id]
            self.save_encodings()

    def get_all_embeddings(self) -> Dict[str, np.ndarray]:
        return self.encodings