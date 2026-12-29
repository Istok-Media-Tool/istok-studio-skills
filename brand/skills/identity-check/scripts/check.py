#!/usr/bin/env python3
"""Measures a piece of work against a brand. DIR is the work folder.

check.py brand get_brand.json DIR          the answer of Istok Studio's get_brand: colours to DIR/brand/brand.json, pictures to DIR/brand
check.py palette DIR "#AABBCC,#DDEEFF"     the brand's colours by hand, for a brand that is not in Istok Studio
check.py look FILE [FILE ...] DIR          pictures: size, main colours against the brand's, a copy with a grid in percent
                                           videos: also length, cuts, silences and a sheet of frames with times
check.py frame VIDEO DIR SECONDS [...]     full frames DIR/<video>-3.2s.png, measured the same way
                                           with --crop x,y,w,h (percent, last): only that part, enlarged
check.py crop PICTURE OUT.png x,y,w,h      a part of a picture, enlarged
check.py text FILE|- [--never "a,b"] [--max-words N]
                                           words, sentences, !, ..., emoji, hashtags; --never finds words by their beginning,
                                           --max-words lists every longer sentence
check.py report findings.json OUT.html     the page with the marked places (findings.json: see SKILL.md)

Needs Pillow; videos need ffmpeg."""
import base64, collections, concurrent.futures, html, io, json, pathlib, re, shutil, subprocess, sys, tempfile, urllib.request

PIC = {".jpg", ".jpeg", ".png", ".webp"}
VID = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")
FORMATS = {"4:5": 4 / 5, "3:4": 3 / 4, "1:1": 1, "9:16": 9 / 16, "16:9": 16 / 9}


def pil():
    try:
        import PIL.Image, PIL.ImageDraw, PIL.ImageFont, PIL.ImageOps
        return PIL
    except ImportError:
        sys.exit("Pillow is missing: pip3 install --user pillow")


def opened(p):
    """Upright and on white, the way the person sees it."""
    P = pil()
    im = P.ImageOps.exif_transpose(P.Image.open(p)).convert("RGBA")
    bg = P.Image.new("RGBA", im.size, "white")
    bg.alpha_composite(im)
    return bg.convert("RGB")


def lab(c):
    r, g, b = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in (x / 255 for x in c)]
    xyz = (.4124 * r + .3576 * g + .1805 * b) / .9505, .2126 * r + .7152 * g + .0722 * b, (.0193 * r + .1192 * g + .9505 * b) / 1.089
    x, y, z = [v ** (1 / 3) if v > .008856 else 7.787 * v + 16 / 116 for v in xyz]
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def far(a, b):
    return sum((x - y) ** 2 for x, y in zip(lab(a), lab(b))) ** .5


# ---------------------------------------------------------------- the brand

