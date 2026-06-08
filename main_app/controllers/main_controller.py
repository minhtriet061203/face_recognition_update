"""
main_controller.py
------------------
Thay đổi duy nhất so với bản cũ:
  - Truyền face_ctrl vào PeopleController để nó có thể gọi rebuild_index().
  - Bỏ import cosine_similarity (không còn dùng trực tiếp ở đây).
"""

from PySide6.QtCore import QObject
from PySide6.QtWidgets import QMessageBox, QFileDialog
from main_app.controllers.camera_controller import CameraController
from main_app.controllers.face_controller import FaceController
from main_app.controllers.people_controller import PeopleController
from main_app.database.people_db import PeopleDB
from main_app.threads.thread_process import ProcessThread
from main_app.threads.thread_stream import StreamThread
from main_app.views.people_view import PeopleView
from main_app.views.widgets.person_dialog import PersonDialog
from main_app.entities.person import Person
from main_app.utils.path_utils import get_person_face_dir
import os
import shutil
import cv2


class MainController(QObject):
    def __init__(self, main_window):
        super().__init__()
        self.view = main_window
        self.db   = PeopleDB()

        self.face_ctrl   = FaceController()
        # Truyền face_ctrl để PeopleController có thể gọi rebuild_index()
        self.people_ctrl = PeopleController(
            self.db,
            self.face_ctrl.encoding_store,
            self.face_ctrl.get_engine(),
            face_ctrl=self.face_ctrl,
        )
        self.cam_ctrl = CameraController()

        self.people_view = PeopleView(
            on_search=self.handle_search,
            on_add=self.handle_add_person,
            on_delete=self.handle_delete_person,
            on_edit=self.handle_edit_person,
            on_import=self.handle_bulk_import,
        )
        self.view.set_people_view(self.people_view)

        self.process_thread = ProcessThread(
            self.face_ctrl.get_engine(),
            self.face_ctrl.get_recognition_service(),
        )
        self.stream_thread = StreamThread()
        self.stream_thread.person_db = self.db

        # Kết nối signal/slot
        self.cam_ctrl.capture_thread.frame_captured.connect(self.process_thread.update_frame)
        self.cam_ctrl.capture_thread.frame_captured.connect(self.stream_thread.update_frame)
        self.process_thread.recognition_result.connect(self.stream_thread.update_results)
        self.stream_thread.stream_ready.connect(self.view.update_camera_display)
        self.process_thread.recognition_result.connect(self.handle_recognition_result)

        # AI FPS: số frame xử lý nhận diện trong 1 giây
        self.process_thread.fps_updated.connect(self.stream_thread.set_ai_fps)

        self.refresh_people_table()
        self.start_system()

    # ------------------------------------------------------------------
    def start_system(self):
        self.cam_ctrl.start_camera()
        self.process_thread.start()
        self.stream_thread.start()

    def stop_system(self):
        self.cam_ctrl.stop_camera()
        self.process_thread.stop()
        self.stream_thread.stop()

    # ------------------------------------------------------------------
    def handle_recognition_result(self, results):
        if not results:
            self.view.live_view.clear_person()
            return
        best = max(results, key=lambda x: x.similarity)
        if best.status == "Recognized" and best.person_id != "Unknown":
            person = self.db.get_person_by_id(best.person_id)
            if person:
                self.view.live_view.update_person(person, best.similarity, best.timestamp)
                return
        self.view.live_view.clear_person()

    def handle_search(self, keyword):
        people = self.people_ctrl.get_people_list(keyword=keyword)
        self.people_view.refresh_table(people)

    # ------------------------------------------------------------------
    # Chống trùng khuôn mặt — dùng FAISS qua recognition_service
    # ------------------------------------------------------------------
    def check_duplicate_face(self, image_paths):
        if not image_paths:
            return False, None
        img = cv2.imread(image_paths[0])
        if img is None:
            return False, None
        faces = self.face_ctrl.get_engine().detect_and_embed(img)
        if not faces:
            return False, None
        test_emb = faces[0]['embedding']
        # Dùng FAISS với ngưỡng cao hơn (0.80) để phát hiện trùng lặp
        person_id, sim = self.face_ctrl.get_recognition_service()._faiss.search(test_emb)
        # Tạm ghi đè ngưỡng để kiểm tra dup (0.80)
        if sim >= 0.80 and person_id is not None:
            return True, person_id
        return False, None

    # ------------------------------------------------------------------
    def handle_add_person(self):
        dialog = PersonDialog(self.view, self.cam_ctrl)

        def on_save():
            data = dialog.get_data()
            if not data['id'] or not data['name'] or not data['image_paths']:
                return
            if self.db.get_person_by_id(data['id']):
                QMessageBox.warning(self.view, "Lỗi", "ID này đã tồn tại!")
                return

            is_dup, dup_id = self.check_duplicate_face(data['image_paths'])
            if is_dup:
                p_old = self.db.get_person_by_id(dup_id)
                ans = QMessageBox.question(
                    self.view, "Cảnh báo",
                    f"Khuôn mặt này rất giống {p_old.name} (ID: {dup_id}).\nVẫn thêm mới?",
                    QMessageBox.Yes | QMessageBox.No,
                )
                if ans == QMessageBox.No:
                    return

            try:
                face_folder = get_person_face_dir(data['id'], data['name'])
                copied = []
                for idx, p in enumerate(data['image_paths']):
                    dest = os.path.join(face_folder, f"face_{idx}.jpg")
                    shutil.copy(p, dest)
                    copied.append(dest)

                avatar_path = os.path.join("resources/data/avatars", f"{data['id']}.jpg")
                shutil.copy(copied[0], avatar_path)

                new_person = Person(
                    id=data['id'], name=data['name'],
                    birthday=data['birthday'], citizen_id=data['citizen_id'],
                    gender=data['gender'], phone=data['phone'],
                    avatar_path=avatar_path, face_folder=face_folder,
                )
                if self.people_ctrl.add_person(new_person, copied):
                    self.refresh_people_table()
                    dialog.accept()
            except Exception as e:
                print(f"❌ Lỗi thêm người: {e}")

        dialog.btn_save.clicked.connect(on_save)
        dialog.exec()

    def handle_edit_person(self, person_id):
        person = self.db.get_person_by_id(person_id)
        if not person:
            return
        dialog = PersonDialog(self.view, self.cam_ctrl, person=person)

        def on_save():
            data = dialog.get_data()
            updated = Person(
                id=person.id, name=data['name'],
                birthday=data['birthday'], citizen_id=data['citizen_id'],
                gender=data['gender'], phone=data['phone'],
                avatar_path=person.avatar_path, face_folder=person.face_folder,
            )
            new_images = []
            if data['image_paths']:
                for idx, p in enumerate(data['image_paths']):
                    if not p.startswith("resources/data/known_faces"):
                        dest = os.path.join(person.face_folder, f"extra_{idx}.jpg")
                        shutil.copy(p, dest)
                        new_images.append(dest)
            self.people_ctrl.update_person_data(updated, new_images)
            self.refresh_people_table()
            dialog.accept()

        dialog.btn_save.clicked.connect(on_save)
        dialog.exec()

    def handle_bulk_import(self):
        folder = QFileDialog.getExistingDirectory(self.view, "Chọn thư mục import")
        if not folder:
            return
        count = self.people_ctrl.bulk_import(folder)
        QMessageBox.information(self.view, "Hoàn tất", f"Đã import {count} người!")
        self.refresh_people_table()

    def handle_delete_person(self, person_id):
        person = self.db.get_person_by_id(person_id)
        if person:
            self.people_ctrl.remove_person(person_id)
            try:
                if person.face_folder and os.path.exists(person.face_folder):
                    shutil.rmtree(person.face_folder)
            except Exception:
                pass
            self.refresh_people_table()

    def refresh_people_table(self):
        people = self.people_ctrl.get_people_list()
        self.people_view.refresh_table(people)