#!/usr/bin/env python3
"""render.py scenes.json (--stills DIR | --out final.mp4)

scenes.json:
{ "video": "raw.mp4", "brand": "handle" (optional, official Handle colours, fonts, logo), "theme": "dark", "fps": 30, "cutout": null,
  "scenes": [ {"type": "funnel", "t0": 0, "t1": 3.2, "theme": "dark",
               "title": ["Your business is", "very simple"], "data": {"items": ["Traffic","Funnels","Offers"], "at": [0.4,1.0,1.6]}},
              {"type": "aroll", "t0": 3.2, "t1": 4.5, "title": ["three things"]} ] }
Types: see references/kallaway/scene-types.md. "at" times are seconds from the scene start. Image paths in data are file paths.
Optional: "captions": [[t0, t1, text]], scene "zoom" (A-roll punch-in), "logo": true, "note" (honest-number label).
Extra types: stat {items:[[big, label]]}, compare {items:[[label, number, shown]]}. Top third = title, centre = animation, bottom = speaker cut out. "aroll" keeps the full footage.
Audio comes from the raw video, set to about -14 LUFS (add SFX afterwards).
"""
import argparse, io, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
CF = Path.home() / ".claude/skills/clip-factory/scripts"
W, H = 1080, 1920
SPK_H = 0.36  # speaker height as a share of the frame
BAND = 540    # landscape sources: A-roll video starts here, title sits on a solid band above
IN_S, OUT_S = 0.27, 0.13  # snap-zoom settle after a cut, push before it (seconds)


def frame(video, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-f", "image2pipe",
                        "-c:v", "png", "-"], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB")


def cover(im):
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)))
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


