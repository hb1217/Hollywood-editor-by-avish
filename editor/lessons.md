# Lessons (read before every job; newest at the bottom; these override SKILL.md)

Append one dated line whenever the person corrects you or you catch your own error: what went wrong, and the rule that prevents it.
The lines below are general lessons from earlier jobs, with client names removed.

- Cut list is verified only by re-transcribing the assembled audio; frame checks alone miss "uh" and doubled words.
- When footage has burned-in captions, covering them needs a box at least as big as the old one, and the cut must not leave a removed word visible in a caption. Prefer asking for a caption-free original.
- Do not swap a person's caption style for a stock preset; match their colour, font and word-by-word reveal exactly.
- Avoid robotic built-in TTS for any human voice line; use a natural voice and let the person pick by ear.
- Social exports: aim near -14 to -16 LUFS without clipping; say when a file was left quieter.
- three.js inside HyperFrames: render from tl.eventCallback("onUpdate"), not from a child tween's onUpdate, or the 3D frame lags one seek behind the other tweens.
- Never show a counter's start value ("$0") while the voice is still building up to the number; show "$ ?" until the count runs.
- Don't write HTML with a literal "$1" through an unquoted shell heredoc; the shell eats it. Use a quoted heredoc or &#36;.
- Running an audience subagent (muted, skeptical persona) on frames every 0.5 s catches readability, crop and trust problems that self-QC misses. Run it on every draft.
- whisper-small cleans up restarts and "um"s. For the cut check use whisper-large-v3-turbo with --condition-on-previous-text False and an initial prompt full of fillers ("Umm, uh, I I mean, the the…"), then check the energy profile around long words.
- "Premium, clean" SFX means fewer cues: no exit whooshes, one sound per real UI moment, different sounds for repeated events. Keep clicks audible but under the voice.
- The Kallaway kit was built from a transcript only (no reference videos), so colours, sizes and timings are estimates; calibrate against real frames. Keep centre visuals above y=1130 on 9:16 so they do not hit the cut-out speaker's head.
- Brand videos: use the brand's official palette in every graphic, including reference-style kits. Reference style gives layout and motion; brand gives colour and type.
- Speaker in a white or pale top: keep cut-out scenes dark (light ground shows a halo). For 16:9 sources put the A-roll title on a band above the video so it never covers the face.
- Proofread every caption string (place names, spelling) before the full render; whisper mangles local names. Keep long renders in one session.
- After mixing SFX, check true peak on every final; limit with 4x oversampled alimiter=limit=0.7:level=false. Open stock or Wikimedia photos before using them: a place-name search can return the wrong building.
- Rejected as tacky: a blurred dissolve while the speaker glides from full frame to cut-out. Premium = snap-zoom hard cut, fast text-in, no empty gap.
- For "show the real web page" videos: capture the live page with Playwright (mobile viewport, 3x, hide sticky bars), get phrase rects with DOM Range, and scroll/mark that screenshot above the cut-out speaker. ffmpeg concat can silently output 25 fps: force fps=30 and check frame count against audio length. Chain patch-then-render with && so a failed patch cannot render stale code.
- Too many repeated library clicks/hits sounds cheap. For screen-marking reels use about 18 cues per minute or fewer, softer, event-matched real recordings (marker for circles, paper for page changes, one stamp on the key number).
- When the person gives an explicit SFX map (e.g. click = pop-ups, flash = quick cuts, whoosh = scene changes, riser = tension), it overrides the "fewer, softer" rule. Keep every effect under the voice.
- Before saying a scripted line was never said, compare lip movement with audio energy in the silent gaps. Lips moving over near-silence means the audio dropped out: say so and ask for the original recording.
- When mixing takes from two recordings, level every take to the same speech loudness (spread under 1 dB), tone-match the spectrum and colour-match skin and wardrobe.
- A zoom filter chain can leave a strange pixel-aspect tag so the video plays stretched. Add setsar=1 after any eval=frame scale and ffprobe sample_aspect_ratio on every export.
- Playwright screenshots in render.py can hang on evidence scenes; they retry with a 6 s timeout. Check frames of every evidence image: a lazy-loaded element can screenshot blank.
- Retention packaging: withhold the payoff number until late, open on a question with a number, tease the twist before the reveal. Show real source screenshots with the proof text large enough to read.
