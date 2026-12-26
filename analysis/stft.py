import librosa
import numpy as np


def calculate_stft(audio, sample_rate, n_fft=4096, hop_length=512):

    stft = librosa.stft(
        audio,
        n_fft=n_fft,
        hop_length=hop_length
    )

    magnitude = np.abs(stft)

    frequencies = librosa.fft_frequencies(
        sr=sample_rate,
        n_fft=n_fft
    )

    times = librosa.frames_to_time(
        np.arange(stft.shape[1]),
        sr=sample_rate,
        hop_length=hop_length
    )

    return stft, magnitude, frequencies, times