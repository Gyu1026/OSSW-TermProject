# ScanFold

ScanFold는 휴대폰으로 비스듬히 촬영한 문서 사진을 정면 스캔 이미지로 바꾸는 OpenCV 프로그램입니다. 문서의 네 모서리를 찾아 배경을 잘라내고, 원근을 보정한 결과를 컬러·회색조·흑백으로 저장합니다.

## 데모

![샘플 원본, 검출한 문서 테두리, 원근 보정 후 흑백 스캔을 나란히 비교](assets/demo.png)

샘플 문서와 촬영 효과는 `examples/make_demo.py`로 제작했습니다. 초록색 선은 자동 검출한 문서 테두리입니다.

## 설치

macOS에서 Python 3.14.7, OpenCV 5.0.0.93(`opencv-python`), NumPy 2.5.3으로 실행했습니다. Python 3.14가 설치된 상태에서 저장소 최상위 폴더를 기준으로 아래 명령을 실행합니다. 환경에 따라 `python3.14` 대신 Python 3.14가 연결된 `python3`를 사용하세요.

```bash
cd ScanFold
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 실행

```bash
python scan.py assets/sample_photo.png --mode bw --output output/scan.png --outline output/outline.png
```

- `output/scan.png`에 원근 보정한 흑백 이미지가 저장됩니다.
- `output/outline.png`를 열면 검출한 모서리가 문서와 일치하는지 확인할 수 있습니다.
- 직접 촬영한 PNG나 JPG를 쓰려면 입력 경로를 바꾸세요. `--mode color`는 컬러, `--mode gray`는 회색조로 저장합니다.
- 자동 검출에 실패하면 이미지 왼쪽 위를 원점으로 한 모서리 좌표 4쌍을 직접 입력할 수 있습니다. 입력 좌표는 출력에 사용할 원본 이미지 기준입니다.

```bash
python scan.py assets/sample_photo.png --corners 266 83 699 119 755 702 151 638 --mode color --output output/manual.png
```

## 처리 과정

`scanner.py`에서 Canny로 경계를 검출한 후 윤곽선을 다각형으로 근사하고, 면적이 큰 볼록 사각형을 문서 후보로 선택합니다. 네 모서리를 직사각형의 꼭짓점에 대응시켜 원근을 보정합니다. 흑백 모드에서는 주변 밝기를 기준으로 픽셀별 임계값을 적용해 그림자가 있는 곳에서도 문자를 읽기 쉽게 만듭니다.

한 사진에 평평한 문서 한 장이 있고 네 모서리가 모두 보일 때 사용하기 좋습니다. 문서와 배경의 대비가 약하거나 주변에 더 큰 사각형이 있으면 `--corners`로 문서 영역을 지정하세요.

## 참고 자료

- [OpenCV Canny Edge Detection](https://docs.opencv.org/4.x/da/d22/tutorial_py_canny.html)
- [OpenCV Contour Features](https://docs.opencv.org/4.x/dd/d49/tutorial_py_contour_features.html)
- [OpenCV Geometric Transformations](https://docs.opencv.org/4.x/da/d6e/tutorial_py_geometric_transformations.html)
- [OpenCV Image Thresholding](https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html)

라이선스는 팀 저장소의 [MIT License](../LICENSE)를 따릅니다.
