from dataclasses import dataclass
from typing import List
import numpy as np

@dataclass
class RecognitionResult:
    """Kết quả nhận diện cho một khuôn mặt trong một frame"""
    bbox: List[int]      # [x1, y1, x2, y2]
    person_id: str       # ID người hoặc "Unknown"
    name: str            # Tên người hoặc "Unknown"
    similarity: float    # Độ tương đồng
    status: str          # "Recognized" hoặc "Unknown"
    timestamp: str       # Thời gian nhận diện