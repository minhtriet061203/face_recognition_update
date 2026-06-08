"""
faiss_index.py
--------------
Wrapper quản lý FAISS Index cho tìm kiếm embedding khuôn mặt.

Thay thế vòng lặp cosine O(n) bằng FAISS Inner Product search O(log n).
Cosine similarity = Inner Product khi vector đã được L2-normalize.

Cách dùng:
    index = FaissIndex()
    index.rebuild(encoding_store.get_all_embeddings())   # khi khởi động / data thay đổi
    person_id, similarity = index.search(embedding)
"""

import numpy as np
import faiss
from typing import Dict, Optional, Tuple


class FaissIndex:
    def __init__(self, dim: int = 512, threshold: float = 0.45):
        """
        Args:
            dim:       Chiều embedding của model (InsightFace buffalo_l = 512).
            threshold: Ngưỡng cosine similarity để nhận diện.
        """
        self.dim = dim
        self.threshold = threshold

        # FAISS IndexFlatIP: tìm kiếm Inner Product (= cosine khi đã normalize)
        self._index = faiss.IndexFlatIP(dim)

        # Map từ vị trí trong index → person_id
        self._id_map: list[str] = []

    # ------------------------------------------------------------------
    # Rebuild / Update
    # ------------------------------------------------------------------
    def rebuild(self, embeddings: Dict[str, np.ndarray]) -> None:
        """
        Xây dựng lại toàn bộ index từ dictionary {person_id: embedding}.
        Gọi khi: khởi động, thêm/xóa/sửa người.
        """
        self._index.reset()
        self._id_map = []

        if not embeddings:
            return

        ids = list(embeddings.keys())
        vecs = np.stack([embeddings[k] for k in ids]).astype('float32')

        # L2-normalize để Inner Product = Cosine Similarity
        faiss.normalize_L2(vecs)

        self._index.add(vecs)
        self._id_map = ids
        print(f"✅ FaissIndex: rebuild với {len(ids)} người.")

    def add_or_update(self, person_id: str, embedding: np.ndarray) -> None:
        """
        Thêm hoặc cập nhật embedding của một người.
        FAISS FlatIP không hỗ trợ update in-place nên rebuild nhanh hơn.
        Gọi rebuild() từ bên ngoài sau khi EncodingStore.update_embedding().
        """
        # Chỉ là gợi nhớ — caller nên gọi rebuild() sau khi thay đổi store
        pass

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------
    def search(self, embedding: np.ndarray) -> Tuple[Optional[str], float]:
        """
        Tìm người giống nhất với embedding đầu vào.

        Returns:
            (person_id, similarity) nếu vượt ngưỡng, else (None, similarity)
        """
        if self._index.ntotal == 0:
            return None, 0.0

        vec = np.array(embedding, dtype='float32').reshape(1, -1)
        faiss.normalize_L2(vec)  # normalize trước khi search

        # k=1: chỉ lấy 1 kết quả gần nhất
        distances, indices = self._index.search(vec, k=1)

        sim = float(distances[0][0])
        idx = int(indices[0][0])

        if idx < 0 or idx >= len(self._id_map):
            return None, 0.0

        person_id = self._id_map[idx]

        if sim >= self.threshold:
            return person_id, sim
        return None, sim

    # ------------------------------------------------------------------
    # Info
    # ------------------------------------------------------------------
    @property
    def size(self) -> int:
        return self._index.ntotal