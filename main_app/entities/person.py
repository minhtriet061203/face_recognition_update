from dataclasses import dataclass
from typing import Optional

@dataclass
class Person:
    """Thực thể đại diện cho một người trong hệ thống"""
    id: str
    name: str
    birthday: Optional[str] = None
    citizen_id: Optional[str] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    avatar_path: Optional[str] = None
    face_folder: Optional[str] = None
    created_at: Optional[str] = None