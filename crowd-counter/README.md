# CrowdCounter
 
사진이나 영상 파일 속 사람 수를 세고, 인원에 따라 혼잡도를 LOW / MEDIUM / HIGH로 판정하는 프로그램입니다.
Hugging Face Transformers의 객체 탐지 모델(YOLOS-tiny)로 사람을 찾고, OpenCV로 박스와 인원수, 혼잡도를 결과 이미지·영상에 표시합니다.
매장, 강의실, 대기 줄처럼 붐비는 정도를 빠르게 확인하고 싶은 상황을 가정해 만들었습니다.
 
## 주요 기능
 
- 이미지 1장을 넣으면 인원수와 혼잡도를 표시한 결과 이미지 저장
- 영상 파일을 넣으면 결과 영상(.mp4)과 프레임별 인원수 CSV 저장
- 혼잡도 기준 인원(`--low`, `--medium`)과 탐지 신뢰도(`--threshold`)를 옵션으로 조정
- 탐지·시각화 기능을 `crowdcount` 패키지로 분리해 다른 코드에서도 import해서 사용 가능
 
## 데모
 
| 원본 | 결과 |
|---|---|
| ![원본](assets/sample.jpg) | ![결과](assets/result.jpg) |
 
결과 이미지의 상단 바에 탐지된 인원수와 혼잡도가 표시되고, 각 사람에게는 혼잡도 색상(LOW 초록, MEDIUM 주황, HIGH 빨강)의 박스와 신뢰도 점수가 그려집니다.
 
## 사용 기술
 
| 패키지 | 버전 | 용도 |
|---|---|---|
| Python | 3.11.2 | |
| transformers | 5.27.1 | 객체 탐지 파이프라인 |
| torch | 2.15.0 | 모델 실행 |
| opencv-python | 5.1.0.95 | 이미지·영상 입출력, 시각화 |
| pillow | 13.0.0 | 모델 입력용 이미지 변환 |
 
## 프로젝트 구조
 
```
CrowdCounter/
├── crowdcount/
│   ├── __init__.py
│   ├── detector.py      # PersonDetector: HF 파이프라인으로 사람만 탐지
│   └── visualize.py     # 박스·상태바 그리기, 혼잡도 판정
├── assets/              # 데모 이미지
├── main.py              # 실행 진입점 (CLI)
└── requirements.txt
```
 
## 설치
 
Windows(Git Bash), Python 3.11.2 환경에서 테스트했습니다.
 
```bash
cd CrowdCounter
python -m venv .venv
source .venv/Scripts/activate   # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
 
첫 실행 때 모델 가중치를 Hugging Face Hub에서 자동으로 내려받습니다.
 
## 실행
 
이미지:
 
```bash
python main.py --source assets/sample.jpg --output assets/result.jpg
```
 
영상 (결과 영상과 프레임별 인원수 CSV 저장):
 
```bash
python main.py --source video.mp4 --output result.mp4 --csv counts.csv
```
 
| 옵션 | 기본값 | 설명 |
|---|---|---|
| `--threshold` | 0.7 | 탐지 신뢰도 기준. 사람이 덜 잡히면 0.5 정도로 낮춤 |
| `--every` | 5 | 영상에서 N 프레임마다 탐지 (CPU 속도 확보용) |
| `--low` | 3 | 이 인원 이하면 LOW |
| `--medium` | 8 | 이 인원 이하면 MEDIUM, 초과면 HIGH |
| `--device` | -1 | -1 = CPU, 0 = GPU |
 
`--output`을 생략하면 저장하지 않고 화면에 결과를 띄웁니다.
 
패키지로 사용:
 
```python
import cv2
from crowdcount import PersonDetector, draw
 
detector = PersonDetector(threshold=0.7)
frame = cv2.imread("assets/sample.jpg")
people = detector.detect(frame)
result, level = draw(frame, people)
print(len(people), level)
```
 
## 처리 과정
 
`detector.py`는 OpenCV로 읽은 BGR 이미지를 RGB로 바꿔 Transformers의 `object-detection` 파이프라인에 넣고, 결과 중 라벨이 `person`이고 신뢰도가 기준 이상인 박스만 남깁니다.
`visualize.py`는 남은 박스 수로 혼잡도를 판정한 뒤, 단계별 색으로 박스와 상단 상태바를 그립니다. OpenCV의 `putText`는 한글을 그리지 못해 화면 표시는 영어로 했습니다.
영상은 매 프레임 탐지하면 CPU에서 느리기 때문에 `--every` 간격으로만 탐지하고, 그 사이 프레임에는 직전 탐지 결과를 그대로 사용합니다.
 
## 한계
 
- YOLOS-tiny는 가벼운 대신, 사진 속 사람이 작거나 많이 겹치면 놓치는 경우가 있습니다.
- 영상에서 `--every` 간격 사이에 움직인 사람은 박스 위치가 늦게 따라옵니다.
- 혼잡도는 공간 넓이를 고려하지 않고 인원수만으로 판정합니다.
 
## 참고 자료
 
- 모델: [hustvl/yolos-tiny](https://huggingface.co/hustvl/yolos-tiny) (Apache-2.0)
- 논문: Fang et al., *You Only Look at One Sequence: Rethinking Transformer in Vision through Object Detection*, [arXiv:2106.00666](https://arxiv.org/abs/2106.00666)
- [Hugging Face Transformers Pipelines 문서](https://huggingface.co/docs/transformers/main_classes/pipelines)
- [OpenCV 공식 문서](https://docs.opencv.org/)
- 데모 이미지: [A group of people walking down a sidewalk](https://unsplash.com/photos/a-group-of-people-walking-down-a-sidewalk-G6NSBgvJaXg), Samuel Regan-Asante, Unsplash License

## 라이선스
 
이 프로젝트는 저장소의 MIT License를 따릅니다. 사용한 모델과 외부 라이브러리는 각자의 라이선스를 따릅니다.