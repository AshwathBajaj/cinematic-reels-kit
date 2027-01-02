---
name: cinematic-reels
description: Plan, animate, edit or review original vertical cel-shaded story reels in Blender. Use for narration timing, character acting, camera choreography, lighting, caption placement and layered sound, including ten-second pilots.
---

# Direct a vertical story reel

## Default narrator for every reel — The Half V2

Use the single approved Sound narrator from The Half V2 Final for all new reels unless the user requests a change. Read this before casting. Use the same adult daughter voice for narration and every quoted line, including Grandma. Keep one speaker even when the story has several characters.

1. Locate the kit at ../.. from the repository skill or ../../../cinematic-reels-kit from the workspace skill. Read config/narrator.local.json privately. Use its voice_id with Sound get_voice and verify the returned ID. Keep the ID out of logs, public files and prompts. On a new machine follow docs/narrator.md to reconnect the saved voice. If unavailable, report the missing connection. Never silently recast, clone the recording, run voice auditions or use system TTS.
2. Read config/narrator.json for the approved performance direction. Send natural paragraphs through Sound extend_audio with that same voice_id for every section. Start with one performance. Keep full sentences together, usually 15–25 seconds per thought group. Preserve connected speech, contractions, natural breaths and variation in emphasis. Avoid a pause after every word. Never send the 1–5 word subtitle groups as voice prompts.
3. Read dialogue in the narrator’s own voice. Attribute quotes clearly. Explain who did what, why it mattered and what the ending means. Listen without the picture once. If a listener needs to count people or boats, make that count unambiguous.
4. Edit the pictures to the recording. Remove stray lead-ins, keep breaths, match levels at paragraph joins, then align captions and words.json to the actual speech. Use the V2 dry WAV as a listening reference only. Follow docs/narrator.md for the mix and QA. Avoid regenerating a good take. Correct only a specific audible problem within Sound’s limits.

Start with the most urgent visible question. Decide what the viewer must understand before the next cut. Write a beat sheet with time, spoken phrase, visible evidence, acting, camera, light, caption and sound cue. Mark the time of the stressed word and the frame when its meaning becomes clear. Keep factual research separate from illustrative staging.

## Sunday Price V2.3 defaults for every reel

Apply to both cinematic and block reels unless the user asks otherwise. See examples/sunday-price/v2.3/README.md. Keep the same private narrator. Use the dry nora.flac performance as a listening reference. Speak in connected thoughts with gentle falling pitch at natural pauses. Let syllables trail off without clipping. Narrate the closing quote in the same take when possible.

Play soft solo piano continuously from the opening through the invitation. Default to 60–70 BPM, with no vocals, drums or large swells. Shift to a distinct warmer melody at the emotional reveal. Keep the V2.3 level on every reel. Target −17.5 dB piano RMS relative to the voice over active speech, including 3 dB of smooth ducking. Use config/reel.config.json and tools/mix_reel.py. Do not apply a second duck or a fixed volume cut to an arbitrary track. Preserve space before twists by easing the piano down while maintaining continuity. Master with tools/master_audio.sh and check the encoded audio in mono.

Keep the last scene visible and moving under the spoken quote. Use large yellow text with a dark outline clear of eyes and hands. Follow with a short personal question and a separate invitation to share, both tailored to the story. Leave the piano audible to the final fade. Budget these beats inside the requested duration. Use examples/sunday-price/v2.3/ending.py for the overlay.

## Block style reels

When the user selects block mode, read docs/block-mode.md in the kit. Keep the cinematic Blender workflow available for other requests. Use the approved single narrator for dialogue as well as narration. Lock English character names, clothing, props and locations in the screenplay before compiling the cast.

Use the pinned roblox-style-video director, compile local3d boards, check drift, inspect the story arc and render native turnaround sheets. Use --shots-only for boards. For full native delivery, choose ultra for 720×1280 source plates and 24 fps. For custom animated prop work use the Sunday Price adapter as a starting point. Its camera timing and block performances are scene-specific. The upstream Blender option generates stills for director episodes.

Time every cut against the recorded voice. Compare the director’s actual duration with the target. If the director shortens the film, build an explicit timeline for the approved story. A still fallback in the assembler can mask missing animation. Check the plan before encoding. Review the first ten seconds and each prop transfer, keep captions off clues, and run the final audio, motion, framing and caption checks.

### Toy lighting and acting for every block reel