class Speaker:
    """Soft person mask (local u2net_human_seg via clip-factory), or a ready alpha video given as 'cutout'."""

    def __init__(self, video, cutout, work, fps):
        self.video, self.cutout = video, cutout
        if not cutout:
            sys.path.insert(0, str(CF))
            from cutout import person_masks
            self.mask = None
        probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=duration", "-select_streams", "v:0", "-of", "json",
                                           video], capture_output=True, text=True, check=True).stdout)
        self.dur = float(probe["streams"][0]["duration"])
        dim = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                         "-of", "json", video], capture_output=True, text=True, check=True).stdout)["streams"][0]
        self.wide = dim["width"] > dim["height"]
        tag = f"{Path(video).stem}_{int(Path(video).stat().st_mtime)}"
        if not cutout:
            kw = dict(mw=960, mh=540, kfps=12) if self.wide else {}
            self.mask = str(person_masks(Path(video), work / tag if (work / tag).mkdir(parents=True, exist_ok=True) is None else work, **kw))
        self.cache = work / tag
        self.cache.mkdir(parents=True, exist_ok=True)
        self.fps = fps
        for sub_, src in (("v", video), ("m", self.mask)):
            if src and not (self.cache / sub_).exists():
                tmp = self.cache / (sub_ + "_tmp")
                tmp.mkdir(exist_ok=True)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"fps={fps}", "-q:v", "2", str(tmp / "%06d.jpg")], check=True)
                tmp.rename(self.cache / sub_)
        boxes = [self.rgba(self.dur * k).getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()
                 for k in (0.1, 0.35, 0.6, 0.85)]
        boxes = [b for b in boxes if b]
        if not boxes:
            raise SystemExit("no person found for the cutout")
        self.box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))

    def pic(self, kind, t):
        files = len(list((self.cache / kind).glob("*.jpg"))) if not hasattr(self, "n_" + kind) else getattr(self, "n_" + kind)
        setattr(self, "n_" + kind, files)
        return Image.open(self.cache / kind / f"{min(files, int(t * self.fps + 1e-6) + 1):06d}.jpg").convert("RGB")

    def aroll(self, t, zoom=1.0):
        if not self.wide:
            return cover(self.pic("v", t))
        im = self.pic("v", t)
        h = H - BAND
        s = h / im.height * zoom
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        cx = (self.box[0] + self.box[2]) / 2 * s
        x = int(max(0, min(im.width - W, cx - W / 2)))
        y = int((im.height - h) * 0.35)
        base = Image.new("RGB", (W, H), (56, 59, 52))
        crop = im.crop((x, y, x + W, y + h))
        fade = Image.new("L", (W, h), 255)
        d = ImageDraw.Draw(fade)
        for i in range(70):
            d.line([(0, i), (W, i)], fill=int(255 * i / 70))
        base.paste(crop, (0, BAND), fade)
        return base

    def rgba(self, t):
        t = min(t, self.dur - 0.12)
        if self.cutout:
            b = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-ss", f"{t:.3f}", "-i", self.cutout,
                                "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout
            return Image.open(io.BytesIO(b)).convert("RGBA")
        im = self.pic("v", t)
        m = self.pic("m", t).convert("L").resize(im.size, Image.BICUBIC)
        m = m.point(lambda v: max(0, min(255, int((v - 60) * 1.8))))
        im.putalpha(m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.1)))
        return im

    def place(self, base, t):
        p = self.rgba(t).crop(self.box)
        s = min(H * SPK_H / p.height, W * 1.0 / p.width)
        p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
        x, y = (W - p.width) // 2, H - p.height
        a = p.getchannel("A").resize((p.width // 4, p.height // 4)).filter(ImageFilter.GaussianBlur(5)).resize(p.size)
        sh = Image.new("RGBA", p.size, (20, 24, 20, 0))
        sh.putalpha(a.point(lambda v: int(v * 0.42)))
        base.alpha_composite(sh, (x, y - 10))
        base.alpha_composite(p, (x, y))


def launch(pw):
    """Playwright's own Chromium if present, else a cached one, else installed Google Chrome. Nothing is downloaded."""
    args = ["--allow-file-access-from-files"]
    cached = sorted(Path.home().glob("Library/Caches/ms-playwright/chromium*/**/chrome-headless-shell")) + \
        sorted(Path.home().glob("Library/Caches/ms-playwright/chromium-*/**/MacOS/*Chrom*"))
    for kw in [{}] + [{"executable_path": str(c)} for c in reversed(cached)] + [{"channel": "chrome"}]:
        try:
            return pw.chromium.launch(args=args, **kw)
        except Exception:
            pass
    raise SystemExit("no Chromium found; run: python3 -m playwright install chromium")


def handle_brand(pg):
    """Official Handle Properties palette (in kit.html) plus brand fonts and logo from the brand pack."""
    pack = Path.home() / "Handle Properties/1. Brand Pack"
    fonts = pack / "Fonts"
    find = lambda n: next(fonts.rglob(n), Path.home() / "Library/Fonts" / n)
    faces = [("RN", "RecklessNeue-Thin.ttf", "normal", "100 900"), ("RN", "RecklessNeue-ThinItalic.ttf", "italic", "100 900"),
             ("H", "GTUltra-Light.otf", "normal", "100 500"), ("H", "GTUltra-Regular.otf", "normal", "600 900")]
    css = "".join(f"@font-face{{font-family:{f};src:url('{find(n).as_uri()}');font-style:{s};font-weight:{w}}}" for f, n, s, w in faces)
    pg.add_style_tag(content=css)
    logo = pack / "Logo/Handle Monogram"
    pg.evaluate("b=>{window.BRAND=b}", {"logo_dark": (logo / "H_Drift.png").as_uri(), "logo_light": (logo / "H_Green.png").as_uri()})
    pg.evaluate("Promise.all(['100 40px RN','italic 100 40px RN','300 40px H','700 40px H'].map(f=>document.fonts.load(f)))")


def zoom_blur(im, push, smear):
    """Scale about the face area by 1+push; average a few slightly larger copies for a radial motion blur."""
    def at(z):
        cx, cy = W / 2, H * 0.43
        return im.transform((W, H), Image.AFFINE, (1 / z, 0, cx - cx / z, 0, 1 / z, cy - cy / z), resample=Image.BILINEAR)
    out = at(1 + push)
    if smear > 0.004:
        for n in range(1, 6):
            out = Image.blend(out, at(1 + push + smear * n / 5), 1 / (n + 1))
    return out


def absolutise(sc, root):
    d = sc.get("data", {})
    uri = lambda v: (Path(v) if Path(v).is_absolute() else root / v).resolve().as_uri()
    if d.get("image"):
        if sc["type"] == "evidence":
            with Image.open(uri(d["image"]).replace("file://", "").replace("%20", " ")) as im:
                d["ratio"] = im.height / im.width
        d["image"] = uri(d["image"])
    if d.get("images"):
        d["images"] = [uri(v) for v in d["images"]]
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--stills")
    ap.add_argument("--out")
    a = ap.parse_args()
    root = Path(a.plan).resolve().parent
    plan = json.loads(Path(a.plan).read_text())
    video = str((root / plan["video"]).resolve())
    cut = str((root / plan["cutout"]).resolve()) if plan.get("cutout") else None
    fps = plan.get("fps", 30)
    scenes = [absolutise(s, root) for s in plan["scenes"]]
    work = root / "kallaway_cache"
    work.mkdir(exist_ok=True)
    spk = Speaker(video, cut, work, fps)
    with sync_playwright() as pw:
        br = launch(pw)
        pg = br.new_page(viewport={"width": W, "height": H})
        pg.goto((HERE / "kit.html").as_uri())
        pg.evaluate("document.fonts.load('800 40px K')")
        if plan.get("brand") == "handle":
            handle_brand(pg)
        types = pg.evaluate("window.types")
        bad = [s["type"] for s in scenes if s["type"] not in types]
        if bad:
            raise SystemExit(f"unknown scene type(s) {bad}; known: {types}")

        pg.evaluate("v=>{window.BAND=v}", spk.wide)
        caps = plan.get("captions", [])

        for i_, s_ in enumerate(scenes):
            s_["last"] = i_ == len(scenes) - 1
            s_["holdOut"] = i_ + 1 < len(scenes) and (scenes[i_ + 1]["type"] == "aroll") != (s_["type"] == "aroll")

        def layer(sc, t_abs):
            cap = next((c[2] for c in caps if c[0] <= t_abs < c[1]), "")
            pg.evaluate("([s,t,th,c])=>draw(s,t,th,c)", [sc, max(0.0, t_abs - sc["t0"]), plan.get("theme", "dark"), cap])
            pg.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>0)))")
            for _try in range(3):
                try:
                    return Image.open(io.BytesIO(pg.screenshot(omit_background=True, timeout=6000))).convert("RGBA")
                except Exception:
                    pg.evaluate("([s,t,th,c])=>draw(s,t+0.013,th,c)", [sc, max(0.0, t_abs - sc["t0"]), plan.get("theme", "dark"), cap])
            raise SystemExit("screenshot kept failing")

        def zoom_at(sc, t_abs):  # slow push on A-roll so it is never static
            u = (t_abs - sc["t0"]) / max(0.1, sc["t1"] - sc["t0"])
            return sc.get("zoom", 1.0) * (1 + 0.035 * min(1.0, max(0.0, u)))

        def still(sc, t_abs):
            tv = min(t_abs, spk.dur - 0.12)
            g = layer(sc, t_abs)
            if sc["type"] == "aroll":
                base = spk.aroll(tv, zoom_at(sc, t_abs)).convert("RGBA")
                base.alpha_composite(g)
            else:
                base = g
                spk.place(base, tv)
            return base.convert("RGB")

        def compose(sc, t_abs):
            """Snap-zoom cut between A-roll and animation: a hard cut on the beat, pushed in just before and settling
            just after, with zoom blur on the fastest frames. No dissolves, so no double images. Animation-to-animation
            changes keep the speaker rock steady and only swap the graphics."""
            i = next((n for n, s in enumerate(scenes) if s["t0"] == sc["t0"]), 0)
            im = still(sc, t_abs)
            other = lambda j: 0 <= j < len(scenes) and (scenes[j]["type"] == "aroll") != (sc["type"] == "aroll")
            since, left = t_abs - sc["t0"], sc["t1"] - t_abs
            if other(i - 1) and since < IN_S:
                k = (1 - since / IN_S) ** 3
                return zoom_blur(im, 0.11 * k, 0.045 * k)
            if other(i + 1) and left <= OUT_S:
                k = (1 - max(0.0, left - 1 / fps) / OUT_S) ** 2
                return zoom_blur(im, 0.085 * k, 0.04 * k)
            return im

        if a.stills:
            out = Path(a.stills)
            out.mkdir(parents=True, exist_ok=True)
            thumbs = []
            for i, sc in enumerate(scenes):
                im = compose(sc, sc["t0"] + (sc["t1"] - sc["t0"]) * 0.85)
                im.save(out / f"scene{i+1:02d}_{sc['type']}.jpg", quality=92)
                th = im.resize((360, 640))
                ImageDraw.Draw(th).text((10, 10), f"{i+1} {sc['type']}", fill=(255, 200, 0))
                thumbs.append(th)
            cols = min(6, len(thumbs))
            sheet = Image.new("RGB", (360 * cols, 640 * ((len(thumbs) + cols - 1) // cols)), (40, 40, 40))
            for i, th in enumerate(thumbs):
                sheet.paste(th, (360 * (i % cols), 640 * (i // cols)))
            sheet.save(out / "contact_sheet.jpg", quality=90)
            print("stills in", out)
        if a.out:
            end = min(max(s["t1"] for s in scenes), spk.dur)
            enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                    "-r", str(fps), "-i", "-", "-i", video, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264",
                                    "-crf", "17", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{end:.3f}", a.out],
                                   stdin=subprocess.PIPE)
            for n in range(int(end * fps)):
                t = n / fps
                sc = next((s for s in scenes if s["t0"] <= t < s["t1"]), {"type": "aroll", "t0": t, "t1": t + 1})
                enc.stdin.write(compose(sc, t).tobytes())
            enc.stdin.close()
            if enc.wait():
                raise SystemExit("encode failed")
            print("wrote", a.out)
        br.close()


if __name__ == "__main__":
    main()
