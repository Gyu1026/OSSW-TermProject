"""Generate the original sample image and a comparison using the scanner."""

from pathlib import Path
import sys

import cv2
import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
from scanner import find_page, mark_corners, render_scan, straighten

ASSETS = PROJECT / "assets"
FONT = cv2.FONT_HERSHEY_SIMPLEX


def label(image, text, position, scale, color, weight=1):
    cv2.putText(image, text, position, FONT, scale, color, weight, cv2.LINE_AA)


def sample_photo():
    page = np.full((690, 510, 3), (247, 248, 249), dtype=np.uint8)
    ink = (49, 45, 37)
    accent = (118, 100, 19)
    label(page, "FIELD NOTES", (44, 74), 1.30, ink, 3)
    label(page, "OBSERVATION SHEET", (46, 105), 0.57, accent, 2)
    cv2.line(page, (44, 127), (467, 127), accent, 3, cv2.LINE_AA)
    sections = [
        ("Location", "North campus garden"),
        ("Sample", "Ginkgo leaf"),
        ("Light", "Indirect afternoon light"),
        ("Notes", "Fan-shaped with a central notch"),
    ]
    for index, (title, detail) in enumerate(sections):
        y = 180 + index * 89
        label(page, title, (45, y), 0.68, accent, 2)
        label(page, detail, (45, y + 31), 0.61, ink, 1)
        cv2.line(page, (45, y + 50), (468, y + 50), (218, 219, 218), 1, cv2.LINE_AA)
    label(page, "SCANFOLD / SAMPLE DOCUMENT", (45, 642), 0.53, ink, 1)

    source = np.float32([[0, 0], [509, 0], [509, 689], [0, 689]])
    target = np.float32([[266, 83], [699, 119], [755, 702], [151, 638]])
    transform = cv2.getPerspectiveTransform(source, target)
    y, x = np.indices((780, 920), dtype=np.float32)
    light = np.clip(1.05 - 0.27 * x / 920 + 0.12 * y / 780, 0.77, 1.13)[..., None]
    desk = np.array([74, 61, 47]) + 4 * np.sin(y[..., None] / 14)
    photo = np.broadcast_to(desk, (780, 920, 3)).copy()
    mask = cv2.warpPerspective(np.full(page.shape[:2], 255, np.uint8), transform, (920, 780))
    shadow = cv2.GaussianBlur(mask, (0, 0), 16).astype(np.float32) / 255
    photo *= 1 - 0.32 * shadow[..., None]
    projected = cv2.warpPerspective(page, transform, (920, 780))
    photo[mask > 180] = projected[mask > 180]
    return np.uint8(np.clip(photo * light, 0, 255))


def place(canvas, image, x, y, width, height):
    factor = min(width / image.shape[1], height / image.shape[0])
    resized = cv2.resize(image, None, fx=factor, fy=factor, interpolation=cv2.INTER_AREA)
    h, w = resized.shape[:2]
    top, left = y + (height - h) // 2, x + (width - w) // 2
    canvas[top:top + h, left:left + w] = resized


def main():
    photo = sample_photo()
    corners = find_page(photo)
    scan = render_scan(straighten(photo, corners), "bw")
    canvas = np.full((570, 1000, 3), (244, 242, 234), dtype=np.uint8)
    ink = (51, 45, 30)
    label(canvas, "ScanFold", (33, 58), 1.45, ink, 3)
    label(canvas, "Detect the page outline and correct perspective", (36, 89), 0.60, ink)
    for x, title, image in [
        (32, "Original photo", photo),
        (352, "Detected outline", mark_corners(photo, corners)),
        (672, "Corrected scan", cv2.cvtColor(scan, cv2.COLOR_GRAY2BGR)),
    ]:
        cv2.rectangle(canvas, (x, 124), (x + 295, 532), (226, 225, 214), -1)
        label(canvas, title, (x + 12, 158), 0.63, ink, 2)
        place(canvas, image, x + 12, 177, 271, 342)
    cv2.imwrite(str(ASSETS / "sample_photo.png"), photo)
    cv2.imwrite(str(ASSETS / "demo.png"), canvas)


if __name__ == "__main__":
    main()
