# Cinematic reels kit

[Read the reel skill](skills/cinematic-reels/SKILL.md) · [Elias model](assets/Elias-Vale.blend) · [V5 ocean kit](v5/README.md) · [One Shoe](examples/one-shoe) · [Woodcarver](examples/woodcarver)

![Elias Vale character sheet](assets/Elias-Vale.png)

## V3 · The Boy Who Stole One Shoe

[Build and audio instructions](examples/one-shoe/README.md) · [Lessons learned](docs/learnings.md) · [Pre-publish QA](docs/pre-publish.md)

The original code uses the [MIT license](LICENSE). Original [artwork](ARTWORK.md) is all rights reserved. [Lato Black](fonts/OFL.txt) is included under SIL OFL 1.1. Shared texture maps live in assets/. The V4 and V5 cast exports are different rig generations. Use V5 for its continuous arm geometry.

## For Claude and other coding assistants

Start with the skill above, then read the Python source for the scene you want to change. Binary Blender files require Blender to inspect geometry. Use the reference sheet for character continuity. Work in a copy and preserve the originals.

- Append the Elias Vale collection from assets/Elias-Vale.blend. Rebuild with tools/elias.py in Blender 5.2.2.
- In examples/one-shoe run `blender -b -P story.py -a` followed by `python grade.py`. The animation is computed at render time. Shoe.blend alone contains the opening setup. The script regenerates that file.
- In examples/woodcarver render Lesson-v2.blend frames 1–240 into finalframes/ and The-Lesson-Final.blend frames 241–1440 into filmframes/. Run `python grade.py` from that directory.
- Install the Python dependencies from requirements.txt and put FFmpeg on PATH. One Shoe mixes local stems via audio.py. Without mix.wav its export is silent. Reference videos, audio recordings, private download files and render caches are excluded.

## Original V4 library

A reusable Blender 5.2.2 character library and a ten-second vertical ocean scene. Start by appending one actor or opening Ocean4.blend. The rendered scene uses object colors in Workbench. Sea, grain, captions and light bloom are added by finish4.py.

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
    blender -b Ocean4.blend -o //v4/ -a
    python finish4.py test
    python finish4.py

The last two commands produce proof4.jpg and Reel-v4.mp4. With no optional inputs the export is silent and uncaptioned. To add your own audio set REELS_AUDIO to an absolute file path. To add captions create captions4.json with timed pairs such as [[0.1,"A signal"],[1.4,""],[2.0,"On the horizon"],[3.5,""]]. Optional location.txt appears during the establishing shot. Use REELS_FONT and REELS_LABEL for custom font paths. Fonts and reference media are excluded.

## Customize

Edit ocean4.py and run the following only in your working copy. This regenerates Ocean4.blend and camera4.json, then exports standalone actors. Do not regenerate over hand edits.

    blender -b --factory-startup --python-exit-code 1 -P ocean4.py
    blender -b Ocean4.blend --python-exit-code 1 -P tools/export_cast.py
    python tools/textures.py

The texture PNGs are exported for reuse in other tools. finish4.py recreates the same fields procedurally. Camera, framing, timing, wave foam and typography are tuned for 240 frames at 24 fps. For a new camera update the compositor horizon and focus schedule too. See [the skill](skills/cinematic-reels/SKILL.md) for posing, motion, water, caption and review guidance.

### The Half opening pilot

The [shot list](stories/the-half.md) covers 90 seconds. The editable scene covers the first 13 seconds. Use Blender 5.2.2, Python with NumPy, OpenCV and Pillow, and FFmpeg on PATH. Supply your own 13-second audio mix. Run from the kit root.

    blender -b -P examples/the-half/story.py -P tools/check_framing.py -a -- --step 6
    python examples/the-half/grade.py mix.wav raw.mp4
    bash tools/master_audio.sh raw.mp4 pilot.mp4
    python tools/contact_sheet.py pilot.mp4 --every 1.5 --cols 3
    python tools/check_reel.py pilot.mp4 --pilot-seconds 13

The scene builder regenerates The-Half.blend and tracks.json. Save manual edits under another name. The compositor adds sky, sea, paper grain and captions after rendering.

[Block animation guide](docs/block-mode.md) · [Sunday Price example](examples/sunday-price/)

[Sunday Price V2 · toy town and reusable lighting](examples/sunday-price/v2/)

[Sunday Price V2.3 · default narration, piano mix and ending](examples/sunday-price/v2.3/)
