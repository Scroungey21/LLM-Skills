# Voice reference audio is NOT bundled in the packaged skill.
The reviewed house-voice references (`*.wav` + `.txt` transcripts + provenance JSON) stay in the repo copy of
`ai-video-factory/toolkit/tts-dots/voices/`. One reference is a real person's voice (see references/voice-tts.md for
provenance and the consent caveat), so do not redistribute it. To use the TTS server elsewhere, supply your own reviewed
reference audio + transcript and set DOTS_TTS_REFERENCE_AUDIO / DOTS_TTS_REFERENCE_TEXT.
