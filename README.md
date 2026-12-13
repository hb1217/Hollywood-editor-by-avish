# Hollywood Editor by Avish

A director-led AI video editing skill (`editor`) for Claude Code.

`editor` is a [Claude Code skill](https://docs.claude.com/en/docs/claude-code/skills) that turns Claude into the hands of a video editor while you stay the director. It learns a visual style from your reference videos, plans the edit with you, builds it in code (HyperFrames or Remotion plus ffmpeg), checks every frame, and saves each correction you make so the next edit is better.

The point of the skill is to avoid generic, template-looking AI edits (same captions, same whoosh, same slide-in on every video). Every look is learned from *your* references, and the skill stops for your approval at each step.

## What it does

- **Learn a style.** Extracts frames from reference videos, transcribes them, and writes a `style_guide.md` and `editing_rules.md` with exact numbers (hex colours, font sizes, timings), plus a scene-type table.
- **Edit with a style.** Transcribes raw footage, builds a cut list (fillers, dead air, restarts), plans each line as A-roll, B-roll or full-screen animation, then builds captions, scenes, sound and music.
- **Podcast clipper.** Finds the strongest question-and-answer moments in a long interview and reframes them to 9:16 with face tracking.
- **Launch film / UI ad.** Premium software or product films with code-rendered 3D, glass UI and designed transitions.
- **Kallaway-style explainer kit.** A ready renderer (`scripts/kallaway/render.py`) for the "title on top, animation in the middle, cut-out speaker at the bottom" short-form style, with 17+ scene types.
- **Combine styles** and **save an approved style as its own skill.**
- **Learns from mistakes.** Every correction is appended to `lessons.md`, which overrides the main instructions on the next job.

### Approval checkpoints
The skill always stops and waits for you at: **plan → storyboard → caption sheet → draft → music pick → final**. It never posts anything anywhere.

## Repository layout

```
editor/
  SKILL.md                    main instructions (what Claude reads)
  lessons.md                  running list of lessons; overrides SKILL.md
  references/
    style-analysis.md         how to study references; style guide templates
    motion-language.md        springs, text animation, transitions, QC
    planning-template.md      plan.md template
    podcast-clipper.md        long interview to short clips
    launch-film.md            software / product launch films
    style-modes.md            quick starting looks (split screen, Vox paper, kinetic type…)
    kallaway/                 fundamentals, scene types, rules for the Kallaway kit
  scripts/
    new_project.sh            creates RAW/ REFERENCES/ SFX/ WORK/ EXPORT/
    extract_frames.sh         frames every N seconds + labelled contact sheet
    plan_doc.py               HTML planning sheet from a transcript ("Copy plan" button)
    kallaway/render.py        renders scenes.json to storyboard stills or a 1080x1920 MP4
    kallaway/kit.html         the scene-type graphics kit used by render.py
  assets/kallaway/Inter.ttf   Inter font (SIL Open Font License, see Inter-LICENSE.txt)
```

## Prerequisites

The skill was built on macOS (Apple Silicon). Core needs:

| Tool | Used for | Install |
|---|---|---|
| [Claude Code](https://docs.claude.com/en/docs/claude-code) | runs the skill | see docs |
| ffmpeg + ffprobe | cutting, frames, audio, assembly, checks | `brew install ffmpeg` |
| Python 3.10+ | scripts | `brew install python` |
| Pillow, NumPy, Playwright | `render.py` | `pip install pillow numpy playwright && python3 -m playwright install chromium` |
| Node.js 20+ and npx | HyperFrames / Remotion builds | `brew install node` |
| mlx_whisper | transcripts with word timings (Apple Silicon) | `python3 -m venv ~/.venvs/mlxw && ~/.venvs/mlxw/bin/pip install mlx-whisper` |

On Intel Macs or Linux, swap mlx_whisper for [openai-whisper](https://github.com/openai/whisper) or [whisper.cpp](https://github.com/ggerganov/whisper.cpp) and tell Claude which command to use.

### Other skills it calls (optional but recommended)
`editor` hands work to other Claude Code skills and agents when they are installed. It still runs without them, but those steps fall back to plain ffmpeg or get skipped:

- **hyperframes**, **hyperframes-registry**, **reverse-any-video**, **style-sampling**: HTML-to-video engine (default build engine). Install the HyperFrames CLI (`npx hyperframes`) and its skills.
- **remotion-best-practices** and the other Remotion skills: alternative build engine.
- **real-sfx**: library of real recorded sound effects for the sound pass.
- **clip-factory**: provides `scripts/cutout.py` and the `u2net_human_seg.onnx` model that `render.py` uses to cut the speaker out of the background. Without it, pass a ready alpha video as `"cutout": "speaker.webm"` in `scenes.json`.
- Agents **cut-director** (review pass) and **motion-graphics-director** (graphics).
- Optional connections: Higgsfield MCP (AI stills and footage, uses credits) and ElevenLabs (natural voice). The skill asks before using either.

## Install

```bash
git clone https://github.com/hb1217/Hollywood-editor-by-avish.git
mkdir -p ~/.claude/skills
cp -R Hollywood-editor-by-avish/editor ~/.claude/skills/editor
chmod +x ~/.claude/skills/editor/scripts/*.sh
```

Then restart Claude Code (or start a new session). Check it is loaded by asking Claude "what skills do you have?" or typing `/editor`.

## Usage

Start a session in your project folder and say something like:

- "Use editor. Learn the style from the videos in REFERENCES/ and make a style guide."
- "Use editor to edit RAW/interview.mp4 like the reference. 9:16, 45 seconds, for Instagram."
- "Clip this podcast into three short vertical clips."
- "Make a 30 second launch film for my app."
- "Edit this in the Kallaway style."

Claude will:
1. Ask for the goal, format, length and audience if you didn't give them.
2. Create the project folders (`scripts/new_project.sh`).
3. Analyse references, then show you a one-screen style summary and frame grid.
4. Send a plan, then a storyboard, then a caption sheet, then a draft, then music options, waiting for you each time.
5. Render the final into `EXPORT/` and report what was cut, what wasn't checked, and licence status of music and SFX.

### Running the scripts by hand

```bash
# project folders
~/.claude/skills/editor/scripts/new_project.sh my-video

# frames every 0.5 s + contact sheet
~/.claude/skills/editor/scripts/extract_frames.sh REFERENCES/ref1.mp4 WORK/frames/ref1 0.5

# planning sheet from a whisper JSON transcript
python3 ~/.claude/skills/editor/scripts/plan_doc.py WORK/transcript.json WORK/plan.html

# Kallaway kit: storyboard stills, then the full render
python3 ~/.claude/skills/editor/scripts/kallaway/render.py WORK/scenes.json --stills WORK/storyboard
python3 ~/.claude/skills/editor/scripts/kallaway/render.py WORK/scenes.json --out EXPORT/draft.mp4
```

The `scenes.json` format is documented at the top of `render.py`.

## Customising

- **Brand rules beat reference styles; reference styles beat defaults.** Put your brand palette and fonts in your project's `CLAUDE.md` or memory.
- `render.py` has a `"brand": "handle"` option wired to one specific brand pack (fonts and logo loaded from a local folder that is not part of this repo). Use it as a pattern for adding your own brand: copy `handle_brand()` and the `.handle` CSS block in `kit.html`.
- Edit `lessons.md` freely. It is the skill's memory; Claude appends to it after each correction.

## Notes and limits

- Claude cannot watch video. It reads extracted frames and transcripts, so denser frames around fast motion give better results.
- The Kallaway kit's colours and timings are estimates from a description, not measured from the creator's videos.
- Only edit footage you own or have permission to use. The skill never posts anything.

## Licence

The Inter font in `editor/assets/kallaway/` is under the SIL Open Font License 1.1 (see `Inter-LICENSE.txt`). Add your own licence for the rest of the repo.
