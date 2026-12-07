
# MusicLab Lite

오픈소스 라이브러리를 활용한 음악 편집 프로그램

## 1. Project Overview

MusicLab Lite는 사용자가 MP3 또는 WAV 형식의
음악 파일을 업로드하고 음정, 재생 속도, 음량 및
재생 구간을 수정할 수 있는 오픈소스 소프트웨어이다.

Librosa를 활용하여 음악의 음정과 재생 속도를
변경하고, Streamlit을 통해 사용자가 쉽게
음악을 편집할 수 있는 웹 인터페이스를 구현하였다.

또한 원본 음악과 편집된 음악의 파형을 시각화하여
음원 변경 결과를 비교할 수 있도록 하였다.

## 2. Features

- MP3 및 WAV 파일 업로드
- 원본 음악 재생
- Pitch Shift (음정 변경)
- Time Stretch (재생 속도 변경)
- Volume Control (음량 조절)
- Audio Trim (구간 자르기)
- 원본 및 편집된 음원 파형 시각화
- 편집된 음악 재생 및 WAV 다운로드
- 스테레오 채널 유지
- 클리핑 방지

## 3. Demo

### Original Audio

![Original Audio](screenshots/02_original.png)

### Audio Editing Settings

![Editing Settings](screenshots/03_settings.png)

### Edited Audio

![Edited Audio](screenshots/04_result.png)

## 4. Technologies

| Package | Version | Purpose |
| --- | --- | --- |
| Python | 3.11 | Programming language |
| Librosa | 0.11.0 | Audio signal processing |
| Streamlit | 1.45.1 | Web interface |
| SoundFile | 0.13.1 | Audio file I/O |
| NumPy | 1.26.4 | Numerical processing |
| Matplotlib | 3.10.3 | Audio visualization |

## 5. Project Structure

```text
MusicLab-Lite/
├── main.py
├── audio_editor.py
├── visualizer.py
├── generate_sample.py
├── test_editor.py
├── requirements.txt
├── README.md
├── examples/
│   └── sample.wav
└── screenshots/
    ├── 01_upload.png
    ├── 02_original.png
    ├── 03_settings.png
    └── 04_result.png
```

## 6. Installation

### Create a virtual environment

```bash
conda create -n musiclab python=3.11 -y
conda activate musiclab
```

### Install required packages

프로젝트의 MusicLab-Lite 폴더에서 실행한다.

```bash
python -m pip install -r requirements.txt
```

## 7. Usage

### Run the application

```bash
python -m streamlit run main.py
```

웹 브라우저에서 http://localhost:8501 에 접속한다.

### Edit audio

1. MP3 또는 WAV 파일을 업로드한다.
2. 원본 음악을 재생하여 확인한다.
3. 음정, 재생 속도, 음량 및 재생 구간을 설정한다.
4. Apply Effects 버튼을 클릭한다.
5. 편집된 음악과 파형을 확인한다.
6. Download Edited Audio 버튼을 클릭한다.

## 8. Generate Sample Audio

별도의 음악 파일이 없는 경우 아래 명령어를 통해
테스트용 음악 파일을 생성할 수 있다.

```bash
python generate_sample.py
```

생성된 examples/sample.wav 파일을
프로그램에 업로드하여 테스트할 수 있다.

## 9. Testing

```bash
python -m unittest test_editor -v
```

## 10. Limitations

- 출력 파일 형식은 WAV만 지원한다.
- 일부 MP3 파일은 시스템의 오디오 디코더
  지원 여부에 따라 읽지 못할 수 있다.
- 긴 음악 파일은 편집 시간이 증가할 수 있다.
- 음정 및 속도를 크게 변경하면 음질이
  저하될 수 있다.
- 최대 진폭을 초과하는 경우 클리핑 방지를 위해
  증폭량을 제한한다.

## 11. References

- Librosa
  https://github.com/librosa/librosa

- Librosa Documentation
  https://librosa.org/doc/0.11.0/index.html

- Librosa Pitch Shift
  https://librosa.org/doc/0.11.0/generated/librosa.effects.pitch_shift.html

- Librosa Time Stretch
  https://librosa.org/doc/0.11.0/generated/librosa.effects.time_stretch.html

- Streamlit
  https://github.com/streamlit/streamlit

- Streamlit Documentation
  https://docs.streamlit.io/

- SoundFile
  https://github.com/bastibe/python-soundfile

- NumPy
  https://github.com/numpy/numpy

- Matplotlib
  https://github.com/matplotlib/matplotlib

## 12. AI Assistance

프로젝트 구조 설계, 코드 작성 예시 및
오류 해결에 ChatGPT의 도움을 활용하였다.

## 13. License

MIT License

외부 라이브러리에는 각 라이브러리의
고유 라이선스가 적용된다.
