# Cinematic Reels Kit: quick start for assistants

Goal: finish 60-90 s vertical story reels (1080x1920 export) with the cast specified by each brief, Blender Workbench renders and the OpenCV grade in `examples/one-shoe/grade.py`.

## Read order (stop as soon as you have enough)
1. This file
2. `config/reel.config.json` (all sizes, fps, caption zones, audio targets)
3. `docs/learnings.md` (past faults and fixes, read before building anything)
4. `skills/cinematic-reels/SKILL.md` (only the sections you need)
5. The scene script you will edit (`examples/one-shoe/story.py`, `world.py`, `base.py`)

Do not open `.blend`, `.png`, `.mp4` or `.wav` files as text. Review pictures with `tools/contact_sheet.py` and check videos with `tools/check_reel.py`. Ask for diffs, not whole files.

## Commands
    blender -b -P examples/one-shoe/story.py -a          # render frames
    python examples/one-shoe/grade.py --cover               # cover from rendered frames
    python examples/one-shoe/grade.py                    # full grade to mp4
    blender -b -P examples/one-shoe/story.py -P tools/check_framing.py -- --step 6   # headroom check (same session as story.py)
    python tools/contact_sheet.py my-reel.mp4            # review sheets with safe-zone lines
    python tools/check_reel.py my-reel.mp4               # final QA report

## Hard rules (from docs/learnings.md)
- Length 60-90 s. Hook line and hook image in the first 2 s.
- Payoff character or object visible in the first third. Reveal in the last sixth.
- Captions between 12% and 72% of the frame height. End card uses the caption style, larger.
- Headroom on every close-up. No headless torsos, no cropped eyes.
- Nothing under feet. Props touch hands and body (crutch pads under the arms).
- Two characters must never share silhouette, hair and clothing.
- Render source at 720x1280 or higher. Use 24 fps for any camera move.
- Audio about -14 LUFS, true peak -1 dBFS or lower.

## New reel in 7 steps
1. Copy `templates/beat-sheet.md` and fill it in (logline, hook, plant, twist, end line).
2. Follow docs/narrator.md. Write the script as paragraphs, use the saved Half V2 narrator for every line, and time words.json and captions from the final performance.
3. Copy the nearest example scene and edit only the scene script.
4. Render a 10 s pilot first or use the specific pilot length in the brief. Wait for approval before rendering the rest. Run `contact_sheet.py` and `check_framing.py`.
5. Render in full, grade, add audio, normalize (`tools/master_audio.sh`).
6. Run `tools/check_reel.py` and tick `docs/pre-publish-checklist.md`.
7. After 48 hours, add one line to `docs/learnings.md` with what the retention graph showed.

For block animation requests, read docs/block-mode.md and use examples/sunday-price as a starting point. Keep cinematic mode as the default.
