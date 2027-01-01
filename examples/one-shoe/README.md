# One Shoe · V3

This 90-second example uses Blender 5.2.2 and Python 3.12 with FFmpeg on PATH. Run from examples/one-shoe in a working copy of the entire repository. The Blender script overwrites Shoe.blend in that working copy.

## Files and timing

- config.json sets native resolution, delivery resolution, fps, length, typeface, caption zones and audio targets. The approved layout is 720 × 1280 at 24 fps with a Lanczos scale to 1080 × 1920. If you change aspect ratio or length, revise the shot list and framing as well.
- script.json is the edit list. Each start is an output time. The source pair maps the shot into the original performance clock. The last two entries describe the cards made by grade.py. words.json holds timed subtitle groups. Use both files to retime your own narration.
- story.py builds the animated scene using base.py and world.py. The saved blend is a scene snapshot. Motion depends on the Python callback. The V3 render produces 2,064 frames, then the compositor adds 96 card frames.
- The font and shared surface maps live at the kit root. No external Windows fonts are required for this scene.

## Build

    python -m pip install -r ../../requirements.txt
    blender -b -P story.py -- --check-heads > heads.log
    python headroom.py heads.log
    blender -b -P story.py -a
    python grade.py

The headroom checker projects the principal cast’s crown and chin into frame, checks the upper margin and warns about side crossings. Prop inserts are exempt. It does not inspect background extras or determine artistic intent. Review each flagged interval visually. The original edit has intentional side entrances in shots 2 and 23. Run the preflight after moving characters or changing lenses. Use Blender’s Python exit code option in automation.

To preview midpoint images before committing to a render, use `blender -b -P story.py -- --samples`. To render a corrected range, use `blender -b -P story.py -s 1525 -e 1613 -a`. Wait for all renders to finish before grading.

## Optional sound

The repository contains no recorded stems. Provide a time-aligned voice.wav beginning at zero, plus optional score.wav and effects.wav. Use audio you have permission to publish. Prepare stereo 48 kHz stems with existing fades, breaths and music ducking baked in. Keep dialogue clearly above the score. The mix uses unity input gain, pads or trims to duration, then measures and normalizes in two passes. The configured peak ceiling allows room for AAC encoding.

    python audio.py
    python grade.py
    python audio.py --check Elias-One-Shoe-V3.mp4

Without mix.wav the export is silent. Run audio.py again after changing stems. The last command checks the encoded file for integrated loudness within 0.55 LU of target and a true peak no greater than −1 dBTP. If the peak fails, lower true_peak in config.json, remix and recheck. Listen on a phone before publishing. To create just the title image from the rendered reaction frame, run `python grade.py --cover`.
