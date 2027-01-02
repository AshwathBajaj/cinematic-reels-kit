# The Half V2 narrator

Use the daughter from The-Half-V2-Final.mp4 for every reel by default. The narrator stays in her own voice even when quoting another person. The reference WAV contains the entire dry performance. A useful listening window is 66–88 seconds, where she reads both parts of the exchange and explains the ending.

## Reconnect once on another machine

The Sound voice is private to its original workspace. This archive contains no credentials, voice IDs or voice model. Use the same Sound workspace. Read config/narrator.local.json when available. Otherwise call Sound list_voices without a source, follow all pages and compare the saved descriptions to saved_voice_description in config/narrator.json. Only use a unique exact match. Verify the ID with get_voice, then write the ID to the local ignored config using the voice_id key. Never send IDs to the public repository. If the voice cannot be uniquely matched, stop before generating speech and explain the missing access.

## Record connected thoughts

Use the performance direction in config/narrator.json with the saved voice. Replace the father reference and the scene emotion to fit the new story. Use direct everyday speech with a clear subject for each action. Read the sentence aloud before timing it. Plan one initial take per section. A 40-word passage needs about 17 seconds at 140 words a minute. Time a sentence or a thought together. Let the narrator carry short clauses into one another.

For example, record “Grandpa went out in a fifth boat, threw Dad a rope and guided all four boats home” as one thought. Only after recording, split the captions into “Grandpa went out in” / “a fifth boat,” / “threw Dad a rope” / “and guided all four” / “boats home.” Do not insert silence between these captions.

## Edit and verify

Keep the dry mono WAV at 48 kHz. Before mixing, listen to the full joined recording for extra words, clipped consonants, long gaps, changes of speaker, and changes in room sound. Trim only unwanted material. Match loudness and use tiny fades in silence at edits. Prefer the original pace. The trim, tempo and gain numbers in example_only document the specific V2 edit and must never be applied blindly to new speech. The opening seed is not a voice identifier.

Match the picture and captions to the finished performance. In this example the phrase times were anchored by listening. Individual word timings inside a phrase are estimates. Leave the effects quieter than the speaker. Master the final mix with tools/master_audio.sh and aim for −14 LUFS integrated with true peak at or below −1 dBTP. Listen once without the picture to confirm the story makes sense.

Run python tools/prepare_narration.py script.txt to plan one section per blank-line-separated paragraph. This local check makes no audio requests. It prints timing estimates and never displays the private ID. Verify the voice with Sound before recording.
