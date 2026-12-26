import pretty_midi
import os

def export_midi(note_candidates, output_path, min_duration=0.10):

    midi = pretty_midi.PrettyMIDI()

    instrument = pretty_midi.Instrument(program=0)

    for candidate in note_candidates:

        start = candidate["start"]
        end = candidate["end"]
        pitch = candidate["midi"]

        duration = end - start

        if duration < min_duration:
            continue

        note = pretty_midi.Note(
            velocity=85,
            pitch=pitch,
            start=start,
            end=end
        )

        instrument.notes.append(note)

    midi.instruments.append(instrument)

    midi.write(str(output_path))

    print(f"MIDI exported to: {output_path}")
    print(f"Notes exported: {len(instrument.notes)}")
