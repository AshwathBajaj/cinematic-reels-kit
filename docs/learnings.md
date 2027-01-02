# Lessons from One Shoe

## Build the first two seconds around a decision

Start on Elias already holding the left shoe. Leave its partner on the counter. Frame the scarf, expression and shoe together so the viewer can follow the action without narration. Cut to the bench before explaining the missing shoes. The boy in the green cap should be identifiable on a second viewing.

## Keep the mystery readable

A rule at the start, a smaller footprint in the middle and a real fit at the end each change the viewer’s understanding. Protect the friend’s lower body in early shots. Use a wide view to establish the shop before compressing the frame around the theft.

## Render motion before adding polish

Moving cameras need a fresh pose at every frame. The V3 cut renders at 720 × 1280 and 24 fps. The delivery file scales those images to 1080 × 1920. The extra output pixels do not create new scene detail. Inspect silhouettes and cloth motion at native size.

## Check contact before the grade

Position the shoe in ankle space. Size it about its heel. Taper the tread and keep its shadow close. Place crutch handgrips and wrist targets in the same coordinate system. Check fingertips from the final camera and one reverse angle. Check foot plants against stationary details such as paving joints.

## Test on a phone

Check text against the face, props and platform controls. Put long takeaways on a dedicated card. Use the last two seconds for one question. Measure integrated loudness and true peak on the encoded delivery file, as AAC can change peak levels.


## Historical audit before V3

Add a new row at the bottom after every reel. Keep it short: fault, cause, fix, status.

This table records the original review. See the V3 notes above for subsequent fixes.

### Elias One Shoe (first full reel, about 120 s)

| Fault seen | Likely cause in code | Fix | Status |
|---|---|---|---|
| Soft, slightly blurry picture | `story.py` renders at 540x960, `grade.py` upscales to 720x1280 | Render at 720x1280 or higher, export 1080x1920 with Lanczos | open |
| Choppy motion in camera moves | Frames render at 12 fps and are duplicated to 24 fps | Keep 12 fps for still acting if you like the on-twos look, but render camera-move shots at 24 fps | open |
| White slabs under feet | `shoe()` sole is a flat cream box, about 5 cm thick, no taper | Thinner, tapered, darker sole plus a contact shadow. Check from the final camera | open |
| Crutch pads floating beside the boy | Crutches sit at x = +/-0.34, pads 0.23 wide at z = 1.24 | Move them inward and pin pads to the armpits or hands | open |
| Cropped heads and a headless torso | Long lenses (85-100 mm) aimed at a single point | Add headroom to the target, run `tools/check_framing.py` | open |
| Captions under the app's own controls | Caption box at y = 946 of 1280 (about 74-83%), top captions at y = 72 | Use the zones in `config/reel.config.json` (patch provided) | patch ready |
| Tiny end line, hard to read | End card font 32 px at about 83-87% height | 46 px at about 64-70% height, same style as captions | patch ready |
| Reveal felt late | Friend first appears around 1:25 | Show him (bench, shadow, crutch) in the first third | open |
| Father and shopkeeper look alike | Same hair and mustache | Different silhouette, hair and clothing | open |
| Green grass clashes with warm palette | Unmatched grass color | Warm it toward olive or ochre to match the grade | open |
| Audio level slightly hot | About -15.8 LUFS, peak -0.7 dBFS | Normalize to -14 LUFS, true peak -1.5 dBTP with `tools/master_audio.sh` | script ready |

## Lessons that apply to every reel
- Review a video with a contact sheet (one image) before watching it frame by frame. It saves time and tokens.
- A fault that repeats in many shots is almost always one shared function (shoe, rig, camera helper). Fix the function, not the shots.
- Render a 10 s pilot first. Fix problems there before committing to a full render.
- Keep constants in `config/reel.config.json` so changes happen in one place.

## The Half pilot

| Shot | Problem | Fix |
| --- | --- | --- |
| Opening wide | The boats hid the straight keel mark and the sun reflection repeated in a grid. | Curve the groove into open sand and vary the phase of water ripples across the frame. |
| The Half, walking and running | A rigid wrap let knees pierce the hem. The braids swung toward the face. | Drive each pleated side from its knee, hide the enclosed thigh and trail the braids behind the direction of travel. Inspect the swing and planted poses. |
| Sunday Price | The upstream cut ran short and the pilot showed an opaque caption band. | Time shots against the voice track and check caption alpha over light and dark scenes before export. |
| Sunday Price V2 | Bloom washed out Edith’s hair against the window. | Check the brightest close-up before locking the grade. Review each caption against the replacement narration. |
