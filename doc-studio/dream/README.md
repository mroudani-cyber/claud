# Dream documentary

`script.py` is the film: narration on the left, shots on the right. `|` in a line moves to the next shot on that word.

    python3 voice.py          # narration + word timings
    python3 data/odds.py      # 4 billion simulated runs (about 3 minutes)
    python3 data/clock.py     # re-checks all 4,587 published food-bar readings
    python3 mix.py            # voice + music + effects
    python3 film.py render && python3 film.py join
    python3 thumb.py ; python3 notes.py

Pictures, music and rendered files are not in git (see SOURCES.md for where they come from).
