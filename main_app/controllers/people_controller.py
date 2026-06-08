"""
people_controller.py
--------------------
Điều phối quản lý thông tin người và đăng ký khuôn mặt.

Thêm: gọi face_ctrl.rebuild_index() sau mỗi thay đổi để FAISS luôn đồng bộ.
"""

from PySide6.QtCore import QObject, Signal
from main_app.database.people_db import PeopleDB
from main_app.services.face_engine import FaceEngine
from main_app.services.register_service import RegisterService
from main_app.services.embedding_service import EmbeddingService


class PeopleController(QObject):
    data_changed = Signal()

    def __init__(self, db: PeopleDB, store, engine: FaceEngine, face_ctrl=None):
        super().__init__()
        self.db               = db
        self.store            = store
        self.engine           = engine
        self.face_ctrl        = face_ctrl          # để gọi rebuild_index()
        self.register_service = RegisterService(self.db, self.store, self.engine)
        self.embedding_service = EmbeddingService(self.engine)

    def _rebuild(self) -> None:
        """Rebuild FAISS index sau khi dữ liệu thay đổi."""
        if self.face_ctrl is not None:
            self.face_ctrl.rebuild_index()

    # ------------------------------------------------------------------
    def add_person(self, person, face_images) -> bool:
        success = self.register_service.register_new_person(person, face_images)
        if success:
            self._rebuild()
            self.data_changed.emit()
        return success

    def remove_person(self, person_id: str) -> None:
        self.db.delete_person(person_id)
        self.store.remove_embedding(person_id)
        self._rebuild()
        self.data_changed.emit()

    def update_person_data(self, person, new_images=None) -> bool:
        success = self.register_service.update_person_data(person, new_images)
        if success:
            self._rebuild()
            self.data_changed.emit()
        return success

    def get_people_list(self, keyword=None):
        if keyword:
            return self.db.search_people(keyword)
        return self.db.get_all_people()

    def get_person_info(self, person_id):
        return self.db.get_person_by_id(person_id)

    def bulk_import(self, root_folder) -> int:
        count = self.register_service.bulk_import(root_folder)
        if count > 0:
            self._rebuild()
            self.data_changed.emit()
        return count

    def rebuild_all_embeddings(self) -> int:
        count = self.register_service.rebuild_recognition_data(self.embedding_service)
        self._rebuild()
        self.data_changed.emit()
        return count