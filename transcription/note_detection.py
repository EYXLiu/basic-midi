import librosa

def group_note_candidates(tracked_frames, max_gap=0.08):
    active_notes = {}
    completed_notes = []

    for frame in tracked_frames:
        current_time = frame["time"]
        current_notes = set()

        for peak in frame["peaks"]:
            midi_note = round(librosa.hz_to_midi(peak["frequency"]))
            current_notes.add(midi_note)

        for midi_note in current_notes:
            if midi_note not in active_notes:
                active_notes[midi_note] = {
                    "start": current_time,
                    "last_seen": current_time
                }
            else:
                active_notes[midi_note]["last_seen"] = current_time

        for midi_note in list(active_notes):
            note = active_notes[midi_note]

            if midi_note not in current_notes:
                gap = current_time - note["last_seen"]

                if gap > max_gap:
                    completed_notes.append({
                        "note": librosa.midi_to_note(midi_note),
                        "midi": midi_note,
                        "start": note["start"],
                        "end": note["last_seen"]
                    })

                    del active_notes[midi_note]

    for midi_note, note in active_notes.items():
        completed_notes.append({
            "note": librosa.midi_to_note(midi_note),
            "midi": midi_note,
            "start": note["start"],
            "end": note["last_seen"]
        })

    return completed_notes