Start with examples/sunday-price/v2/README.md. Bevel hard silhouettes and keep seams visible in close-ups. Use a Principled clearcoat with spatially varying roughness. Keep faces readable under a low warm key with cool sky fill, indirect bounce, grounded shadows and restrained bloom. Check bright hair against windows. Set focus on the speaking face or the clue. Use full global illumination in offline Cycles renders or identify the screen-space approximation when using the fast renderer.

Build street scenes from modular storefronts with signs, glazing, trim and plants. For an establishing crane shot, choreograph pedestrians with offset gait phases, separated lanes and different silhouettes. Finish the move on a story clue. Keep crowds outside quiet dialogue scenes when they would distract.

Animate the gaze toward the listener or held object with a small lead before head movement. Offset blinks, brows and smiles. Inspect both sides of each cut. For the single narrator, request connected conversational speech, natural breaths, soft consonants and varied pacing. Play the entire take, mark the actual phrase boundaries and preserve silence around the reveal. Caption after timing the performance. Review the final mix and judge the face, prop and caption together.

## Reel delivery rules

- Target 60–90 seconds unless the brief requires another duration. Identify the payoff character in the first third. Keep the reason for their importance concealed. Show the hook within two seconds.
- Nothing under feet except fitted footwear and the intended surface. Check for extra soles, unmotivated slabs, sliding and missing contact shadows. Props must touch hands. Parent held items or solve the wrist to the handle. Check the approach, grip, release and reverse angle. Pin crutch pads and handgrips to the character.
- Render moving shots at 24 distinct poses per second and at least 720 × 1280. Review the opening, camera extremes and final frame of every shot. Use the headroom report in examples/one-shoe, then inspect the actual render.
- Position normal captions 62–70% down from the top or use a high alternate around 13%. Protect faces and gestures. Use the bundled Lato Black font. Time the takeaway to the spoken line, then allow a question and invitation.
- Check the encoded track near −14 LUFS integrated and at or below −1 dBTP. Review the cover at mobile size. Complete docs/pre-publish.md before delivery.

## Default lead for new reels

Use Elias Vale as the main boy unless the story calls for another lead. Append the Elias Vale collection from cinematic-reels-kit/assets/Elias-Vale.blend and move its Elias Vale root. Use the matching Elias-Vale.png sheet for visual continuity. Keep his tied crimson scarf, black hair with honey-blond streaks, freckles, warm brown eyes and teal shirt. Use Workbench flat lighting and object colors. Pose the neck pivot, brows, Blink, Focus, Smile, hips, knees and ankles. The continuous arms and fingers are neutral meshes. Add scene-specific deformation and check hand contact before animating. Preserve the master file.

## Double twist and closing reveal

For Elias mystery reels, introduce Elias by name in the opening. Start on a visible action with a surprising rule. In the first ten percent, show a detail that contradicts the obvious explanation. At the midpoint, give a character a reason to question that explanation, then introduce a second visible clue that changes what viewers think the character wants. In the last sixth, return to the same clue in context, resolve both questions with one action, and leave time for a consequence. Keep the first clue and the midpoint clue distinct. Use camera placement to protect the reveal and check the background, shadows and captions for spoilers.

In One Shoe, Elias only takes left shoes. His father defends him and decides to investigate. A tracing smaller than Elias's foot rules out a shoe for himself. Match the tracing to the friend and the fitted left trainer. Close with payment, restitution and play.

Before rendering, give public spaces a foreground, middle distance and background. Animate extras at different speeds. Build a recognizable activity into the first wide shot of each new location. Use material detail at the scale seen on camera, including paving joints, wall wear, light and sparse grass blades. Check each planted foot at contact, lift and landing. Parent fitted footwear to the ankle, keep a single sole and verify the contact shadow. Review handoffs from the actual camera.

## Latest scene assets

Use assets/Elias-Vale.blend for the original standing lead. For the moving version, see examples/one-shoe/base.py and story.py. Load world.py with story.py for the crowd, market surfaces, playground, and fitted footwear. Use examples/woodcarver for workshop staging and prop contact. Find the V5 ocean in v5 and the shared paper and ink maps in assets. Render in a working copy. Use the code and model sheet for review where Blender is unavailable.

## Reuse the V4 library before modeling

