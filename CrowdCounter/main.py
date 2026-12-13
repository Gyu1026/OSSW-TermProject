import argparse
import csv
import os

import cv2

from crowdcount import PersonDetector, draw

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def parse_args():
    p = argparse.ArgumentParser(description="Crowd Counter")
    p.add_argument("--source", required=True, help="이미지 또는 영상 파일 경로")
    p.add_argument("--output", help="결과 저장 경로 (이미지 또는 .mp4)")
    p.add_argument("--csv", help="영상일 때 프레임별 인원수를 저장할 CSV 경로")
    p.add_argument("--threshold", type=float, default=0.7, help="탐지 신뢰도 기준")
    p.add_argument("--every", type=int, default=5, help="N 프레임마다 탐지 (CPU 속도용)")
    p.add_argument("--low", type=int, default=3, help="이 인원 이하면 LOW")
    p.add_argument("--medium", type=int, default=8, help="이 인원 이하면 MEDIUM, 초과면 HIGH")
    p.add_argument("--device", type=int, default=-1, help="-1=CPU, 0=GPU")
    return p.parse_args()


def run_image(args, detector):
    frame = cv2.imread(args.source)
    if frame is None:
        raise SystemExit(f"이미지를 열 수 없습니다: {args.source}")
    people = detector.detect(frame)
    out, level = draw(frame, people, args.low, args.medium)
    print(f"사람 {len(people)}명, 혼잡도 {level}")
    if args.output:
        cv2.imwrite(args.output, out)
        print(f"저장: {args.output}")
    else:
        cv2.imshow("Crowd Counter", out)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


def run_stream(args, detector):
    cap = cv2.VideoCapture(args.source)
    if not cap.isOpened():
        raise SystemExit(f"영상을 열 수 없습니다: {args.source}")

    writer = None
    if args.output:
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        writer = cv2.VideoWriter(args.output, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))

    rows = []
    people = []
    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % args.every == 0:  # 매 프레임 탐지는 CPU에서 느리므로 건너뛰며 탐지
            people = detector.detect(frame)
        out, level = draw(frame, people, args.low, args.medium)
        rows.append((idx, len(people), level))

        if writer:
            writer.write(out)
        else:
            cv2.imshow("Crowd Counter (q: quit)", out)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        idx += 1

    cap.release()
    if writer:
        writer.release()
        print(f"저장: {args.output}")
    cv2.destroyAllWindows()

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["frame", "people", "congestion"])
            w.writerows(rows)
        print(f"CSV 저장: {args.csv}")


def main():
    args = parse_args()
    detector = PersonDetector(threshold=args.threshold, device=args.device)
    ext = os.path.splitext(args.source)[1].lower()
    if ext in IMAGE_EXT:
        run_image(args, detector)
    else:
        run_stream(args, detector)


if __name__ == "__main__":
    main()
