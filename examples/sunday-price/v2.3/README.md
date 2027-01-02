# Sunday Price V2.3 · reusable audio and ending

[Watch the 99-second reference on Drive](https://drive.google.com/file/d/10fZN9uPuSFrfqdAtE4k91DQdiYGBB2iM/view) with existing folder access. The previous [scene builder](../v2/) supplies the cast and sets. This folder supersedes the earlier music and ending instructions.

## Assets

All stems are 48 kHz mono FLAC. The 99-second tracks start at frame one.

- nora.flac contains the approved dry delivery, including the spoken quote and ten seconds of space for the final prompts. Listen for joined words, pauses between thoughts and the gentle pitch descent. It is a reference recording. New scripts use the saved private speaker following [the narrator guide](../../../docs/narrator.md).
- piano-source.flac is the original 90-second solo performance. piano-clean.flac is the 99-second arrangement before levels and ducking. Both change theme at the meeting at 46 seconds. Adapt that cue to the actual reveal in a new story.
- piano-mixed.flac has the final automation. Sum this with nora.flac and ambience.flac at unity to reconstruct the mix before mastering. Ambience includes the bell, rain, birds, clock and object sounds. Do not duck the mixed piano again.
- Sunday-Price-V2.3.srt holds the complete captions. The closing quote starts at 83.68 seconds. The question and invitation are on screen with music only in this version.
- ending.py draws the three overlays on 9:16 BGR frames. Call overlay(frame, seconds, start=quote_start, lines=your_lines) with three groups of three short lines. Keep the scene in motion underneath and frame faces below the lettering. The template uses 15.32 seconds in total. Adjust the timings to the narration when adapting it.

![Spoken quote](quote.jpg) ![Question](question.jpg) ![Share invitation](invitation.jpg)

## Mix a new story

Install NumPy and SciPy and put FFmpeg on PATH. Run from the repository root, using a dry narration track and clean piano covering the entire cut. Pad narration with silence where needed for timing. The mixer adds trailing silence automatically.

    python tools/mix_reel.py voice.wav clean-piano.wav premaster.wav --seconds 89 --fx ambience.wav
    ffmpeg -i picture.mp4 -i premaster.wav -map 0:v -map 1:a -c:v copy -af "aresample=192000,volume=8dB,alimiter=limit=0.65:level=0:attack=2:release=60:latency=1,aresample=48000" -c:a pcm_s24le mix.mov
    bash tools/master_audio.sh mix.mov final.mp4

Set --seconds to the picture length. Omit --fx if there is no effects track. For the included clean stems use 99 seconds. The mixer uses 10 ms windows above 0.013 RMS after voice normalization. It measures piano and speech over the same active windows and sets the piano to −17.5 dB relative to speech after 3 dB ducking. This is an average level relationship. The master loudness target applies to the complete program. Verify the reveal, quote and fade in mono and on a small speaker.