Locate the [cinematic-reels-kit](https://github.com/AshwathBajaj/cinematic-reels-kit) checkout. From this skill directory try ../../../cinematic-reels-kit for the workspace installation or ../.. for the repository copy. Confirm Ocean4.blend exists. Work in a separate copy. Keep reference footage and audio out of the library.

- **Cast.** Append the Cast collection from assets/Mother.blend, Sister.blend, Younger_brother.blend or Paddler.blend. In Blender use tools/append_actor.py to place the parent at a new mark. Names are Mother, Sister, Younger brother and Paddler. Use Workbench with Object colors. The swimmers include upper bodies. The seated actors include bent legs and feet. These assets use keyframes and mesh shape keys.
- **Hand movement.** On Mother, both Wrist and fingers parents hold through frame 175, reach at slightly different times through 203 and settle through 240. Edit fingers() and limb() in ocean4.py for palms, taper, thumb, nails and creases. Adjust wrist target q, elbow e and root together in human(). Keep arms and wrists synchronized with tools/motion.py retime_actor(actor, first, duration) once per fresh append. Inspect palm contact at 1, 181, 193, 205 and 234 including the far side.
- **Acting.** V4 shifts gaze around frame 209 and turns the head through 218. Animate blink, pupil, brow and mouth separately. Attach brow strokes to the moving brow. Offset shoulder and head movement while keeping planted hands still. Test the face at maximum compression and in profile.
- **Ink and textures.** In assets/ use paper.png centered on 128 at 1/14 strength, ink-pressure.png divided by 255, and edge-x.png and edge-y.png centered on 128 divided by 48 for pixel offsets. Run tools/textures.py to regenerate maps. Keep the paper fixed and the hair tufts and creases attached to the character. Check the composite because the Blender preview omits the sea and paper.
- **Water.** swell.py defines three directional deep-water waves in metres and seconds. Use surface() for shading and buoyancy() for height, pitch and roll on the same clock. Check bow and stern against the sea. Foam and contact shadows in finish4.py are composited approximations. Update wake positions and horizon for new staging.
- **Focus and lettering.** Blur the sea and sun before combining with sharp actors. At 360 × 640 use 4.5–5.1 px blur for close-ups and 0.4–0.5 px for wide shots. Spread a warm glow around a soft sun with short broken reflections. At 720 × 1280 use 52 px heavy yellow lettering, a 5 px outline, a 7 px shadow stroke, 660 px maximum text width and center at y=845. Check the longest phrase. Set REELS_FONT and REELS_LABEL for custom fonts.

## Choose an opening

- Narrated reveal. Start mid-action or on an anxious face. Establish danger and distance in the first sentence. Delay names and background until the viewer understands the stakes. Use a clear conversational voice, short clauses and emphasis on the number, active verb or unexpected noun. Try 22–28 words per ten seconds, leaving a breath before the reveal. Time the actual recording.
- Dialogue opening. Establish the participants in one wide shot. Give each speaker a distinct eyeline, rhythm and distance from the listener. Cut to the listener when their response matters. Let a collective response peak and recede before the narrator enters.
- For a longer story, alternate problem, attempted solution and consequence. Return to an earlier composition with one change that proves the outcome. Keep the narration understandable over a black screen and the action understandable muted.

## Light and stage the scene

- Build the image in three depth layers. Place a near silhouette or object at an edge, keep the acting plane crisp, and simplify the distant shapes. Use selective depth of field for face reveals. Keep geography shots readable across depth.
- For sunset, put a low warm key behind and to one side. Let long diagonal shadows cross the ground. Fill the shadow side with cool blue so eyebrows and fingers remain readable. Separate hair from a dark background with a narrow warm edge. Use atmospheric color and restrained shafts through windows or trees where motivated.
- For open water, contrast navy wave bands with orange equipment and yellow flotation gear. Move from pale daylight to amber horizon to deep blue to show elapsed time. Keep a consistent highlight direction on waves, faces and props. At night reveal only what a local light reaches.
- In Blender start with flat color blocks, two or three value bands, fine tapered outlines and sparse interior hatching. Use material steps or painted shadow shapes. Check silhouettes in grayscale at phone size. Add texture and grain after the action reads.

## Animate the performance and camera together

1. Pose the decision first. Lead with pupils, then brows and head, then shoulders and weight shift. For fear, widen eyes, part lips and tighten fingers around the support. For resolve, settle the gaze and lower the brow. Hold the readable pose while the camera moves.
2. At 24 fps try a 2–4 frame gaze lead, 4–8 frames of preparation and a short settling motion. Adjust to the performance. Lock planted feet and paws. Constrain props to the grip. Drive a boat and its passengers from the same wave motion, then add independent balance corrections.
3. Pick a camera move with a purpose. Pull back to expose scale, track sideways to compare distances, move overhead to explain positions, or push in as a decision forms. Move the 3D camera through depth for parallax. Keep the horizon stable unless disorientation matters.
4. Connect shots with a shared gaze, direction, shape or moving object. Cut on the start of movement and show the result from a useful angle. Keep a hand or tool on the same screen side. Use a short blurred pan to cross to a new speaker or location. Reserve stillness for a reaction.
5. Try 1–3 seconds per new idea. Let one continuous move carry multiple phrases when the audience is discovering the setting. Scrub through cuts without captions to check geography and contact.

## Place text and sound

- Center short yellow bold captions with dark edging around 62–70% down the picture. Use one semantic group, often 1–5 words. Change at the spoken phrase, preserving pauses. Shift above hands, faces, critical props and platform controls. Place a brief dark location/date label high against clear sky when needed.
- Keep narration and quoted dialogue together on one voice track. Keep ambience, spot effects and any authorized score on separate tracks. Use a close, clear narrator over a quieter continuous bed. Let ambience bridge picture cuts. Lower the bed under consonants and leave space for a character reply.
- Align a contact sound to the first contact frame. Lead a whip with a short air movement and end it at the landing. Use small ticks for a graphic reveal, splashes for strokes, cloth for a turn, or a distant crowd for scale. Choose only cues that add information. Keep the score moving underneath instead of restarting it on every edit.
- Check on a phone speaker and in mono. Listen for dialogue buried by impacts, abrupt ambience gaps, and competing voices. Use only authorized audio. If narration is pending, provide a timed script and keep the voice track empty.

## Example pilot for an original story

Use 720 × 1280 at 24 fps. These are suggested timings for a lighthouse keeper noticing a missing signal.

| Frames inclusive | Picture and acting | Voice and edit cue |
|---|---|---|
| 0–35 | Close on a keeper’s eyes following a sweep of light. The next sweep fails. | “The light went out.” Let the mechanism click off. |
| 36–95 | Pull back past her shoulder to reveal a boat nearing rocks. | “A boat was heading straight for the rocks.” Carry surf across the cut. |
| 96–131 | Cut to fingers closing around a flare. Keep the wrist and grip visible. | “She had one flare.” Briefly lower the score. |
| 132–191 | Follow the arm up, then tilt with the red light. Let the glow cross her face. | Leave a speech gap for ignition and ascent. |
| 192–239 | Return to the wide. The curved wake reveals the change of course. | “The captain turned.” Hold the wake through the final frame. |

Review the pilot before expanding it. Deliver the editable scene, source scripts and requested exports. Check frame count, audio sync, caption safety and playback on a small screen.

## Reference observations

Approximate times from four supplied edits at 23.976 fps. These observations describe the finished pictures and mixed soundtrack. The Blender settings and frame offsets above are production suggestions.

| Reel | Observed timing and technique |
|---|---|
| He Broke Out To Fight Lions, 114.95 s | 0–3 s wall leap, landing dust and frontal approach. 3–5 s reverse reveal of the pride, then open jaws. 6–8 s return to the smaller animal at eye level. Around 46–50 s a swish leads into the keeper’s line, a short animal response and narration returning. |
| She Survived Her Own Execution, 99.02 s | 0–2 s long shadows establish the square, then a tearful close-up. 2.5–6 s raised arms stay in place while the expression changes and framing tightens. Around 7.5 s a blurred lateral move finds the crowd. Narration enters around 9.5 s. At 40–50 s brief voices and sword accents sit underneath the narrator. |
| Why He Let Maggots Eat Him Alive, 92.88 s | 0–2 s a wide confrontation gives way to a rotating overhead view. 3–6 s detail to face. 6.5–10 s a blurred move reveals the group, then the foreground face stays sharp as others recede. At 40–50 s small wet sounds and a brief animal call punctuate the explanation. |
| Why She Risked Her Son’s Life, 98.39 s | 0–3 s tight hands and eyes widen into an offshore view with a high location label and ticking accents. 3–8 s changing angles and expanding negative space make separation visible. Around 45–48 s a repeated character line and splashes occupy a pause in narration. Sunset and night later mark elapsed time. |


## Pilot approval and visual continuity

Use the pilot cutoff in the shot list. Include the whole action at the cutoff and pause for review when requested. Check a contact sheet with guides at 12% and 72% and run the framing check every six frames. Compare the opening clue with its later reveal at phone size. Keep the boat markings, scratch and post in the same relative positions. Keep the live final scene under the closing text.
