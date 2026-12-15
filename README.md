# YouTube Slop

Public workspace for original short video production. Start with [the example edit sheet](example.json). Its two shots form one continuous five-second cut.

Run `python -B verify.py` with Python 3.10 or newer. To check a different edit sheet, pass its path as the first argument. Each shot needs a unique ID and integer start and end times in milliseconds. The first shot starts at zero.

A passing check confirms timing and workspace configuration only. Review the actual cut for legibility, sound and transitions. Verify sources, rights and permission separately before distribution. Keep unpublished material outside this public checkout.

## Timing puzzle

Run `python -B timing_trial.py ../trial-01 path/to/bold.ttf` with a licensed font, Pillow, FFmpeg and ffprobe. This makes two vertical MP4s with synthesized tones and different first two seconds. The remaining nine seconds use identical source frames. Output must be a new directory outside this checkout. Set TRIAL_FONT to the font path before running `python -B -m unittest`. Inspect both columns and listen before distribution. Combat figures are illustrative. This does not upload anything.
