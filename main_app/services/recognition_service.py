"""
recognition_service.py
-----------------------
Dịch vụ nhận diện khuôn mặt dùng FAISS thay vì vòng lặp cosine thủ công.

Thay đổi so với bản cũ:
  - Không còn for-loop O(n) qua toàn bộ embeddings.
  - FaissIndex.search() xử lý Inner Product search đã normalize → kết quả
    tương đương cosine similarity nhưng nhanh hơn nhiều khi DB lớn.
  - Gọi rebuild_index() sau mỗi lần thêm/xóa/sửa người để index đồng bộ.
"""

import numpy as np
from typing import Optional, Tuple

from main_app.database.encoding_store import EncodingStore
from main_app.services.faiss_index import FaissIndex
from resources.config.settings import SIMILARITY_THRESHOLD


class RecognitionService:
    """So khớp embedding khuôn mặt với dữ liệu đã lưu qua FAISS."""

    def __init__(self, encoding_store: EncodingStore):
        self.encoding_store = encoding_store

        # Khởi tạo FAISS index và build ngay từ dữ liệu hiện có
        self._faiss = FaissIndex(dim=512, threshold=SIMILARITY_THRESHOLD)
        self.rebuild_index()

    # ------------------------------------------------------------------
    # Index management
    # ------------------------------------------------------------------
    def rebuild_index(self) -> None:
        """
        Đồng bộ FAISS index với EncodingStore.
        Gọi sau mỗi lần thêm / xóa / cập nhật embedding.
        """
        all_embeddings = self.encoding_store.get_all_embeddings()
        self._faiss.rebuild(all_embeddings)

    # ------------------------------------------------------------------
    # Recognition
    # ------------------------------------------------------------------
    def identify_face(self, current_embedding: np.ndarray) -> Tuple[Optional[str], float]:
        """
        Nhận diện khuôn mặt bằng FAISS Inner Product search.

        Returns:
            (person_id, similarity) nếu tìm thấy vượt ngưỡng.
            (None, similarity)      nếu không nhận ra.
        """
        return self._faiss.search(current_embedding)