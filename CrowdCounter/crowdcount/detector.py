"""Hugging Face 객체 탐지 모델로 사람만 골라내는 모듈."""
import cv2
from PIL import Image
from transformers import pipeline

DEFAULT_MODEL = "hustvl/yolos-tiny"


class PersonDetector:
    def __init__(self, model_name=DEFAULT_MODEL, threshold=0.7, device=-1):
        # device=-1 이면 CPU, 0 이면 첫 번째 GPU
        self.threshold = threshold
        self.pipe = pipeline("object-detection", model=model_name, device=device)

    def detect(self, frame_bgr):
        """OpenCV(BGR) 프레임을 받아 사람 박스 목록을 돌려준다.

        반환: [{"score": float, "box": (x1, y1, x2, y2)}, ...]
        """
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        results = self.pipe(Image.fromarray(rgb), threshold=self.threshold)
        people = []
        for r in results:
            if r["label"] != "person":
                continue
            b = r["box"]
            people.append({
                "score": float(r["score"]),
                "box": (int(b["xmin"]), int(b["ymin"]), int(b["xmax"]), int(b["ymax"])),
            })
        return people
