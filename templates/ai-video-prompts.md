# Reusable prompt blocks for AI-video tools

Tool features differ, so treat these as text blocks to paste and adapt.

## Character lock (paste at the start of every shot)
Elias Vale: boy, tied crimson scarf, black hair with honey-blond streaks, freckles, warm brown eyes, teal shirt. Flat cel-shaded look, ink outlines, warm paper texture.
Use the same reference image for every shot. Write one locked description for each extra character, and keep them visually different (hair, clothes, silhouette).

## Framing
Vertical 9:16. Full head in frame with headroom above it. Eye-level camera. One subject in focus, simple background.
For close-ups: "medium close-up, head and shoulders, space above the head".

## Negative prompt (keep adding to it)
cropped head, cut-off eyes, headless body, extra fingers, warped hands, platform or box under the feet, floating props, crutches not touching the body, text, watermark, neon colors, mismatched outline style, duplicate character, dark bars at the edges

## Props
Describe contact explicitly: "crutches with pads resting under both armpits and hands on the grips", "shoe worn on the foot, single thin sole, shadow on the ground".

## Clip rules
- Generate 2-3 second clips. AI video drifts over longer clips. Cut to hide it.
- Generate at the highest size the tool allows, export at 1080x1920.
- Generate wide, medium and close versions of each key beat, so the edit has variety.
- Review with `tools/contact_sheet.py` before editing.
