import os
import cv2
import numpy as np
from main_app.entities.person import Person
from main_app.services.face_engine import FaceEngine
from main_app.database.people_db import PeopleDB
from main_app.database.encoding_store import EncodingStore

class RegisterService:
    def __init__(self, db: PeopleDB, store: EncodingStore, engine: FaceEngine):
        self.db = db
        self.store = store
        self.engine = engine

    def _calculate_avg_embedding(self, image_paths):
        """Hàm hỗ trợ tính embedding trung bình từ một danh sách ảnh"""
        embeddings = []
        for img_path in image_paths:
            img = cv2.imread(img_path)
            if img is None: continue
            faces = self.engine.detect_and_embed(img)
            if faces:
                best_face = max(faces, key=lambda x: (x['bbox'][2]-x['bbox'][0])*(x['bbox'][3]-x['bbox'][1]))
                embeddings.append(best_face['embedding'])
        
        if not embeddings: return None
        avg_emb = np.mean(embeddings, axis=0)
        norm = np.linalg.norm(avg_emb)
        return avg_emb / norm if norm > 0 else avg_emb

    def register_new_person(self, person: Person, face_images: list):
        """Đăng ký người mới với nhiều ảnh"""
        self.db.add_person(person)
        avg_emb = self._calculate_avg_embedding(face_images)
        if avg_emb is not None:
            self.store.update_embedding(person.id, avg_emb)
            return True
        return False

    def update_person_data(self, person: Person, new_images: list = None):
        """Cập nhật thông tin và bổ sung ảnh cho người cũ"""
        self.db.update_person(person)
        if new_images:
            all_images = []
            if person.face_folder and os.path.exists(person.face_folder):
                all_images = [os.path.join(person.face_folder, f) for f in os.listdir(person.face_folder) 
                              if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            all_images.extend(new_images)
            avg_emb = self._calculate_avg_embedding(all_images)
            if avg_emb is not None:
                self.store.update_embedding(person.id, avg_emb)
        return True

    def bulk_import(self, root_folder):
        """Import hàng loạt từ folder: folder_con -> ID_Name"""
        imported_count = 0
        subfolders = [f.path for f in os.scandir(root_folder) if f.is_dir()]
        for folder in subfolders:
            folder_name = os.path.basename(folder)
            if '_' not in folder_name: continue
            try:
                pid, name = folder_name.split('_', 1)
                if self.db.get_person_by_id(pid): continue
                images = [os.path.join(folder, f) for f in os.listdir(folder) 
                          if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
                if not images: continue
                person = Person(id=pid, name=name, face_folder=folder, created_at=None)
                self.db.add_person(person)
                avg_emb = self._calculate_avg_embedding(images)
                if avg_emb is not None:
                    self.store.update_embedding(pid, avg_emb)
                    imported_count += 1
            except Exception as e:
                print(f"❌ Lỗi import {folder_name}: {e}")
        return imported_count

    def rebuild_recognition_data(self, embedding_service):
        people = self.db.get_all_people()
        new_encodings = {}
        for person in people:
            if person.face_folder and os.path.exists(person.face_folder):
                images = [os.path.join(person.face_folder, f) for f in os.listdir(person.face_folder) 
                          if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
                person_embeddings = []
                for img_path in images:
                    emb = embedding_service.extract_embedding_from_image(img_path)
                    if emb is not None: person_embeddings.append(emb)
                if person_embeddings:
                    avg_emb = np.mean(person_embeddings, axis=0)
                    norm = np.linalg.norm(avg_emb)
                    if norm > 0: avg_emb = avg_emb / norm
                    new_encodings[person.id] = avg_emb
        self.store.encodings = new_encodings
        self.store.save_encodings()
        return len(new_encodings)