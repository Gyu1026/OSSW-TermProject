"""Find a page outline and turn it into a rectangular scan."""

import cv2
import numpy as np


def order_corners(corners):
    """Return four convex corners in top-left, top-right, bottom-right, bottom-left order."""
    points = np.asarray(corners, dtype=np.float32).reshape(4, 2)
    if not np.isfinite(points).all():
        raise ValueError("Corner coordinates must be finite.")
    hull = cv2.convexHull(points, clockwise=False).reshape(-1, 2)
    if len(hull) != 4 or cv2.contourArea(hull) < 4:
        raise ValueError("Provide four distinct corners that form a convex quadrilateral.")
    start = int(np.argmin(hull.sum(axis=1)))
    return np.roll(hull, -start, axis=0)


def find_page(image):
    """Find a large quadrilateral in an edge map and return its original coordinates."""
    height, width = image.shape[:2]
    scale = min(1.0, 1100 / max(height, width))
    small = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 55, 150)
    edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

    for contour in sorted(contours, key=cv2.contourArea, reverse=True):
        area_ratio = cv2.contourArea(contour) / gray.size
        if area_ratio < 0.10:
            break
        if area_ratio > 0.96:
            continue
        perimeter = cv2.arcLength(contour, True)
        for fraction in (0.012, 0.02, 0.03):
            polygon = cv2.approxPolyDP(contour, fraction * perimeter, True)
            if len(polygon) == 4 and cv2.isContourConvex(polygon):
                corners = order_corners(polygon)
                return corners * np.array(
                    [width / small.shape[1], height / small.shape[0]], dtype=np.float32
                )

    raise ValueError("Page boundary not found. Try a contrasting background or use --corners.")


def straighten(image, corners):
    """Project the page onto a rectangle sized from its opposing edges."""
    top_left, top_right, bottom_right, bottom_left = corners
    width = round(max(
        np.linalg.norm(top_right - top_left), np.linalg.norm(bottom_right - bottom_left)
    ))
    height = round(max(
        np.linalg.norm(bottom_left - top_left), np.linalg.norm(bottom_right - top_right)
    ))
    if min(width, height) < 8:
        raise ValueError("The selected page is too small.")
    target = np.float32([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]])
    matrix = cv2.getPerspectiveTransform(corners, target)
    return cv2.warpPerspective(image, matrix, (width, height), flags=cv2.INTER_CUBIC,
                               borderMode=cv2.BORDER_REPLICATE)


def render_scan(image, mode):
    if mode == "color":
        return image
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if mode == "gray":
        return gray
    return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY, 31, 13)


def mark_corners(image, corners):
    preview = image.copy()
    points = np.rint(corners).astype(np.int32)
    stroke = max(2, round(max(image.shape[:2]) / 300))
    cv2.polylines(preview, [points], True, (50, 190, 40), stroke, cv2.LINE_AA)
    for x, y in points:
        cv2.circle(preview, (x, y), stroke * 2, (50, 190, 40), -1, cv2.LINE_AA)
    return preview
