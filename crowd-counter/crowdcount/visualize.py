"""탐지 결과를 프레임 위에 그리고 혼잡도를 판정하는 모듈."""
import cv2

# 혼잡도 단계: (최대 인원, 이름, BGR 색)
LEVELS = [
    (3, "LOW", (0, 200, 0)),
    (8, "MEDIUM", (0, 200, 255)),
    (float("inf"), "HIGH", (0, 0, 255)),
]


def congestion_level(count, low=3, medium=8):
    if count <= low:
        return LEVELS[0][1], LEVELS[0][2]
    if count <= medium:
        return LEVELS[1][1], LEVELS[1][2]
    return LEVELS[2][1], LEVELS[2][2]


def draw(frame, people, low=3, medium=8):
    """박스와 상단 상태바를 그린 프레임을 돌려준다. (원본은 바꾸지 않음)"""
    out = frame.copy()
    level, color = congestion_level(len(people), low, medium)

    for p in people:
        x1, y1, x2, y2 = p["box"]
        cv2.rectangle(out, (x1, y1), (x2, y2), color, 2)
        cv2.putText(out, f"{p['score']:.2f}", (x1, max(y1 - 5, 12)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA)

    # OpenCV putText는 한글을 못 그리므로 영어로 표시
    cv2.rectangle(out, (0, 0), (out.shape[1], 36), (30, 30, 30), -1)
    cv2.putText(out, f"People: {len(people)}  |  Congestion: {level}", (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2, cv2.LINE_AA)
    return out, level
