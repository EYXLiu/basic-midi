import librosa
import numpy as np
from scipy.signal import find_peaks
import librosa


def frequency_to_note(frequency):

    if frequency <= 0:
        return None

    midi_number = librosa.hz_to_midi(frequency)

    return librosa.midi_to_note(round(midi_number))


def detect_peaks(magnitude, frequencies, frame_index):

    spectrum = magnitude[:, frame_index]
    max_strength = np.max(spectrum)

    peaks, properties = find_peaks(
        spectrum,
        prominence=np.max(spectrum) * 0.05,
        distance=3
    )

    peaks = sorted(
        peaks,
        key=lambda index: spectrum[index],
        reverse=True
    )

    results = []

    for peak in peaks[:10]:

        frequency = frequencies[peak]
        strength = spectrum[peak]

        results.append({
            "frequency": frequency,
            "note": frequency_to_note(frequency),
            "strength": strength,
            "confidence": strength / max_strength
        })

    return results


def track_peaks_over_time(magnitude, frequencies, hop_length, sample_rate):
    all_frames = []

    for frame_index in range(magnitude.shape[1]):
        peaks = detect_peaks(
            magnitude,
            frequencies,
            frame_index
        )

        timestamp = frame_index * hop_length / sample_rate

        frame_data = {
            "time": timestamp,
            "peaks": peaks
        }

        all_frames.append(frame_data)

    return all_frames

