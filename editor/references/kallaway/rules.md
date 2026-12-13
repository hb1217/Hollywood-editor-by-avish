# Editing psychology and workflow (Kallaway mode only)
- Mix: about 28% A-roll (plain or with text), about 72% full-screen animation.
- Something new on screen every 0.5 to 1 s: an ELEMENT lands or a new scene starts. Whole scenes usually run 2 to 5 s.
  This overrides the general 2 to 4 s rule, in this mode only.
- Hook: the main concept shown as an object (funnel, user field) in the first seconds.
- Snap back to A-roll + text on transitional lines ("these are the three things"), then go full screen again.
- Callbacks: bring a hook visual back, fade all but one part, slide it up, and build the next scene from it.
- Light theme marks a worked example or a new section; dark is the default.
- Order: transcript > planning sheet (human fills it, with reference screenshots) > speaker cutout >
  storyboard of each scene > approval > scenes > draft > sound cue sheet > SFX on every on-screen event > 1080p.
- The human plan matters most: about 15 minutes of planning gives a far better result. Offer `scripts/plan_doc.py`.
- Raw footage: a 16:9 clip is fine; the speaker is cut out and placed at the bottom.
## Build
1. `~/.venvs/mlxw/bin/mlx_whisper <raw> --model mlx-community/whisper-small.en-mlx --word-timestamps True --output-format json`
2. `python3 scripts/plan_doc.py transcript.json WORK/plan.html` and let the person fill it and press "Copy plan".
3. Write WORK/scenes.json (format at the top of scripts/kallaway/render.py).
4. `python3 scripts/kallaway/render.py WORK/scenes.json --stills WORK/storyboard`  (approval stop)
5. `python3 scripts/kallaway/render.py WORK/scenes.json --out EXPORT/draft.mp4`
Cutout quality: render.py uses the local u2net_human_seg mask (soft edges on hair). For a better edge use
ghost-editor/scripts/matte.py (BiRefNet-portrait, MIT); its weights are a large first-time download, so ask first,
then pass the result as "cutout": "<file.webm>" in scenes.json.

Transitions (built into render.py): snap-zoom cut between A-roll and animation (push 4 frames, hard cut, settle 6 frames, radial blur on the fastest frames). Animation to animation keeps the speaker still and swaps graphics quickly. NEVER cross-dissolve or morph the speaker between layouts: the double image looks cheap (user rejected it 2026-12-03).
House photos [photo] {image}: only photos of the place being talked about, with credit in "note"; never show another house as if it were the one in the story.
