import numpy as np

def cosine_similarity(vec1, vec2):
    """Tính toán độ tương đồng cosine giữa hai vector"""
    # Chuẩn hóa vector để tính dot product chính xác
    v1 = vec1 / np.linalg.norm(vec1)
    v2 = vec2 / np.linalg.norm(vec2)
    return np.dot(v1, v2)