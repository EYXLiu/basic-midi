import os

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

INPUT_DIR = "input"

AUDIO_FILE = INPUT_DIR + "/" + "sample2.mp3"
SAMPLE_RATE = None
N_FFT = 8192
HOP_LENGTH = 512

from audio.loader import load_audio
from audio.preprocessor import preprocess_audio
from analysis.stft import calculate_stft

audio, sample_rate = load_audio(AUDIO_FILE)

print(f"Loaded: {AUDIO_FILE}")
print(f"Sample rate: {sample_rate} Hz")
print(f"Duration: {len(audio) / sample_rate:.2f} seconds")

audio = preprocess_audio(audio)

stft, magnitude, frequencies, times = calculate_stft(
    audio,
    sample_rate,
    N_FFT,
    HOP_LENGTH
)

print("\nSTFT analysis complete.")
print("STFT shape:", stft.shape)
print("Magnitude shape:", magnitude.shape)
print("Frequency bins:", len(frequencies))
print("Time frames:", len(times))

from analysis.pitch_detection import detect_peaks

frame_index = int(sample_rate / HOP_LENGTH)

peaks = detect_peaks(
    magnitude,
    frequencies,
    frame_index
)

print("\nDetected frequency peaks:")

for peak in peaks:
    print(
        f"{peak['frequency']:.2f} Hz"
        f" | {peak['note']}"
        f" | Strength: {peak['strength']:.4f}"
    )

from analysis.pitch_detection import track_peaks_over_time

tracked_frames = track_peaks_over_time(
    magnitude,
    frequencies,
    HOP_LENGTH,
    sample_rate
)

print("\nFrequency tracking complete.")
print("Total frames:", len(tracked_frames))

for frame in tracked_frames[:5]:
    print(f"\nTime: {frame['time']:.3f}s")

    for peak in frame["peaks"][:5]:
        print(
            f"{peak['frequency']:.2f} Hz | "
            f"{peak['note']} | "
            f"Strength: {peak['strength']:.2f}"
        )


from transcription.note_detection import group_note_candidates

note_candidates = group_note_candidates(tracked_frames)

filtered_candidates = [
    note for note in note_candidates
    if note["end"] - note["start"] >= 0.10
]

filtered_candidates.sort(key=lambda note: note["start"])

print("\nLonger frequency candidates:")

for note in filtered_candidates[:50]:
    duration = note["end"] - note["start"]

    print(
        f"{note['note']} | "
        f"Start: {note['start']:.2f}s | "
        f"End: {note['end']:.2f}s | "
        f"Duration: {duration:.2f}s"
    )
    
from transcription.note_detection import remove_likely_harmonics

confident_notes = [
    note for note in note_candidates
    if note["confidence"] >= 0.08
]

cleaned_notes = remove_likely_harmonics(confident_notes)

final_notes = [
    note for note in confident_notes
    if note["end"] - note["start"] >= 0.10
]

print("Original candidates:", len(note_candidates))
print("After confidence filtering:", len(confident_notes))
print("After harmonic filtering:", len(cleaned_notes))
print("Final candidates:", len(final_notes))
    
from transcription.midi import export_midi

export_midi(
    final_notes,
    "downloads/test2_v2.mid",
    min_duration=0.20
)