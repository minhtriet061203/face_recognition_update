import sqlite3
from typing import List, Optional
from resources.config.settings import DB_PATH
from main_app.entities.person import Person

class PeopleDB:
    """Quản lý cơ sở dữ liệu SQLite cho thông tin cá nhân"""
    def __init__(self):
        # check_same_thread=False cho phép truy cập DB từ các QThread khác nhau
        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.init_db()

    def init_db(self):
        """Khởi tạo bảng people nếu chưa tồn tại"""
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS people (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                birthday TEXT,
                citizen_id TEXT,
                gender TEXT,
                phone TEXT,
                avatar_path TEXT,
                face_folder TEXT,
                created_at TEXT
            )
        ''')
        self.conn.commit()

    def add_person(self, person: Person):
        """Thêm người mới vào database"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO people (id, name, birthday, citizen_id, gender, phone, avatar_path, face_folder, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (person.id, person.name, person.birthday, person.citizen_id, 
              person.gender, person.phone, person.avatar_path, person.face_folder, person.created_at))
        self.conn.commit()

    def update_person(self, person: Person):
        """Cập nhật thông tin người"""
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE people SET name=?, birthday=?, citizen_id=?, gender=?, phone=?, avatar_path=?, face_folder=?
            WHERE id=?
        ''', (person.name, person.birthday, person.citizen_id, person.gender, 
              person.phone, person.avatar_path, person.face_folder, person.id))
        self.conn.commit()

    def delete_person(self, person_id: str):
        """Xóa người khỏi database"""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM people WHERE id=?', (person_id,))
        self.conn.commit()

    def get_all_people(self) -> List[Person]:
        """Lấy toàn bộ danh sách người"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM people')
        rows = cursor.fetchall()
        return [Person(*row) for row in rows]

    def get_person_by_id(self, person_id: str) -> Optional[Person]:
        """Tìm người theo ID"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM people WHERE id=?', (person_id,))
        row = cursor.fetchone()
        return Person(*row) if row else None

    def search_people(self, keyword: str) -> List[Person]:
        """Tìm kiếm người theo tên hoặc CCCD"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM people WHERE name LIKE ? OR citizen_id LIKE ?', 
                       (f'%{keyword}%', f'%{keyword}%'))
        return [Person(*row) for row in cursor.fetchall()]