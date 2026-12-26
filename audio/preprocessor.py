import numpy as np


def preprocess_audio(audio):
    # remove DC offset
    audio = audio - np.mean(audio)

    return audio