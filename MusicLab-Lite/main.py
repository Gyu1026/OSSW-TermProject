
import hashlib
from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st

from audio_editor import (
    load_audio,
    process_audio,
    audio_to_wav
)

from visualizer import create_waveform


# ----------------------------------------
# 1. 페이지 설정
# ----------------------------------------

st.set_page_config(
    page_title="MusicLab Lite",
    page_icon="🎵",
    layout="wide"
)

st.title("MusicLab Lite")

st.caption(
    "Open Source Audio Editing Software"
)

st.write(
    "Upload your music and customize "
    "its pitch, speed, volume and length."
)


# ----------------------------------------
# 2. 파일 업로드
# ----------------------------------------

uploaded_file = st.file_uploader(
    "Upload an audio file",
    type=["mp3", "wav"]
)

if uploaded_file is None:
    st.info("Please upload an MP3 or WAV file.")
    st.stop()


file_bytes = uploaded_file.getvalue()

file_id = hashlib.sha256(
    file_bytes
).hexdigest()


# ----------------------------------------
# 3. 오디오 파일 불러오기
# ----------------------------------------

@st.cache_data(max_entries=3)
def read_audio(data):
    return load_audio(data)


try:
    audio, sr = read_audio(file_bytes)

except Exception as error:
    st.error(f"Failed to load audio: {error}")
    st.stop()


duration = audio.shape[-1] / sr
channels = audio.shape[0]

if duration < 0.1:
    st.error("The audio file is too short.")
    st.stop()


# ----------------------------------------
# 4. 원본 음악 정보
# ----------------------------------------

st.header("1. Original Audio")

st.write(f"File: {uploaded_file.name}")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Duration",
    f"{duration:.2f} sec"
)

col2.metric(
    "Sample Rate",
    f"{sr:,} Hz"
)

col3.metric(
    "Channels",
    channels
)

original_format = (
    "audio/mpeg"
    if uploaded_file.name.lower().endswith(".mp3")
    else "audio/wav"
)

st.audio(
    file_bytes,
    format=original_format
)

fig = create_waveform(
    audio,
    sr,
    "Original Waveform",
    "#3979BA"
)

st.pyplot(fig)
plt.close(fig)


# ----------------------------------------
# 5. 오디오 편집 설정
# ----------------------------------------

st.header("2. Audio Editing")

with st.form(
    key=f"editor_form_{file_id}"
):

    col1, col2 = st.columns(2)

    with col1:

        pitch = st.slider(
            "Pitch Shift (semitones)",
            min_value=-12,
            max_value=12,
            value=0,
            step=1,
            help="Negative values lower the pitch."
        )

        speed = st.slider(
            "Playback Speed",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.05
        )

    with col2:

        volume = st.slider(
            "Volume (%)",
            min_value=0,
            max_value=150,
            value=100,
            step=5
        )

        start, end = st.slider(
            "Trim Range (seconds)",
            min_value=0.0,
            max_value=float(duration),
            value=(0.0, float(duration)),
            step=0.01
        )

    submitted = st.form_submit_button(
        "Apply Effects",
        type="primary"
    )


# ----------------------------------------
# 6. 편집 결과 생성
# ----------------------------------------

if submitted:

    try:

        if end - start < 0.1:
            raise ValueError(
                "Please select at least 0.1 seconds."
            )

        with st.spinner("Processing audio..."):

            edited_audio = process_audio(
                audio=audio,
                sr=sr,
                pitch=pitch,
                speed=speed,
                volume=volume,
                start=start,
                end=end
            )

            wav_bytes = audio_to_wav(
                edited_audio,
                sr
            )

            st.session_state["result"] = {
                "file_id": file_id,
                "audio": edited_audio,
                "wav": wav_bytes,
                "pitch": pitch,
                "speed": speed,
                "volume": volume,
                "start": start,
                "end": end
            }

        st.success("Audio editing completed!")

    except Exception as error:

        st.session_state.pop("result", None)

        st.error(
            f"Audio processing failed: {error}"
        )


# ----------------------------------------
# 7. 수정된 음악 출력
# ----------------------------------------

result = st.session_state.get("result")

if (
    result is not None
    and result["file_id"] == file_id
):

    edited_audio = result["audio"]

    edited_duration = (
        edited_audio.shape[-1] / sr
    )

    st.header("3. Edited Audio")

    st.caption("Last applied settings")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Duration",
        f"{edited_duration:.2f} sec"
    )

    col2.metric(
        "Pitch",
        f'{result["pitch"]:+d} st'
    )

    col3.metric(
        "Speed",
        f'{result["speed"]:.2f}x'
    )

    col4.metric(
        "Volume Setting",
        f'{result["volume"]}%'
    )

    st.write(
        f'Trim: {result["start"]:.2f}s '
        f'- {result["end"]:.2f}s'
    )

    st.audio(
        result["wav"],
        format="audio/wav"
    )

    fig = create_waveform(
        edited_audio,
        sr,
        "Edited Waveform",
        "#2E8B57"
    )

    st.pyplot(fig)
    plt.close(fig)

    output_name = (
        Path(uploaded_file.name).stem
        + "_edited.wav"
    )

    st.download_button(
        label="Download Edited Audio",
        data=result["wav"],
        file_name=output_name,
        mime="audio/wav"
    )


# ----------------------------------------
# 8. 하단 정보
# ----------------------------------------

st.divider()

st.caption(
    "MusicLab Lite | Powered by Librosa, "
    "Streamlit, SoundFile, NumPy and Matplotlib"
)