def brand(src, d):
    d = pathlib.Path(d) / "brand"
    d.mkdir(parents=True, exist_ok=True)
    data = json.loads(pathlib.Path(src).read_text(encoding="utf-8"))
    b = data.get("brand") or {}
    cols = [{"hex": m.group().upper(), "name": HEX.sub("", c).strip()} for c in b.get("colors") or [] if (m := HEX.search(c))]

    def save(f):
        name = pathlib.Path(f["name"]).name
        for last in (False, True):
            try:
                with urllib.request.urlopen(f["url"], timeout=20) as r:
                    (d / name).write_bytes(r.read())
                return None
            except OSError as e:
                if last:
                    return f"{name} ({e})"

    files = [f for f in data.get("files") or [] if f.get("name") and str(f.get("url", "")).startswith("https://")]
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        bad = [x for x in ex.map(save, files) if x]
    ok = len(files) - len(bad)
    # what the brand really looks like: flat colours of its own examples (dots, tints), so they are not reported as mistakes
    own = {}
    for f in sorted([*d.glob("template--*"), *d.glob("book--*")]):
        if f.suffix.lower() in PIC:
            for share, c, flat in shades(opened(f)):
                # small dots melt into a tint when a picture is saved smaller, so big coloured shades of a template count too
                if share > .01 if flat else f.name.startswith("template--") and share > .03 and max(c) - min(c) >= 16:
                    own.setdefault("#%02X%02X%02X" % c, f.name)
    (d / "brand.json").write_text(json.dumps({"name": data.get("name"), "colors": cols, "fonts": b.get("fonts"),
                                              "own": [{"hex": h, "in": n} for h, n in own.items()]}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{data.get('name')}: {len(cols)} colours, {ok} pictures in {d}")
    print("fonts:", json.dumps(b.get("fonts"), ensure_ascii=False))
    if bad:
        print("NOT SAVED (links live one hour, call get_brand again):", ", ".join(bad))


def by_hand(d, hexes):
    d = pathlib.Path(d) / "brand"
    d.mkdir(parents=True, exist_ok=True)
    cols = [{"hex": h.upper(), "name": ""} for h in HEX.findall(hexes)]
    (d / "brand.json").write_text(json.dumps({"colors": cols}), encoding="utf-8")
    print(len(cols), "colours")


def palette(d):
    p = pathlib.Path(d) / "brand" / "brand.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


# ---------------------------------------------------------------- pictures

def shades(im):
    """[(share, colour, flat)]. Flat = most of the shade is one exact value, so somebody chose it. Mixed = photo, gradient, grain."""
    k = min(1, (360000 / (im.width * im.height)) ** .5)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), 0)     # nearest: no new in-between colours
    raw = im.tobytes()
    px = collections.Counter(zip(raw[::3], raw[1::3], raw[2::3]))
    total, left, out = im.width * im.height, dict(px), []
    for c, _ in px.most_common(400):
        if c not in left:
            continue
        near = {k: v for k, v in left.items() if max(abs(k[i] - c[i]) for i in range(3)) <= 14}
        n = sum(near.values())
        for k in near:
            del left[k]
        if n / total < .004:
            continue
        tight = sum(v for k, v in near.items() if max(abs(k[i] - c[i]) for i in range(3)) <= 3)
        out.append((n / total, c, tight / n > .6))
        if len(out) == 14:
            break
    return sorted(out, reverse=True)


def colours(im, b, only_flat=False):
    pal, own, grey, rest = b.get("colors") or [], b.get("own") or [], 0, 0
    for share, c, flat in shades(im):
        best = min(pal, key=lambda p: far(c, rgb(p["hex"])), default=None)
        e = far(c, rgb(best["hex"])) if best else 99
        if e >= 5 and not flat and max(c) - min(c) < 16:
            grey += share
            continue
        if only_flat and not flat:
            rest += share
            continue
        line = f"  #{c[0]:02X}{c[1]:02X}{c[2]:02X} {share:6.1%} {'flat ' if flat else 'mixed'}"
        if best:
            seen = next((o for o in own if far(c, rgb(o["hex"])) < 5), None)
            word = ("is" if e < 5 else f"also in the brand's own {seen['in']}; nearest colour" if seen
                    else "CLOSE TO, not the same as" if e < 18 else "not in the brand, nearest")
            line += f"  {word} {best['hex']} {best['name']} (distance {e:.0f})"
        print(line)
    if grey: print(f"  greys of a photo or of edges {grey:.1%}")
    if rest: print(f"  other mixed colours {rest:.1%}")


def grid(im, out):
    P = pil()
    im = im.copy()
    im.thumbnail((1400, 1400))
    dr, font = P.ImageDraw.Draw(im), P.ImageFont.load_default()
    for i in range(1, 10):
        x, y = im.width * i // 10, im.height * i // 10
        for o, c in ((0, "black"), (1, "white")):
            dr.line((x + o, 0, x + o, im.height), fill=c)
            dr.line((0, y + o, im.width, y + o), fill=c)
        for at in ((x + 3, 2), (3, y + 3)):
            dr.rectangle((at[0], at[1], at[0] + 16, at[1] + 12), fill="black")
            dr.text((at[0] + 2, at[1]), f"{i * 10}", fill="white", font=font)
    im.save(out, quality=88)


