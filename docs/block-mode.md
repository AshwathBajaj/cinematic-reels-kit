# Block animation for story reels

[Upstream project](https://github.com/yuzhang-zhong/roblox-style-video/tree/049f2ad8ac65bb523ca003e6fe214e29201d8c4d) • MIT • version 1.16.0

Use a separate checkout. The standard workflow needs Node 18+ and FFmpeg. Sunday Price also uses Blender 5.2.2 and Python with NumPy, Pillow and OpenCV. The new workflow preserves the cinematic examples.

## From a blank story

1. Work from a copy of examples/sunday-price/script.txt. Set the cast, then define sets and place props before introducing scenes. Give every lead a different silhouette and a stable color. Add a specific visible change to each reaction. Keep spoken paragraphs in a separate file for the saved narrator.
2. From the example directory, run the commands below. Replace ENGINE with the path to the upstream checkout. Choose your own work folder first because the director writes generated files.

    node ENGINE/scripts/director.mjs --script script.txt --target 85 --quality ultra --lang en --out episode.json --notes shots.md
    node ENGINE/scripts/shot_compiler.mjs --spec episode.json --engine local3d --lang en --out boards.md
    node ENGINE/scripts/drift_check.mjs --pack episode.json
    node ENGINE/scripts/render_preview.mjs --spec episode.json --out-dir boards --quality draft --lang en --shots-only
    node ENGINE/scripts/export_roblox_studio.mjs --spec episode.json --out scene.luau

3. Read the measured length in episode.json. Review the generated story arc, check boards for hand contact and review the turnaround sheet. Choose the animated native workflow for new sets that the director can stage directly.

    node ENGINE/scripts/render_preview.mjs --spec episode.json --out-dir animation --quality ultra --lang en --platform reels

4. For separately rendered source clips, test assembly with scripts/assemble_clips.mjs --spec episode.json --clips clips --out edit.mp4 --dry-run. Inspect still fallbacks before using the edit. Keep the saved single narrator and mix levels from docs/narrator.md. Use only authorized music.
5. For custom animation, adapt the example’s rig.mjs and film.py together. The adapter reads upstream cast palettes, hair blocks and motion samples. It builds and animates a new Blender stage with original props. It maps a particular story, not arbitrary scripts. Use grade.py for captions and color, then master_audio.sh and check_reel.py.

## What the Sunday Price test established

- The package validator and all 134 upstream tests passed. The repository has one skill. Its director gave 29 planning shots in 73.09 seconds for an 85-second target. The final Blender timeline has 2,040 frames at 24 fps.
- Local3d, Kling, Seedance, Hailuo, Wan, Runway and legacy Sora prompt compilation worked locally. No external video models were used. The Studio export was generated but not executed in Roblox Studio.
- The draft passed geometry checks but had warnings on thumbnails, location introductions and hook text. Establish the room and use a readable in-scene sign. A face-only headroom check cannot detect a caption across an envelope.
- Upstream draft, standard and high profiles render plates below 720×1280. Choose ultra for native final plates. The Blender integration upstream offers still frames for director episodes. This example uses a separate animation adapter.
- For OpenCV blendLinear(background, text, ...), pass 1-alpha first and alpha second. Reversing the two creates a dark bar. Review actual frames with the sound muted.
- Block hands should stay simple. Attach props relative to the wrist, compensate for the cup radius and check positions before, during and after each handoff.

## Toy-film workflow

See [Sunday Price V2](../examples/sunday-price/v2/) for the tested build and renderer.

### Toy lighting and acting for every block reel

Start with examples/sunday-price/v2/README.md. Bevel hard silhouettes and keep seams visible in close-ups. Use a Principled clearcoat with spatially varying roughness. Keep faces readable under a low warm key with cool sky fill, indirect bounce, grounded shadows and restrained bloom. Check bright hair against windows. Set focus on the speaking face or the clue. Use full global illumination in offline Cycles renders or identify the screen-space approximation when using the fast renderer.

Build street scenes from modular storefronts with signs, glazing, trim and plants. For an establishing crane shot, choreograph pedestrians with offset gait phases, separated lanes and different silhouettes. Finish the move on a story clue. Keep crowds outside quiet dialogue scenes when they would distract.

Animate the gaze toward the listener or held object with a small lead before head movement. Offset blinks, brows and smiles. Inspect both sides of each cut. For the single narrator, request connected conversational speech, natural breaths, soft consonants and varied pacing. Play the entire take, mark the actual phrase boundaries and preserve silence around the reveal. Caption after timing the performance. Review the final mix and judge the face, prop and caption together.
