# Sunday Price

A clerk discovers why Mr. Hale rents a memory for one day each week. Nora reads all the dialogue. The cold shop, golden kitchen and daylight care home distinguish the timeline. Three cups at the end show that the clerk has become part of their Sunday ritual.

## Files and reproduction

The upstream storyboard and script.txt are planning material. speech.json and captions.txt correspond to the finished narration, and film.py owns the final cut timing. cast.json is the precomputed cast cache. To rebuild it, run node rig.mjs ENGINE after directing the story as described in docs/block-mode.md. Keep the character IDs nora, hale, edith and crane for this example.

Use a fresh copy of this folder with Lato-Black.ttf from the kit fonts folder. Supply an 85-second Mix.wav for the public example. The private download includes the finished mix, dry narration and editable scene. Use the current directory for all commands. The scripts write frames/ and may replace local generated files.

    blender -b --python-exit-code 1 -P film.py -P ../../tools/check_framing.py -a -- --step 6
    python grade.py pilot
    python grade.py
    bash ../../tools/master_audio.sh mix.mov Sunday-Price.mp4
    python ../../tools/check_reel.py Sunday-Price.mp4

The soundtrack is applied at export. To preview the animation in Blender, select camera view and use Workbench with object colors. Captions, glow, score and voice appear in the graded export. Use the original MP4 for the finished edit.

The upstream project is MIT licensed. See UPSTREAM-LICENSE.txt. The kit's separate artwork terms apply to the original story assets.
