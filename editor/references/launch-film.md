# Launch film / software UI ad

For premium software or product films (3D objects, glass UI, bouncy interactions), rendered in code.

## Inputs to fill
- Brand / product (or "auto": invent an original fictional brand; never real brands, logos or trademarks unless they are the person's own)
- Length and format (default ~30 s, 1920x1080 or 3840x2160, 30 fps, H.264)
- Theme / story (or "auto")
- Reference images in REFERENCES/

## Phase 1: analyse (no code)
Write a short style bible: palettes (hex), lighting (studio softboxes, rim light), materials (titanium, frosted glass, ceramic, chrome), camera language (3/4 angles, floating objects, contact shadows), typography (one grotesk, tight tracking), composition patterns, and what makes each reference feel expensive. Plan a 6-scene story using the strongest idea from each reference. Design one original logo mark that recurs. Invent all names and UI copy.

## Phase 2: storyboard (STOP)
Six key frames, one per scene, at full resolution at the busiest moment. Inspect each, including detail crops; fix clipping, blown highlights, overlaps, scale, stray template text. Send frames plus labelled contact sheet and wait. If the quality is not reachable, say which external assets would help (Higgsfield stills need the person's connection and credits; ask first).

## Phase 3: animate (after approval)
Beat sheet with timings per scene first. Then follow `motion-language.md`. Every scene has at least one simulated touch with a visible UI response, live UI elements, idle drift and a designed match-cut transition.

## Technical approach
- One HTML page per scene (HTML/CSS for UI, text and glass; a WebGL2 canvas for 3D), driven by a `frame(t)` function. Prefer HyperFrames compositions; fall back to Playwright + headless Chrome screenshots at deviceScaleFactor 2 for 4K. Serve over a local HTTP server (file:// breaks WebGL textures).
- 3D: a small WebGL2 triangle rasteriser with mesh generators (rounded slab, torus, sphere, lathe), analytic studio environment (gradient sky plus 2 to 3 softboxes for diffuse and Fresnel), clear-coat, iridescence by view angle, glass as refraction into an analytic background plus bright edges, 4x MSAA. One shader program per material. Triangulate faces as grids, not fans. Never build 3D objects out of stacked CSS 3D layers.
- Phone screens: each its own HTML page with setT(t), screenshotted per frame and uploaded as an emissive texture under a glass layer.
- Contact shadows: blurred radial gradients scaled and faded with object height.

## QC and delivery
Quarter-resolution contact sheets every 0.4 s before any full render; full-resolution crops; JPEG frames; composite transitions in numpy/OpenCV and pipe raw frames to ffmpeg once (libx264, crf 15, yuv420p, +faststart); write to a temp name and rename on success; verify with ffprobe and frames around every transition. Deliver the master, a 1080p preview and a beat-by-beat summary. Tell the person roughly how long rendering will take before starting.
