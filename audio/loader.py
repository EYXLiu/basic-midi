import librosa
from pathlib import Path


def load_audio(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    audio, sample_rate = librosa.load(
        file_path,
        sr=None,
        mono=True
    )

    return audio, sample_rate