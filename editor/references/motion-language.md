# Motion language (time-based, deterministic)

Every value is a function of time t so any frame renders exactly the same (HyperFrames seeks a paused timeline; Remotion uses useCurrentFrame()).

## Springs, not linear tweens
Closed-form damped spring, settles to 1:
x(t) = 1 - e^(-z*w*t) * (cos(wd*t) + (z*w/wd) * sin(wd*t)), with w = 2*pi*f and wd = w*sqrt(1 - z^2).
- Heavy objects: f 0.9 to 1.2 Hz, damping z 0.55 to 0.8.
- UI pops: f 2.0 to 2.6 Hz, z 0.38 to 0.5 (visible overshoot).

## Pop-in
Scale from 0.3 to 0.6 on a spring, opacity in over 0.2 s, blur 10 px to 0, a small settling rotation or offset.

## Text
Split into words (or characters for display type). Each rises 0.4 to 0.6 em, fades in and un-blurs from 8 to 22 px, ease-out-expo about 0.9 s, stagger 30 to 90 ms. Exits reverse with blur. Captions on talking heads: one phrase at a time, special word in the special font and accent colour.

## Notifications and UI
Drop in on a bouncy spring, icon pops a beat later, lines cascade. A tiny haptic wiggle on the device. At least one simulated touch per UI scene: touch circle, press squish, ripple ring, UI visibly responds.

## Live elements
Counters count up, bars fill with a moving shine, waveforms move, timers tick.

## Nothing is dead
Idle drift on every object (sum of slow sines), slow camera push or orbit, breathing glows, animated grain (offset the texture every frame).

## Motion blur
On fast 3D, average 2 to 7 shutter samples per frame (180 degree shutter), more when faster.

## Transitions
Designed match cuts, never a plain crossfade between unrelated shots: iris through a shape, push into a screen that becomes the next background, whip pan with directional blur peaking at the cut, ripple that floods to black, bloom to white. Hard cuts on the beat are fine for talking heads.

## Scene length
Talking-head reels: something changes every 2 to 4 s. Launch films: scenes 5 to 6.5 s.

## QC before a full render
Render every scene at 1/4 resolution sampling every 0.4 s, build contact sheets, review timing, framing and transitions, then spot-check full-resolution crops for edges and text crispness.
