
import numpy as np
import matplotlib.pyplot as plt


def create_waveform(
    audio,
    sr,
    title,
    color="#3979BA"
):
    """오디오 데이터를 파형 그래프로 표현한다."""

    fig, ax = plt.subplots(figsize=(10, 2.5))

    # 긴 음악의 그래프 렌더링 최적화
    total_samples = audio.shape[-1]

    block_size = max(
        1,
        int(np.ceil(total_samples / 10000))
    )

    starts = np.arange(
        0,
        total_samples,
        block_size
    )

    times = starts / sr

    minimum = np.minimum.reduceat(
        audio,
        starts,
        axis=-1
    ).min(axis=0)

    maximum = np.maximum.reduceat(
        audio,
        starts,
        axis=-1
    ).max(axis=0)

    ax.fill_between(
        times,
        minimum,
        maximum,
        color=color,
        alpha=0.8
    )

    ax.set_title(title)
    ax.set_xlabel("Time (seconds)")
    ax.set_ylabel("Amplitude")

    # 원본과 편집본을 동일한 진폭 기준으로 비교
    ax.set_ylim(-1.05, 1.05)
    ax.set_xlim(0, total_samples / sr)

    ax.grid(alpha=0.2)

    fig.tight_layout()

    return fig
