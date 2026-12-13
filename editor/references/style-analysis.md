# Style analysis

## Prompt to run on each reference
"Reference video: <file>. Goal: <goal>. Extract one frame every 0.5 s with ffmpeg and transcribe it with word times. Study the frames and the words together. Analyse: typefaces, colour, textures and grain, shot length, the share of A-roll / B-roll / full-screen animation, transition types, camera movement, how text enters and exits, caption style, how animation timing follows the words, sound. Write WORK/style_guide.md with exact values."

Claude cannot watch video; it reads frames and words. Denser frames (0.25 s) around fast animations; 1 to 2 s is enough for pacing.

## Scene-type table (do this for every new style)
1. Collect 10 to 20 of the creator's best videos (the person supplies them), or their Figma board of screenshots.
2. Screenshot every distinct scene. Group the same kind of scene ACROSS all videos (all script scenes together, etc.).
3. Fill one row per type:

| Scene type | Design (layout, type, colour, shapes, background) | Animation (entry, motion, exit, timing) | Used when / why | Example frames |

4. Pull out what is constant in every type (the fundamentals): layout, type, colour, background, shape language.
5. Count the mix (share of A-roll vs full-screen) and how often something new appears.
6. Save as `references/<style>/` (fundamentals.md, scene-types.md, rules.md) plus a renderable kit, and ask the person
   to check the table before building. A style described only in words has estimated colours and timings: say so.

## Checklist (fill every line with numbers, not adjectives)
**Typography**: two fonts as a rule: a thin or regular sans for running text, one special font (serif, bold or condensed sans) for the special word. Weights, sizes as % of frame height, tracking, case, line count, max words per caption.
**Colour system**: pick the stand-out colour in the A-roll, then derive four: accent bright, accent dark, off-white, off-black. Hex values. Where each is used. Consistency of colour sells the style.
**Textures**: name each (rough cloth, halftone dots, light paper, film grain, noise) and its opacity and blend mode. Is grain animated?
**Layouts**: A-roll framing (face height, nose line), A-roll + text, B-roll with selector box or labels, two-object layout, full-screen animation (graph, timeline, map, list), lower third, hook caption.
**Pacing**: median and range of shot length; how often the screen changes; how long the hook lasts.
**Transitions**: each type seen (hard cut, match cut, whip, zoom-through, mask wipe, flash) with duration in frames.
**Camera**: punch-ins (scale %), slow push, shake, parallax, 3D orbit.
**Text in and out**: per word or per line, direction, distance (em), blur px, duration ms, stagger ms, easing, overshoot.
**Object animation**: pop scale, springiness, settle, idle drift.
**Timing vs words**: does the visual land on the word, 2 to 4 frames before, or after?
**Sound**: SFX per event, music genre and level, ducking.
**Why it feels expensive**: three to five specific reasons.

## style_guide.md template
```
# <Style name>
Goal: <what the videos are for, format, length, audience>
## Fonts
## Colours (hex)
## Textures
## Scene types (with a frame reference each)
## Pacing rules
## Transitions
## Text animation spec
## Object animation spec
## Captions
## Sound
## What makes it expensive
## Do not
```

## editing_rules.md template
```
When A-roll / when B-roll / when full-screen animation
Duration per shot (min, typical, max)
Interval between graphics
Max graphics per minute
Caption rules (words per line, special word, placement, safe zones)
Planning order (transcript > cut > scene map > captions > scenes > sound > music)
```
