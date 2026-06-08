import os
import cv2
import numpy as np
from insightface.app import FaceAnalysis


class FaceEngine:
    def __init__(self):
        self.model_root = os.path.join("resources", "weights", "insightface")

        try:
            if os.path.exists(os.path.join(self.model_root, "buffalo_l")):
                print(f"📂 Tìm thấy model local tại: {self.model_root}")
                root_path = os.path.abspath(self.model_root)
                self.app = FaceAnalysis(name='buffalo_l', root=root_path,
                                        providers=['CPUExecutionProvider'])
            else:
                print("ℹ️ Không tìm thấy model local, dùng cache hệ thống")
                self.app = FaceAnalysis(name='buffalo_l',
                                        providers=['CPUExecutionProvider'])

            self.app.prepare(ctx_id=0, det_size=(320, 320))
            print("✅ FaceEngine: Đã khởi tạo thành công.")
        except Exception as e:
            print(f"❌ LỖI KHI KHỞI TẠO AI: {str(e)}")
            self.app = None

    # ------------------------------------------------------------------
    # POSE
    # ------------------------------------------------------------------
    def get_pose(self, face):
        """
        Lấy Yaw, Pitch, Roll từ face object của InsightFace.

        InsightFace buffalo_l đã tích hợp sẵn pose estimator (RetinaFace).
        face.pose trả về array [yaw, pitch, roll] theo độ — chính xác hơn
        nhiều so với tự tính từ 5 keypoints bằng hằng số cố định.

        Fallback: nếu model cũ không có face.pose, dùng keypoints để ước tính.
        """
        # --- Ưu tiên: dùng pose có sẵn từ InsightFace ---
        if hasattr(face, 'pose') and face.pose is not None:
        # InsightFace buffalo_l trả về thứ tự: [pitch, yaw, roll]
            pitch, yaw, roll = float(face.pose[0]), float(face.pose[1]), float(face.pose[2])
            return yaw, pitch, roll

        return self._estimate_pose_from_kps(face.kps)

    def _estimate_pose_from_kps(self, kps):
        """
        Ước tính pose từ 5 keypoints khi face.pose không có sẵn.
        Dùng tỷ lệ khoảng cách chuẩn hóa thay vì hằng số cố định.

        Thứ tự keypoints InsightFace:
          0: left_eye, 1: right_eye, 2: nose, 3: left_mouth, 4: right_mouth
        """
        left_eye   = kps[0]
        right_eye  = kps[1]
        nose       = kps[2]
        left_mouth = kps[3]
        right_mouth = kps[4]

        # --- Roll: góc nghiêng của đường nối 2 mắt ---
        d_eye = right_eye - left_eye
        roll = np.degrees(np.arctan2(d_eye[1], d_eye[0]))

        # --- Yaw: tỷ lệ khoảng cách mũi đến 2 mắt ---
        eye_dist = np.linalg.norm(d_eye)
        dist_l = np.linalg.norm(nose - left_eye)
        dist_r = np.linalg.norm(nose - right_eye)
        # Chuẩn hóa theo eye_dist để không phụ thuộc kích thước khuôn mặt
        if eye_dist > 1e-6:
            yaw = np.degrees(np.arctan2(dist_l - dist_r, eye_dist))
        else:
            yaw = 0.0

        # --- Pitch: tỷ lệ mũi/miệng so với eye_dist (thay hằng số 50) ---
        eye_center   = (left_eye + right_eye) / 2
        mouth_center = (left_mouth + right_mouth) / 2
        face_height  = np.linalg.norm(mouth_center - eye_center)  # thước đo thực tế
        dist_nose_eye   = np.linalg.norm(nose - eye_center)
        dist_nose_mouth = np.linalg.norm(nose - mouth_center)
        if face_height > 1e-6:
            pitch = np.degrees(np.arctan2(dist_nose_eye - dist_nose_mouth, face_height))
        else:
            pitch = 0.0

        return yaw, pitch, roll

    # ------------------------------------------------------------------
    # DETECT & EMBED
    # ------------------------------------------------------------------
    def detect_and_embed(self, frame):
        """
        Quy trình: Detect → Lấy Pose → Filter Pose → Trích Embedding
        Chỉ trả về khuôn mặt nhìn thẳng (frontal) để đảm bảo chất lượng.
        """
        if self.app is None:
            print("⚠️ FaceEngine chưa được khởi tạo!")
            return []

        try:
            faces = self.app.get(frame)
            if not faces:
                return []

            results = []
            for face in faces:
                yaw, pitch, roll = self.get_pose(face)

                print(f"🔍 Pose → Yaw={yaw:6.1f}°  Pitch={pitch:6.1f}°  Roll={roll:6.1f}°")

                # Ngưỡng lọc: chỉ giữ khuôn mặt gần nhìn thẳng
                if abs(yaw) > 45 or abs(pitch) > 30 or abs(roll) > 30:
                    print(f"   ⚠️ BỎ QUA (quá nghiêng)")
                    continue

                print("   ✅ ĐẠT CHUẨN — trích embedding...")
                results.append({
                    'bbox':      face.bbox.astype(int),
                    'embedding': face.embedding,
                    'kps':       face.kps,
                    'pose':      (yaw, pitch, roll),
                })

            return results

        except Exception as e:
            print(f"❌ Lỗi detect_and_embed: {e}")
            return []

    def get_best_face(self, frame):
        """Lấy khuôn mặt lớn nhất — dùng khi đăng ký người mới."""
        faces = self.detect_and_embed(frame)
        if not faces:
            return None
        return max(faces, key=lambda x: (
            (x['bbox'][2] - x['bbox'][0]) * (x['bbox'][3] - x['bbox'][1])
        ))