from collections import deque

class LatestFrameBuffer:
    """Buffer chỉ giữ frame mới nhất để tránh delay trong xử lý realtime"""
    def __init__(self):
        self.buffer = deque(maxlen=1)

    def push(self, frame):
        self.buffer.append(frame)

    def pop(self):
        return self.buffer.pop() if self.buffer else None