"""
face_controller.py
------------------
Điều phối các dịch vụ AI và quản lý FAISS index.

Thêm rebuild_index() để PeopleController gọi sau mỗi thay đổi dữ liệu,
đảm bảo FAISS luôn đồng bộ với EncodingStore.
"""

from PySide6.QtCore import QObject
from main_app.services.face_engine import FaceEngine
from main_app.services.recognition_service import RecognitionService
from main_app.database.encoding_store import EncodingStore


class FaceController(QObject):
    """Điều phối FaceEngine, RecognitionService (FAISS) và EncodingStore."""

    def __init__(self):
        super().__init__()
        self.encoding_store      = EncodingStore()
        self.face_engine         = FaceEngine()
        self.recognition_service = RecognitionService(self.encoding_store)
        # FAISS index đã được build trong RecognitionService.__init__()

    def reload_embeddings(self) -> None:
        """Load lại encodings.pkl từ disk rồi rebuild FAISS index."""
        self.encoding_store.load_encodings()
        self.recognition_service.rebuild_index()

    def rebuild_index(self) -> None:
        """Rebuild FAISS index từ dữ liệu hiện tại trong EncodingStore."""
        self.recognition_service.rebuild_index()

    def get_engine(self) -> FaceEngine:
        return self.face_engine

    def get_recognition_service(self) -> RecognitionService:
        return self.recognition_service