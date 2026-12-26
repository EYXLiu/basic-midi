import librosa

def group_note_candidates(tracked_frames, max_gap=0.04):
    active_notes = {}
    completed_notes = []

    def finish_note(midi_note):
        note = active_notes.pop(midi_note)

        completed_notes.append({
            "note": librosa.midi_to_note(midi_note),
            "midi": midi_note,
            "start": note["start"],
            "end": note["last_seen"],
            "confidence": sum(note["confidences"]) /
                          len(note["confidences"])
        })

    for frame in tracked_frames:
        current_time = frame["time"]
        current_notes = {}

        for peak in frame["peaks"]:
            midi_note = round(
                librosa.hz_to_midi(peak["frequency"])
            )

            confidence = peak["confidence"]

            current_notes[midi_note] = max(
                current_notes.get(midi_note, 0),
                confidence
            )

        for midi_note, confidence in current_notes.items():
            if midi_note not in active_notes:
                active_notes[midi_note] = {
                    "start": current_time,
                    "last_seen": current_time,
                    "confidences": [confidence]
                }
            else:
                active_notes[midi_note]["last_seen"] = current_time
                active_notes[midi_note]["confidences"].append(
                    confidence
                )

        for midi_note in list(active_notes):
            if midi_note not in current_notes:
                gap = (
                    current_time -
                    active_notes[midi_note]["last_seen"]
                )

                if gap > max_gap:
                    finish_note(midi_note)

    for midi_note in list(active_notes):
        finish_note(midi_note)

    return completed_notes

def remove_likely_harmonics(notes):
    harmonic_intervals = {
        12,  # 2nd harmonic: octave
        19,  # 3rd harmonic
        24,  # 4th harmonic: two octaves
        28,  # 5th harmonic
        31,  # 6th harmonic
        34   # 7th harmonic
    }

    filtered = []

    for upper in notes:
        likely_harmonic = False

        for lower in notes:
            if lower["midi"] >= upper["midi"]:
                continue

            interval = upper["midi"] - lower["midi"]

            if interval not in harmonic_intervals:
                continue

            overlap_start = max(
                lower["start"], upper["start"]
            )
            overlap_end = min(
                lower["end"], upper["end"]
            )

            overlap = max(0, overlap_end - overlap_start)

            upper_duration = upper["end"] - upper["start"]
            lower_duration = lower["end"] - lower["start"]

            shorter_duration = min(
                upper_duration, lower_duration
            )

            if shorter_duration <= 0:
                continue

            overlap_ratio = overlap / shorter_duration

            if (
                overlap_ratio >= 0.5
                and lower["confidence"] >
                    upper["confidence"] * 1.25
            ):
                likely_harmonic = True
                break

        if not likely_harmonic:
            filtered.append(upper)

    return filtered