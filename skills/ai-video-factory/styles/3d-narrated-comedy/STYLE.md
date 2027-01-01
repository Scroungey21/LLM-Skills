---
id: 3d-narrated-comedy
status: ready
recipes: []
formats: [short-vertical, documentary-long-form]
---
# 3D narrated comedy · semi-real people, one narrator, a clear visual question

An expressive, dry story told by one narrator while semi-realistic 3D people act it out in warm, cinematic sets. The reference
for the look is Zack D. Films. It is the current picture style of [Orynidium](../../channels/orynidium/CHANNEL.md),
chosen on 2026-12-27.

For Orynidium apply the [current production brief](../../channels/orynidium/CHANNEL.md) to every subject, including factual cutaways, history and hypothetical scenes.

Demo videos, reference links and the working Blender code are in the owner's private workspace, in its
`styles/3d-narrated-comedy/` folder. This file is the method.

## Picture

- **People:** MPFB / MakeHuman (CC0). Each person has their own face, hair and clothes. Poses are keyed by hand, pose
  to pose: no twinned arms, feet on the floor, a moving hold instead of a freeze.
- **Sets:** real-world materials and props (Poly Haven, ambientCG, CC0). Anything the story touches is built with
  bevels, real materials and small detail. Toy-like low-poly models are only for distant clutter.
- **Light:** warm practical lamps that exist in the scene, shallow depth of field, no dark faces.
- **Render:** Blender Eevee, 1080x1920 at 30 fps (1920x1080 for a long film).

## Direction

- Frame 1 shows the problem, as the strongest image in the film.
- Give each cut a purpose. Hold an action long enough to read it. Repeating a setup can prove a change of state.
- Close-ups, point-of-view shots and slow push-ins. A whip pan only on a real change of place. A washed grade for a
  flashback.
- Each camera position and each set piece has a reason you can say.
- Keep the subject clear of the caption band (about y 1400 of 1920).
- A cameo or an Easter egg in the background, rarely. Invent the character; do not copy a real face.

## Script and voice

- One narrator tells a story about named people in plain, natural sentences. The events are what nobody can predict.
- The hybrid starts with a wrong assumption and ends with a visible mechanism changing the outcome. For pure comedy, two other shapes can help. **Reference shape:** someone is halfway through something ordinary, it goes wrong in sentence one, they
  grab the wrong fix, it works for a moment, then it gets much worse, and two dry lines close it. **Channel shape:** an
  ordinary request meets overengineering, weaponized stupidity or a random machine, and turns into something insane.
- Use natural, unpredictable profanity when earned. Give the narrator a changing point of view.
- Shape the script to the performance. Target 30–38 seconds for a hybrid. Time longer films from the actual performance.
- Narrator: one approved synthetic voice, cloned locally with VoxCPM2 in VoiceStudio from a short sample of its own
  earlier take (seed 785123, raw preset). Speak a lead word ("Okay.") first and cut it off: the model often drops or
  adds a word at the start. No cloned real people.
- Comic pauses are written as data (the phrase, the silence after it), so a new take moves the whole picture with it.

## Captions, sound, end card

- Captions: Montserrat Bold, white with a dark edge, at most 4 words or 20 characters, a small pop as they appear.
- Sound: real licensed recordings only. Music -31 to -36 dB, ambience -40 to -46, effects -22 to -30. Each visible hit
  has a sound on its frame. Final mix near -16 LUFS.
- End card: picture only (subscribe, like, one comment question) over the top third for the last 2.4 s. No spoken call.

## Production

1. Retrieve the relevant source cards. Write the script with a delivery note per sentence, and the pause list.
2. Record the narrator, recognise the words with timestamps, insert the pauses. Cuts, actions and sounds are all tied
   to words, never to typed frame numbers.
3. Reuse the library first. For each film supply a shot list (name, scene script, first words), one Blender script per place, a `sound()` function,
   cover phrases and metadata.
4. Inspect each shot at the start, middle and end. Play contact and transition tests. Fix floating objects, bad poses, hidden subjects and twin shots.
5. Render all frames, then finish: whip pans, captions, sound mix, covers, encode.
6. Keep a silent end card clear of the gag. Watch and listen to the whole encode. Lock the version and record the review before release.

## Gates

1. **Mute test.** With the sound off, the first second shows what is wrong.
2. **Cue check.** Every sound cue starts inside its recording and is not cut short. *Bite test:* add one cue with a
   start offset past the end of its recording; the check must fail the run. (This fault once stopped a real render.)
3. **Pause check.** Recognise the finished narration again; every inserted pause sits right after its phrase.
4. **Render check.** No missing frame, no 20 identical frames in a row, no dark frame that the story does not ask for,
   loudness within 1 LU of -16.
5. **Body check.** No bent-back joint, no limb inside the body, no sliding foot.

Shared rules: [captions and audio](../../references/audio-captions-music.md) · [rendering](../../references/rendering.md)
· [voice](../../references/voice-tts.md) · [rights and publishing](../../references/agent-principles.md).

## Current production and measurement

Use the [engine guide and review](../../references/orynidium-engine.md) and [technical evidence](../../references/orynidium-techniques.md). The style is fixed. Test the opening, cause, acting and ending against same-age releases.