def picture(p, d, pal, only_flat=False):
    im = opened(p)
    f = min(FORMATS, key=lambda k: abs(FORMATS[k] - im.width / im.height))
    exact = abs(FORMATS[f] - im.width / im.height) < .01
    print(f"\n{p}\n  {im.width} x {im.height} px, {f if exact else f'no usual format, nearest {f}'}")
    colours(im, pal, only_flat)
    out = d / f"{pathlib.Path(p).stem}-grid.jpg"
    k = 2
    while out.exists() and (d / f"{out.stem}.src").exists() and (d / f"{out.stem}.src").read_text() != str(pathlib.Path(p).resolve()):
        out, k = d / f"{pathlib.Path(p).stem}-{k}-grid.jpg", k + 1
    (d / f"{out.stem}.src").write_text(str(pathlib.Path(p).resolve()))
    grid(im, out)
    print(f"  grid: {out}")


# ---------------------------------------------------------------- video

def ff(*a):
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is missing (Mac: brew install ffmpeg)")
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", *map(str, a)], capture_output=True, text=True, errors="replace")


def grab(p, t, out):
    ff("-y", "-ss", f"{t:.3f}", "-i", p, "-frames:v", 1, out)
    return pathlib.Path(out).exists()


def video(p, d, pal):
    P, p = pil(), pathlib.Path(p)
    log = ff("-i", p, "-vf", "select='gt(scene,0.3)',showinfo", "-af", "silencedetect=noise=-38dB:d=0.7", "-f", "null", "-").stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log)
    if not m:
        sys.exit(f"can't read {p}")
    dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", log)]
    quiet = re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", log)
    print(f"\n{p}\n  {dur:.1f} s, {'with' if 'Audio:' in log else 'NO'} sound")
    print("  cuts (hard changes of picture; zooms and soft changes may be missing):", ", ".join(f"{c:.1f}" for c in cuts) or "none found")
    ends = [0, *cuts, dur]
    print(f"  longest shot {max(b - a for a, b in zip(ends, ends[1:])):.1f} s")
    print("  silences:", ", ".join(f"{float(e) - float(n):.1f}-{float(e):.1f}" for e, n in quiet) or "none longer than 0.7 s")
    print("  (silence = no sound at all; a clock or steps hide it, so a pause in SPEECH is read from the transcript)")
    n = min(24, max(8, round(dur)))
    times = sorted({round(x, 1) for x in [.1, *(dur * (i + .5) / n for i in range(n)), max(0, dur - .3)]})
    tiles, tmp = [], tempfile.mkdtemp()
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        got = list(ex.map(lambda t: grab(p, t, f"{tmp}/{t}.png"), times))
    for t, ok in zip(times, got):
        if ok:
            im = opened(f"{tmp}/{t}.png")
            im.thumbnail((270, 480))
            dr = P.ImageDraw.Draw(im)
            dr.rectangle((0, 0, 40, 13), fill="black")
            dr.text((3, 1), f"{t:.1f} s", fill="white", font=P.ImageFont.load_default())
            tiles.append(im)
    shutil.rmtree(tmp, ignore_errors=True)
    if tiles:
        w, h, c = tiles[0].width + 6, tiles[0].height + 6, 7 if tiles[0].height > tiles[0].width else 5
        s = P.Image.new("RGB", (c * w, -(-len(tiles) // c) * h), "#808080")
        for i, im in enumerate(tiles):
            s.paste(im, (i % c * w, i // c * h))
        out = d / f"{p.stem}-frames.jpg"
        s.save(out, quality=88)
        print(f"  frames: {out}")
        print("  colours of all frames together:")
        bare = P.Image.new("RGB", (len(tiles) * (w - 6), h - 6))     # without the grey between the frames
        for i, im in enumerate(tiles):
            bare.paste(im, (i * (w - 6), 0))
        colours(bare, pal)


def look(files, d):
    d = pathlib.Path(d)
    if d.suffix.lower() in PIC | VID:
        sys.exit("the last argument is the work folder")
    d.mkdir(parents=True, exist_ok=True)
    pal = palette(d)
    if not pal:
        print("no brand colours in DIR/brand: `check.py brand` or `check.py palette` writes them; the book has none: colours are only listed")
    for f in files:
        x = pathlib.Path(f).suffix.lower()
        if x in PIC: picture(f, d, pal)
        elif x in VID: video(f, d, pal)
        else: print(f"\n{f}: not a picture or a video (a PDF: save its pages as pictures)")


def frame(p, d, times, crop=None):
    d = pathlib.Path(d)
    d.mkdir(parents=True, exist_ok=True)
    for t in times:
        out = d / f"{pathlib.Path(p).stem}-{t}s{'-crop' if crop else ''}.png"
        if not grab(p, float(t), out):
            print(f"no frame at {t} s")
        elif crop:
            cut(out, out, crop)
        else:
            picture(out, d, palette(d), only_flat=True)


def cut(src, out, box):
    """A part of a picture, box in percent, at least 1000 px wide so small things can be seen."""
    x, y, w, h = [float(v) for v in box.split(",")]
    im = opened(src)
    im = im.crop((int(im.width * x / 100), int(im.height * y / 100), int(im.width * (x + w) / 100), int(im.height * (y + h) / 100)))
    k = max(1, 1000 / im.width)
    im.resize((round(im.width * k), round(im.height * k))).save(out)
    print(out)


# ---------------------------------------------------------------- text

def text(src, never="", most=0):
    t = sys.stdin.read() if src == "-" else pathlib.Path(src).read_text(encoding="utf-8")
    tags = re.findall(r"#\w+", t)
    body = re.sub(r"#\w+", "", t)
    words = re.findall(r"\w[\w'’.,:-]*", body)
    # a number like 3.500 or 1.5 doesn't end a sentence
    sents = [s.strip() for s in re.split(r"(?<=[.!?…])[\"“”»]?\s+|\n+", body) if re.search(r"\w", s)]
    n = [(len(re.findall(r"\w[\w'’.,:-]*", s)), s) for s in sents]
    print(f"{len(words)} words without hashtags, {len(sents)} sentences, longest {max(n)[0] if n else 0}")
    if most:
        print(f"longer than {most} words: {sum(c > most for c, _ in n)}")
    for c, s in [x for x in n if x[0] > most][:60] if most else sorted(n, reverse=True)[:3]:
        print(f"  {c}: {s[:140]}")
    emoji = re.findall("[\U0001F000-\U0001FAFF\u2600-\u27BF]", t)
    print(f"exclamation marks {t.count('!')}, ellipses {t.count('…') + t.count('...')}, emoji {len(emoji)} {' '.join(emoji[:10])}, hashtags {len(tags)} {' '.join(tags)}")
    never, hits = [x.strip() for x in never.split(",") if x.strip()], 0
    for w in never:
        # the last vowel of a word goes, so "tradicionalno" also finds "tradicionalni"
        stem = r"\w*\s+".join(re.escape(re.sub(r"(?<=\w{4})[aeiou]$", "", x)) for x in w.split())
        for m in re.finditer(r"\b" + stem, t, re.I):
            hits += 1
            print(f"  FORBIDDEN \"{w}\": {' '.join(t[max(0, m.start() - 30):m.end() + 30].split())}")

    if never:
        print(f"forbidden: {hits} found, {len(never)} looked for (a phrase said in other words is found only by reading)")


# ---------------------------------------------------------------- the page

T = {"sr": dict(belongs="Pripada brendu", almost="Skoro pripada", off="Ne pripada brendu", must="Mora da se promeni", should="Trebalo bi", idea="Ideja",
                good="Šta je već vaše", seen="Sada", rule="Brend kaže", fix="Rešenje", after="Neka bude", unchecked="Nije provereno", book="Za brand book", fixed="Popravljeno", done="Nova verzija", new="Predlog nove verzije"),
     "en": dict(belongs="Belongs to the brand", almost="Almost there", off="Doesn't belong to the brand", must="Must change", should="Should change", idea="Idea",
                good="What is already yours", seen="Now", rule="The brand says", fix="The fix", after="Make it", unchecked="Not checked", book="For the brand book", fixed="Fixed", done="The new version", new="A new version, as a proposal")}
CSS = """*{box-sizing:border-box}body{margin:0;background:#f6f5f2;color:#191817;font:17px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1180px;margin:auto;padding:48px 24px 80px}header p{margin:0;color:#5f5b55}h1{font-size:clamp(34px,6vw,60px);line-height:1.05;letter-spacing:-.02em;margin:10px 0 14px}
header .why{font-size:21px;color:#191817;max-width:42em}h2{font-size:21px;margin:44px 0 10px}ul{margin:0;padding-left:20px}li{margin:4px 0}
.group{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:36px;margin-top:44px;align-items:start}.group.text{grid-template-columns:minmax(0,760px)}
.pic{position:sticky;top:20px;margin:0}.pic img{display:block;width:100%}.box{position:absolute;border:3px solid #191817;outline:2px solid #fff}
.n{display:inline-block;min-width:28px;height:28px;padding:0 7px;background:#191817;color:#fff;font-weight:700;font-size:16px;line-height:28px;text-align:center}
.box .n{position:absolute;left:-3px;bottom:100%;outline:2px solid #fff}article{padding:0 0 26px;margin:0 0 26px;border-bottom:1px solid #d5d1c8}
article:last-child{border:0}h3{font-size:22px;line-height:1.25;margin:8px 0 12px}.level{margin-left:10px;color:#5f5b55}.must .level{color:#b3261e;font-weight:600}
dl{display:grid;grid-template-columns:110px minmax(0,1fr);gap:6px 14px;margin:0}dt{color:#5f5b55}dd{margin:0;overflow-wrap:anywhere;white-space:pre-line}.fix{font-weight:600}
.new{display:flex;flex-wrap:wrap;gap:16px}.new img{width:min(100%,420px)}
.sw{display:inline-block;width:.95em;height:.95em;border:1px solid #0005;vertical-align:-.12em;margin-right:4px}
@media(max-width:800px){.group{grid-template-columns:minmax(0,1fr)}.pic{position:relative;top:0}dl{grid-template-columns:1fr;gap:0}dd{margin-bottom:8px}}
@media print{.pic{position:relative;top:0}article{break-inside:avoid}}"""


def report(src, out):
    src = pathlib.Path(src)
    r = json.loads(src.read_text(encoding="utf-8"))
    t, bad = T.get(r.get("lang"), T["en"]), []
    if r.get("verdict") not in ("belongs", "almost", "off"):
        sys.exit("verdict must be belongs, almost or off")
    fs = sorted(r.get("findings") or [], key=lambda f: ["must", "should", "idea"].index(f["level"]))
    first = [f.get("pic") for f in fs]
    fs.sort(key=lambda f: first.index(f.get("pic")))     # numbers follow the page: picture by picture
    for i, f in enumerate(fs, 1):
        f["n"] = i
        bad += [f"{i}: no \"{k}\"" for k in ("title", "seen", "fix") if not f.get(k)]
        if f["level"] != "idea" and not f.get("rule"):
            bad.append(f"{i}: no rule quoted, so it can only be an idea")
        if (b := f.get("box")) and not (f.get("pic") and len(b) == 4 and min(b) >= 0 and b[0] + b[2] <= 100.5 and b[1] + b[3] <= 100.5):
            bad.append(f"{i}: box must be [x, y, w, h] in percent, inside a pic")
    if r["verdict"] == "belongs" and any(f["level"] == "must" for f in fs):
        bad.append("verdict belongs, but there is a must")
    if bad:
        sys.exit("FIX findings.json\n" + "\n".join(bad))
    esc = lambda s: HEX.sub(lambda m: f'<span class="sw" style="background:{m[0]}"></span>{m[0]}', html.escape(str(s)))

    def img(p):
        im = opened(src.parent / p)
        im.thumbnail((1000, 2400))
        b = io.BytesIO()
        im.save(b, "JPEG", quality=86)
        return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

    def item(f):
        rows = [(k, esc(f[k])) for k in ("seen", "rule", "fix") if f.get(k)]
        if f.get("after"): rows.append(("after", esc(f["after"])))
        dl = "".join(f'<dt>{t[k]}</dt><dd{" class=fix" if k in ("fix", "after") else ""}>{v}</dd>' for k, v in rows)
        when = f' · {esc(f["time"])}' if f.get("time") else ""
        level = f["level"]
        cls, label = ("done", t["fixed"]) if f.get("fixed") else (level, t[level])
        return f'<article class="{cls}"><span class="n">{f["n"]}</span><span class="level">{label}{when}</span><h3>{esc(f["title"])}</h3><dl>{dl}</dl></article>'

    groups = collections.OrderedDict()
    for f in fs:
        groups.setdefault(f.get("pic"), []).append(f)
    for p in r.get("pics") or []:
        groups.setdefault(p, [])
    body = ""
    for p, items in groups.items():
        # boxes that start at the same place: the numbers stand side by side
        spots, boxes = [], ""
        for f in items:
            if f.get("box"):
                x, y, w, h = f["box"]
                k = sum(abs(x - a) < 8 and abs(y - b) < 5 for a, b in spots)
                spots.append((x, y))
                boxes += f'<span class="box" style="left:{x}%;top:{y}%;width:{w}%;height:{h}%"><span class="n" style="left:{k * 32 - 3}px">{f["n"]}</span></span>'
        pic = f'<figure class="pic"><img src="{img(p)}" alt="">{boxes}</figure>' if p else ""
        body += f'<section class="group{"" if p else " text"}">{pic}<div>{"".join(map(item, items))}</div></section>'
    ul = lambda k: f'<h2>{t[k]}</h2><ul>{"".join(f"<li>{esc(x)}</li>" for x in r[k])}</ul>' if r.get(k) else ""
    head = "done" if any(f.get("fixed") for f in fs) else "new"
    new = f'<h2>{t[head]}</h2><div class="new">{"".join(f"""<img src="{img(p)}" alt="">""" for p in r["new"])}</div>' if r.get("new") else ""
    doc = f"""<!doctype html><html lang="{'sr-Latn' if t is T['sr'] else 'en'}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Identity check: {html.escape(r.get('piece', ''))}</title><style>{CSS}</style><main><header><p>Identity check · {esc(r.get('brand', ''))} · {esc(r.get('piece', ''))}</p>
<h1>{t[r['verdict']]}</h1><p class="why">{esc(r.get('why', ''))}</p></header>{ul('good')}{body}{new}{ul('unchecked')}{ul('book')}</main></html>"""
    pathlib.Path(out).write_text(doc, encoding="utf-8")
    print(out)


a = sys.argv[1:]
if len(a) == 3 and a[0] == "brand": brand(*a[1:])
elif len(a) == 3 and a[0] == "palette": by_hand(*a[1:])
elif len(a) >= 3 and a[0] == "look": look(a[1:-1], a[-1])
elif len(a) >= 6 and a[0] == "frame" and a[-2] == "--crop": frame(a[1], a[2], a[3:-2], a[-1])
elif len(a) == 4 and a[0] == "crop": cut(*a[1:])
elif len(a) >= 4 and a[0] == "frame": frame(a[1], a[2], a[3:])
elif len(a) in (2, 4, 6) and a[0] == "text" and set(a[2::2]) <= {"--never", "--max-words"}:
    o = dict(zip(a[2::2], a[3::2]))
    text(a[1], o.get("--never", ""), int(o.get("--max-words", 0)))
elif len(a) == 3 and a[0] == "report": report(*a[1:])
else: sys.exit(__doc__)
