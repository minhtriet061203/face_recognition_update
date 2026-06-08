"""
face_engine.py
--------------
Stack:
  - MediaPipe FaceDetector  (Tasks API) → detect bbox
  - MediaPipe FaceLandmarker(Tasks API) → 478 landmarks → pose + 5 điểm align
  - ArcFace ONNX                        → embedding 512-dim

Model files cần có:
  resources/weights/mediapipe/blaze_face_short_range.tflite
  resources/weights/mediapipe/face_landmarker.task
  resources/weights/arcface/w600k_r50.onnx
    hoặc ~/.insightface/models/buffalo_l/w600k_r50.onnx
"""

import os
import cv2
import numpy as np
import onnxruntime as ort
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks.python.core import base_options as mp_base


# ---------------------------------------------------------------------------
# 5 điểm chuẩn ArcFace 112x112
# ---------------------------------------------------------------------------
ARCFACE_SRC = np.array([
    [38.2946, 51.6963],
    [73.5318, 51.5014],
    [56.0252, 71.7366],
    [41.5493, 92.3655],
    [70.7299, 92.2041],
], dtype=np.float32)


def _norm_crop(img: np.ndarray, landmark: np.ndarray, image_size: int = 112):
    """Crop + align khuôn mặt về 112x112 chuẩn ArcFace."""
    from skimage.transform import SimilarityTransform
    tform = SimilarityTransform()
    tform.estimate(landmark, ARCFACE_SRC * image_size / 112)
    M = tform.params[0:2]
    return cv2.warpAffine(img, M, (image_size, image_size), borderValue=0.0)


