# Sunday Price V2 · miniature town

This example adds a four-second descending crane shot, 11 storefronts, 32 procedural pedestrians, keyed gaze, coated toy materials and a depth-aware lighting pass to the existing 85-second film. The opening replaces the price board in the first shot. The board returns during Nora's decision. The narrator quotes all four characters.

## Reproduce the cut

Run in this folder inside the kit. The parent film.py is required. Use Blender 5.2.2 with its bundled NumPy, Python with numpy, moderngl, opencv-python, scipy and pillow, desktop OpenGL 3.3, FFmpeg and Bash. Put Blender, Python and FFmpeg on PATH. Copy ../cast.json and ../../../fonts/Lato-Black.ttf into this directory. Use a scratch copy because the build replaces generated caches and the scene.

1. Supply a dry 84-second performance.wav and an instrumental piano.wav at least 21 seconds long, or supply an 85-second Mix.wav and skip mix.py. Audio is private. The downloadable project already has the mixed and dry tracks. For replacement performances, listen through and update captions.txt and the shot timings first.
2. Run the following from the v2 directory.

    blender -b --python-exit-code 1 -P build.py
    python toy.py
    python mix.py
    python finish.py pilot
    python finish.py
    bash ../../../tools/master_audio.sh master.mov Sunday-Price-V2.mp4
    python ../../../tools/check_reel.py Sunday-Price-V2.mp4

Check the JPG probes and Pilot.mp4 before the full export. Keep at least 2 GB free. Rebuild after changing geometry. To render edits made directly in Blender, run blender -b Sunday-Price-V2.blend --python-exit-code 1 -P recache.py from this directory, or make changes in the source and rebuild. The scene contains no embedded soundtrack. The final grade, captions, shadow filtering and focus are in the Python renderer.

## What to reuse

- town.py uses the parent primitives and a seeded random stream. Crowd spacing, lane direction and stride phase keep the pedestrians moving independently. Four parallel lanes suit a street crossing. For a square with turning pedestrians, add path avoidance.
- build.py adapts the specific V1 script. Keep V1 pinned. A different story needs its own shot list, gaze targets and scene placement. The example offsets pupils toward the talking partner, varies brow and mouth controls and drops the gaze for props. It does not track phonemes.
- export.py bakes evaluated Blender geometry by stage, then streams animated transforms. Static sets are ten units apart. Group 8 is for performers and group 9 is the street. After frame 97 the crowd cache is inactive.
- toy.py uses shadow maps, roughness variation, a clearcoat highlight, warm sun, sky and ground fill and a screen-space approximation of indirect light. Off-camera surfaces cannot contribute to the screen-space bounce. The Blender scene includes Principled coat and noise nodes and a Cycles sun and sky for offline path tracing. The GPU cut uses a separate shader for speed. Cycles output will differ.
- finish.py grades the image before drawing text. Use the window and white hair in the care home to set highlight exposure, then check the pension envelope and shop lettering on a phone.
