import cv2
from PySide6.QtGui import QImage, QPixmap

def cv_to_qimage(cv_img):
    """Chuyển đổi OpenCV frame (BGR) sang QImage"""
    height, width, channel = cv_img.shape
    bytes_per_line = 3 * width
    rgb_image = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
    return QImage(rgb_image.data, width, height, bytes_per_line, QImage.Format_RGB888)

def qimage_to_pixmap(q_image):
    """Chuyển đổi QImage sang QPixmap"""
    return QPixmap.fromImage(q_image)