class FaceEngine:
    def __init__(self):
        self._detector   = self._load_detector()
        self._landmarker = self._load_landmarker()
        self._arcface    = self._load_arcface()
        print("✅ FaceEngine (MediaPipe Tasks + ArcFace ONNX): Đã khởi tạo.")

    # ------------------------------------------------------------------
    # Load models
    # ------------------------------------------------------------------
    def _load_detector(self):
        path = os.path.join("resources", "weights", "mediapipe",
                            "blaze_face_short_range.tflite")
        if not os.path.exists(path):
            print(f"⚠️  Không tìm thấy: {path}")
            return None

        options = mp_vision.FaceDetectorOptions(
            base_options=mp_base.BaseOptions(model_asset_path=path),
            running_mode=mp_vision.RunningMode.IMAGE,
            min_detection_confidence=0.6,
        )
        det = mp_vision.FaceDetector.create_from_options(options)
        print(f"✅ FaceDetector loaded.")
        return det

    def _load_landmarker(self):
        path = os.path.join("resources", "weights", "mediapipe",
                            "face_landmarker.task")
        if not os.path.exists(path):
            print(f"⚠️  Không tìm thấy: {path}")
            return None

        options = mp_vision.FaceLandmarkerOptions(
            base_options=mp_base.BaseOptions(model_asset_path=path),
            running_mode=mp_vision.RunningMode.IMAGE,
            num_faces=10,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
        )
        lm = mp_vision.FaceLandmarker.create_from_options(options)
        print(f"✅ FaceLandmarker loaded.")
        return lm

    def _load_arcface(self):
        local = os.path.join("resources", "weights", "arcface", "w600k_r50.onnx")
        cache = os.path.join(os.path.expanduser("~"), ".insightface",
                             "models", "buffalo_l", "w600k_r50.onnx")

        if os.path.exists(local):
            path = local
            print(f"📂 ArcFace: model local → {local}")
        elif os.path.exists(cache):
            path = cache
            print(f"📂 ArcFace: cache insightface → {cache}")
        else:
            print("⚠️  Không tìm thấy w600k_r50.onnx!")
            print("   Chạy lệnh để tải:")
            print("   python -c \"from insightface.app import FaceAnalysis; "
                  "FaceAnalysis(name='buffalo_l').prepare(ctx_id=0)\"")
            return None

        sess = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
        print("✅ ArcFace ONNX loaded.")
        return sess

    # ------------------------------------------------------------------
    # Pose từ 5 landmarks
    # ------------------------------------------------------------------
    def _get_pose(self, lm5: np.ndarray):
        """
        Tính Yaw/Pitch/Roll từ 5 điểm:
          0=left_eye, 1=right_eye, 2=nose, 3=left_mouth, 4=right_mouth
        """
        left_eye    = lm5[0]
        right_eye   = lm5[1]
        nose        = lm5[2]
        left_mouth  = lm5[3]
        right_mouth = lm5[4]

        d_eye    = right_eye - left_eye
        eye_dist = np.linalg.norm(d_eye)

        # Roll
        roll = np.degrees(np.arctan2(d_eye[1], d_eye[0]))

        # Yaw
        dist_l = np.linalg.norm(nose - left_eye)
        dist_r = np.linalg.norm(nose - right_eye)
        yaw = np.degrees(np.arctan2(dist_l - dist_r, eye_dist)) if eye_dist > 1 else 0.0

        # Pitch
        eye_center      = (left_eye + right_eye) / 2
        mouth_center    = (left_mouth + right_mouth) / 2
        face_height     = np.linalg.norm(mouth_center - eye_center)
        dist_nose_eye   = np.linalg.norm(nose - eye_center)
        dist_nose_mouth = np.linalg.norm(nose - mouth_center)
        pitch = np.degrees(
            np.arctan2(dist_nose_eye - dist_nose_mouth, face_height)
        ) if face_height > 1 else 0.0

        return yaw, pitch, roll

    def _get_5_landmarks(self, face_landmarks, w: int, h: int) -> np.ndarray:
        """
        Lấy 5 điểm chuẩn ArcFace từ FaceLandmarker 478 điểm.
        Index MediaPipe FaceMesh:
          468=left_eye_center (iris), 473=right_eye_center (iris)
          1=nose_tip, 61=left_mouth, 291=right_mouth
        Fallback nếu không có iris (478 điểm): dùng 133, 362
        """
        def lm(idx):
            p = face_landmarks[idx]
            return np.array([p.x * w, p.y * h], dtype=np.float32)

        n = len(face_landmarks)
        left_eye  = lm(468) if n > 468 else lm(133)
        right_eye = lm(473) if n > 473 else lm(362)

        return np.array([
            left_eye,
            right_eye,
            lm(1),    # nose tip
            lm(61),   # left mouth
            lm(291),  # right mouth
        ], dtype=np.float32)

    # ------------------------------------------------------------------
    # ArcFace inference
    # ------------------------------------------------------------------
    def _extract_embedding(self, aligned: np.ndarray):
        if self._arcface is None:
            return None
        img  = aligned.astype(np.float32)
        img  = (img - 127.5) / 127.5
        img  = img.transpose(2, 0, 1)
        img  = np.expand_dims(img, 0)
        name = self._arcface.get_inputs()[0].name
        emb  = self._arcface.run(None, {name: img})[0][0]
        norm = np.linalg.norm(emb)
        return emb / norm if norm > 1e-6 else emb

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def detect_and_embed(self, frame: np.ndarray) -> list:
        """
        1. FaceDetector  → bbox
        2. FaceLandmarker → 478 landmarks → pose + 5 điểm align
        3. Lọc pose
        4. Align + ArcFace embedding
        """
        if self._detector is None or self._landmarker is None or self._arcface is None:
            print("⚠️  FaceEngine chưa load đủ model!")
            return []

        h, w  = frame.shape[:2]
        rgb   = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        # Bước 1: detect bbox
        det_result = self._detector.detect(mp_img)
        if not det_result.detections:
            return []

        # Bước 2: landmark toàn bộ frame
        lm_result = self._landmarker.detect(mp_img)
        if not lm_result.face_landmarks:
            return []

        results = []

        # Match landmark với bbox gần nhất theo center
        for face_lms in lm_result.face_landmarks:
            # Tính center của face này từ landmarks
            xs = [p.x * w for p in face_lms]
            ys = [p.y * h for p in face_lms]
            cx, cy = float(np.mean(xs)), float(np.mean(ys))

            # Tìm detection bbox gần nhất
            best_det = min(
                det_result.detections,
                key=lambda d: abs(
                    d.bounding_box.origin_x + d.bounding_box.width  / 2 - cx
                ) + abs(
                    d.bounding_box.origin_y + d.bounding_box.height / 2 - cy
                )
            )
            bb = best_det.bounding_box
            x1 = max(0, bb.origin_x)
            y1 = max(0, bb.origin_y)
            x2 = min(w, bb.origin_x + bb.width)
            y2 = min(h, bb.origin_y + bb.height)

            # Bước 3: pose + filter
            lm5 = self._get_5_landmarks(face_lms, w, h)
            yaw, pitch, roll = self._get_pose(lm5)
            print(f"🔍 Pose → Yaw={yaw:6.1f}°  Pitch={pitch:6.1f}°  Roll={roll:6.1f}°")

            if abs(yaw) > 45 or abs(pitch) > 30 or abs(roll) > 30:
                print("   ⚠️ BỎ QUA (quá nghiêng)")
                continue

            # Bước 4: align + embedding
            aligned = _norm_crop(frame, lm5, image_size=112)
            emb     = self._extract_embedding(aligned)
            if emb is None:
                continue

            print("   ✅ ĐẠT CHUẨN — embedding OK")
            results.append({
                'bbox':      np.array([x1, y1, x2, y2]),
                'embedding': emb,
                'kps':       lm5,
                'pose':      (yaw, pitch, roll),
            })

        return results

    def get_best_face(self, frame: np.ndarray):
        """Lấy khuôn mặt lớn nhất — dùng khi đăng ký người mới."""
        faces = self.detect_and_embed(frame)
        if not faces:
            return None
        return max(faces, key=lambda x: (
            (x['bbox'][2] - x['bbox'][0]) * (x['bbox'][3] - x['bbox'][1])
        ))