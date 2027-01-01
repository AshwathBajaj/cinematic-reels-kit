# Cinematic reels kit

A reusable Blender 5.2.2 character library and a ten-second vertical ocean scene. Start by appending one actor or opening Ocean5.blend. The rendered scene uses object colors in Workbench. Sea, grain, captions and light bloom are added by finish5.py.

## Start with one character

In Blender use File → Append → assets/Mother.blend → Collection → Cast - Mother. Move the character parent to position the whole hierarchy. The library includes two upper-body swimmers and two seated characters. They use keyed objects, curves and mesh shape keys. These are shot-specific performances, not full-body skeletal rigs.

In Blender Python, with the tools directory on sys.path:

    from append_actor import append_actor
    from motion import retime_actor
    actor = append_actor('Mother', (1, 0, 0))
    retime_actor(actor, first=11, duration=479)

The other names are Sister, Younger brother and Paddler. The retiming helper edits keyframes in place. Run it once per independent append. Run the following from the repository root to check all four actors and the retimed grip.

    blender -b --factory-startup --python-exit-code 1 -P tools/test_cast.py

## Render the supplied scene

Use a working copy. Blender, Python 3.12 and FFmpeg should be on PATH. You can set FFMPEG to an absolute executable path. Use the following in order.

    python -m pip install -r requirements.txt
    blender -b Ocean5.blend -o //v5/ -a
    python finish5.py test
    python finish5.py

The last two commands produce proof5.jpg and Reel-v5.mp4. With no optional inputs the export is silent and uncaptioned. To add your own audio set REELS_AUDIO to an absolute file path. To add captions create captions5.json with timed pairs such as [[0.1,"A signal"],[1.4,""],[2.0,"On the horizon"],[3.5,""]]. Optional location.txt appears during the establishing shot. Use REELS_FONT and REELS_LABEL for custom font paths. Fonts and reference media are excluded.

## Customize

Edit ocean5.py and run the following only in your working copy. This regenerates Ocean5.blend and camera5.json, then exports standalone actors. Do not regenerate over hand edits.

    blender -b --factory-startup --python-exit-code 1 -P ocean5.py
    blender -b Ocean5.blend --python-exit-code 1 -P tools/export_cast.py
    python tools/textures.py

The texture PNGs are exported for reuse in other tools. finish5.py recreates the same fields procedurally. Camera, framing, timing, wave foam and typography are tuned for 240 frames at 24 fps. For a new camera update the compositor horizon and focus schedule too. V5 uses a continuous mesh for each arm from shoulder to fingertips. Wrist empties carry the crease marks. Retime both the mesh and the marks together.

