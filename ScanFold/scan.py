"""Command-line entry point for ScanFold."""

import argparse
from pathlib import Path

import cv2
import numpy as np

from scanner import find_page, mark_corners, order_corners, render_scan, straighten


def write_image(path, image):
    path.parent.mkdir(parents=True, exist_ok=True)
    extension = path.suffix.lower()
    if extension not in {".png", ".jpg", ".jpeg"}:
        raise ValueError("Output extension must be .png, .jpg or .jpeg.")
    success, encoded = cv2.imencode(extension, image)
    if not success:
        raise ValueError(f"Could not encode {path}.")
    path.write_bytes(encoded.tobytes())


def main():
    parser = argparse.ArgumentParser(description="Correct the perspective of a photographed page.")
    parser.add_argument("input", type=Path, help="image file")
    parser.add_argument("--output", type=Path, default=Path("output/scan.png"))
    parser.add_argument("--mode", choices=("color", "gray", "bw"), default="bw")
    parser.add_argument("--outline", type=Path, help="save the detected outline as a second image")
    parser.add_argument("--corners", type=int, nargs=8, metavar="N",
                        help="four x y pairs in pixels, measured from the top-left of the input")
    args = parser.parse_args()

    try:
        paths = [args.input, args.output]
        if args.outline:
            paths.append(args.outline)
        if len({path.resolve() for path in paths}) != len(paths):
            raise ValueError("Input, output and outline must have different paths.")
        if any(path.suffix.lower() not in {".png", ".jpg", ".jpeg"} for path in paths[1:]):
            raise ValueError("Output extension must be .png, .jpg or .jpeg.")
        data = np.frombuffer(args.input.read_bytes(), dtype=np.uint8)
        image = cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None
        if image is None or min(image.shape[:2]) < 8:
            raise ValueError("Input must be a readable image at least 8 by 8 pixels.")

        if args.corners is None:
            corners = find_page(image)
        else:
            corners = order_corners(args.corners)
            height, width = image.shape[:2]
            if (corners < 0).any() or (corners >= [width, height]).any():
                raise ValueError("Manual corners must be inside the input image.")

        scanned = render_scan(straighten(image, corners), args.mode)
        write_image(args.output, scanned)
        if args.outline:
            write_image(args.outline, mark_corners(image, corners))
    except (ValueError, OSError, cv2.error) as exc:
        parser.exit(1, f"ScanFold: {exc}\n")

    height, width = scanned.shape[:2]
    print(f"Saved {args.output} ({width} x {height}, {args.mode})")


if __name__ == "__main__":
    main()
