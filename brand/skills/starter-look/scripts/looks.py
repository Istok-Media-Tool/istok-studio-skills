#!/usr/bin/env python3
"""
Starter looks: one post, drawn in ready-made looks, for people who don't want an identity.

  looks.py post.json --round 1 --out DIR             three looks and an overview with numbers 1 2 3
  looks.py post.json --look marker --color "#C9252B" --out DIR      one post in the saved look
  looks.py post.json --look card+shout --out DIR     a mix: the layout of one look, the letters of another
  looks.py --list

post.json: {"headline": ["Line one", "line two"],       lines broken by hand, 1-4
            "headline_tall": ["Line", "one", "line two"],  optional: the same words in 3-5 short lines, for
                                                        posts without a photo and for narrow columns
            "sub": ["Smaller line", "second line"],     0-2 lines
            "offer": "-20%",                            optional, only what the person said
            "photo": "cake.jpg", "photo_pos": "50% 60%",  optional; the path is relative to post.json
            "photo_pos_wide": "50% 10%",                optional: the crop for looks that show a wide part
            "text": "bottom",                           when a face or the product is in the top third
            "focus": [0.72, 0.65, 0.13]}                optional: what the marker circles, on the FINISHED
                                                        post: x, y, radius as parts of the width / height
Needs Google Chrome, Pillow and internet (the letters come from Google Fonts).
"""
import argparse, colorsys, html, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat
W, H, M = 1080, 1350, 70

# letters: css family (second name = Cyrillic), weight, tracking em, line height, capitals, Google Fonts query
FONTS = {
    "inter":  ("'Inter'", 800, -.055, 1.0, False, ["Inter:wght@600;800"]),
    "shout":  ("'Big Shoulders','Oswald'", 900, 0, 1.08, True, ["Big+Shoulders:wght@700;900", "Oswald:wght@700"]),
    "marker": ("'Caveat Brush','Caveat'", 400, 0, .95, False, ["Caveat+Brush", "Caveat:wght@700"]),
    "slab":   ("'Bitter'", 800, -.03, 1.05, False, ["Bitter:wght@600;800"]),
    "round":  ("'Rubik'", 700, -.025, 1.08, False, ["Rubik:wght@500;700"]),
    "till":   ("'JetBrains Mono'", 700, -.05, 1.15, False, ["JetBrains+Mono:wght@500;700"]),
    "book":   ("'Source Serif 4'", 600, -.035, 1.03, False, ["Source+Serif+4:opsz,wght@8..60,500;8..60,600"]),
    "wide":   ("'Unbounded'", 700, -.045, 1.12, False, ["Unbounded:wght@500;700"]),
    "sport":  ("'Barlow Condensed','Oswald'", 800, -.01, .95, True, ["Barlow+Condensed:ital,wght@1,600;1,800", "Oswald:wght@700"]),
}
# look: (layout, letters, how to describe it to the person)
LOOKS = {
    "reel":    ("full", "inter", "calm: the photo fills the post, clean bold letters"),
    "poster":  ("block", "shout", "loud: huge letters on a strong colour"),
    "marker":  ("drawn", "marker", "by hand: written over the photo with a marker"),
    "print":   ("print", "slab", "warm: the photo as a print lying on colour"),
    "labels":  ("strips", "round", "cheerful: every line on its own coloured label"),
    "receipt": ("paper", "till", "witty: the text on a till receipt"),
    "card":    ("card", "book", "quiet: photo on top, a white card with book letters"),
    "frame":   ("frame", "wide", "modern: a thick coloured frame and wide letters"),
    "sport":   ("side", "sport", "fast: slanted capitals, colour on one side"),
}
ROUNDS = [["reel", "poster", "marker"], ["print", "labels", "receipt"], ["card", "frame", "sport"]]

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def lum(c):
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = (f(x / 255) for x in c); return .2126 * r + .7152 * g + .0722 * b
def contrast(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x + .05) / (y + .05)
def ink(bg): return "#FFFFFF" if contrast((255,) * 3, bg) >= 3.6 else "#141414"

def photo_colours(im):
    """Up to three strong colours that really are in the photo, made full enough to stand behind letters."""
    bins = {}
    for p in im.convert("RGB").resize((160, 200)).getdata():
        h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in p))
        if s < .45 or v < .28: continue
        wood = .06 if .02 < h < .13 and v < .85 else 1     # tables, floors and skin are everywhere
        b = bins.setdefault(round(h * 30) % 30, [0, []]); b[0] += s ** 3 * v * wood; b[1].append((s * v, h, s, v))
    if not bins or max(b[0] for b in bins.values()) < 9: return ["#1F3D2B"]      # a grey photo: deep green
    out = []
    for _, px in sorted(bins.values(), key=lambda b: -b[0])[:3]:
        px.sort(reverse=True); h, s, v = px[len(px) // 4][1:]
        r = colorsys.hsv_to_rgb(h, min(1, max(s, .74)), min(.78, max(v, .38)))
        out.append("#%02X%02X%02X" % tuple(round(x * 255) for x in r))
    return out

def region(im, box):
    """(average colour, busy?) of a part of the finished post, 0-1 coordinates."""
    c = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    edges = ImageStat.Stat(c.convert("L").filter(ImageFilter.GaussianBlur(3)).filter(ImageFilter.FIND_EDGES)).mean[0]
    spread = ImageStat.Stat(c.convert("L")).stddev[0]
    return tuple(map(int, ImageStat.Stat(c.convert("RGB")).mean[:3])), edges > 4 or spread > 46

def esc(s): return html.escape(str(s))
def lines(a, cls="", style=""): return "".join(f'<span class="{cls}" style="{style}">{esc(x)}</span>' for x in a)

def page(post, layout, letters, colour, photo, im):
    fam, wt, track, lh, caps, q = FONTS[letters]
    c, on = colour, ink(rgb(colour))
    head, sub, offer = (post.get("headline_tall") if not photo or layout == "side" else None) or post["headline"], post.get("sub") or [], post.get("offer")
    pos = post.get("photo_pos", "50% 50%")
    if layout in ("block", "print", "card", "frame"): pos = post.get("photo_pos_wide", pos)
    down = bool(photo) and post.get("text") == "bottom"
    small = 600 if letters in ("inter", "slab", "book") else 500 if letters in ("round", "till", "wide") else 400 if letters == "marker" else 700
    def H1(w, h, mx, col, extra="", cls=""):   # the letters shrink until every line fits
        return f'<h1 class="fit {cls}" data-w={w} data-h={h} data-max={mx} style="color:{col};{extra}">{lines(head)}</h1>'
    def SUB(size, col, extra=""):
        return f'<p class=fit data-w={W - 2 * M} data-h=400 data-max={size} style="color:{col};font-weight:{small};line-height:1.28;letter-spacing:{0 if letters != "inter" else -.02}em;{extra}">{lines(sub)}</p>' if sub else ""
    def OFF(bg, fg, extra=""): return f'<b class=off style="background:{bg};color:{fg};{extra}">{esc(offer)}</b>' if offer else ""
    ph = lambda st: f'<div style="background:url({photo}) {pos}/cover;{st}"></div>' if photo else ""
    bg = f'<div style="inset:0;background:{c}"></div>'
    at = lambda x, y, inner, st="": f'<div style="left:{x}px;top:{y}px;{st}">{inner}</div>'
    low = lambda inner, x=M, y=M, st="": f'<div style="left:{x}px;bottom:{y}px;{st}">{inner}</div>'
    box = lambda f, b: f'<p class="fit boxes" data-w={W - 2 * M} data-h=400 data-max=42 style="color:{f};--b:{b};font-weight:{small}">{lines(sub)}</p>' if sub else ""
    if layout == "full":
        if not photo: return bg + at(M, 84, H1(940, 860, 210, on)) + low(OFF(on, c) + box("#fff", "#000") if on == "#FFFFFF" else OFF(on, c) + box("#fff", "#141414"))
        avg, busy = region(im, (0, .55, 1, .95) if down else (0, .04, 1, .36))
        h = H1(900, 400, 150, "#fff", "--b:#000", "boxes") if busy else H1(940, 430, 170, "#111" if lum(avg) > .3 else "#fff")
        if down: return ph("inset:0") + low(OFF(c, on) + h + '<br>' + box("#fff", "#000"))
        return ph("inset:0") + at(M, 84, h) + low(OFF(c, on) + box("#fff", "#000"))
    if layout == "block":
        big = f'<h1 class=wide data-w={W - 2 * 52} data-h={430 if photo else 900} style="color:{on}">{lines(head)}</h1>'
        s = SUB(54, on, "margin-top:22px")
        if not photo: return bg + at(52, 60, big) + low(OFF(on, c) + s, 52, 60)
        return f'<div style="inset:0;display:flex;flex-direction:column"><div class=flow style="background:{c};padding:52px 52px 34px">{big}{s}</div>{ph("flex:1")}</div>' + low(OFF(c, on), 52, 52)
    if layout == "drawn":
        st = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
        if not photo:
            pen = c if lum(rgb(c)) < .3 else "#1D2B4F"
            return f'<div style="inset:0;background:#F1F3F5"></div>' + at(M, 100, H1(930, 780, 250, pen, "transform:rotate(-3deg);transform-origin:0 0;margin-top:40px") + f'<svg width=640 height=60 {st} stroke="{pen}" stroke-width="13" style="margin-top:26px"><path d="M14 34c150-22 330-26 600-8"/></svg>') + low(OFF(pen, "#fff", "transform:rotate(-2deg)") + SUB(78, pen, "transform:rotate(-1.5deg)"))
        avg, busy = region(im, (0, .55, 1, .85) if down else (0, .04, 1, .32)); av2, busy2 = region(im, (.05, .81, .7, .96))
        pen = c if contrast(rgb(c), avg) >= 3 else ("#141414" if lum(avg) > .3 else "#FFFFFF")
        h = H1(860, 380, 165, c if lum(rgb(c)) < .3 else "#141414", "--b:#fff;transform:rotate(-2.5deg)", "boxes") if busy else H1(860, 380, 175, pen, "transform:rotate(-3deg)")
        ring = ""
        if post.get("focus"):
            x, y, r = post["focus"][0] * W, post["focus"][1] * H, post["focus"][2] * W
            rp = c if not busy or lum(rgb(c)) < .3 else "#FFFFFF"
            # an open loop that overshoots, the way a hand closes a circle
            ring = f'<svg style="left:0;top:0" width={W} height={H} {st} stroke="{rp}" stroke-width="12"><path transform="translate({x} {y}) scale({r / 100})" vector-effect="non-scaling-stroke" d="M-38-88C20-118 92-78 100-8 108 62 52 104-10 100-74 96-108 44-98-14-90-62-50-98 22-104"/></svg>'
        s = f'<p class="fit boxes" data-w=900 data-h=300 data-max=54 style="color:#141414;--b:#fff;transform:rotate(-1.5deg)">{lines(sub)}</p>' if (busy2 or down) and sub else SUB(76, "#141414" if lum(av2) > .3 else "#fff", "transform:rotate(-1.5deg);line-height:1.05")
        if down: return ph("inset:0") + ring + low(OFF(c, on, "transform:rotate(-2deg)") + h + '<br>' + s)
        return ph("inset:0") + ring + at(M + 10, 100, h) + low(OFF(c, on, "transform:rotate(-2deg)") + s)
    if layout == "print":
        if not photo: return bg + f'<div class=flow style="left:80px;right:80px;top:90px;bottom:90px;background:#fff;transform:rotate(-1.6deg);padding:80px 70px">{H1(780, 760, 170, "#141414")}</div>' + low(OFF(c, on) + SUB(46, "#141414"), 150, 170, "transform:rotate(-1.6deg)")
        return bg + ph("left:120px;top:76px;width:840px;height:770px;border:26px solid #fff;border-bottom-width:64px;transform:rotate(-2.2deg)") + f'<div class=flow style="left:{M}px;right:{M}px;top:905px;bottom:56px;display:flex;flex-direction:column;justify-content:space-between">{H1(940, 270, 118, on)}<div class=flow>{SUB(44, on)}</div></div>' + (f'<div style="right:46px;top:96px;transform:rotate(4deg)">{OFF("#141414", "#fff")}</div>' if offer else "")
    if layout == "strips":
        h = H1(860 if photo else 900, 470 if photo else 930, 128 if photo else 230, on if photo else c, f"--b:{c if photo else on}", "boxes tilt")
        if down: return ph("inset:0") + low(OFF("#141414", "#fff", "transform:rotate(-2deg)") + h + '<br>' + box("#141414", "#fff"))
        return (ph("inset:0") if photo else bg) + at(M, 90, h) + low(OFF("#141414", "#fff", "transform:rotate(-2deg)") + box("#141414", "#fff"))
    if layout == "paper":
        rows = "".join(f"<i><u>{esc(x)}</u></i>" for x in sub)
        rows = f'<div class="fit rows" data-w=620 data-h=300 data-max=34>{rows}</div>' if sub else ""
        slip = f'<div class=slip style="zoom:{.84 if photo and offer else 1}">{H1(620, 420 if photo else 560, 92 if photo else 104, "#141414")}<hr>{rows}{f"<hr><div class=sum>{esc(offer)}</div>" if offer else ""}<div class=bars></div></div>'
        if down: return ph("inset:0") + f'<div style="left:60px;bottom:-24px;transform:rotate(-1.4deg);transform-origin:0 100%">{slip}</div>'
        return (ph("inset:0") if photo else bg) + (f'<div style="left:60px;top:0;transform:rotate(-1.4deg);transform-origin:0 0">{slip}</div>' if photo else f'<div style="left:170px;top:150px;transform:rotate(-1.8deg)">{slip}</div>')
    if layout == "card":
        inner = f'<i style="display:block;width:96px;height:12px;background:{c};margin-bottom:34px"></i>{H1(920, 270 if photo else 800, 116 if photo else 176, "#141414")}'
        if not photo: return f'<div style="inset:0;background:#fff"></div><div style="left:0;right:0;bottom:0;height:300px;background:{c}"></div>' + at(M, 100, inner) + low(OFF(on, c) + SUB(48, on), M, 80)
        return ph("left:0;right:0;top:0;height:830px") + f'<div class=flow style="left:0;right:0;bottom:0;top:830px;background:#fff;padding:56px {M}px 60px;display:flex;flex-direction:column;justify-content:space-between"><div class=flow>{inner}</div><div class=flow>{SUB(42, "#4A4A4A")}</div></div>' + (at(M, 700, OFF(c, on)) if offer else "")
    if layout == "frame":
        if not photo: return bg + f'<div style="inset:44px;border:10px solid {on}"></div>' + at(110, 120, H1(860, 760, 150, on)) + low(OFF(on, c) + SUB(40, on), 110, 116)
        return bg + ph("left:44px;right:44px;top:44px;height:860px") + f'<div class=flow style="left:44px;right:44px;top:945px;bottom:48px;display:flex;flex-direction:column;justify-content:space-between">{H1(990, 250, 106, on)}<div class=flow>{SUB(36, on)}</div></div>' + (at(44, 770, OFF(c, on)) if offer else "")
    if layout == "side":
        if not photo: return bg + at(M, 84, H1(940, 880, 300, on)) + low(OFF(on, c) + SUB(56, on))
        return ph("left:400px;right:0;top:0;bottom:0") + f'<div style="inset:0;background:{c};clip-path:polygon(0 0,610px 0,450px 100%,0 100%)"></div>' + at(52, 70, H1(445, 760, 190, on)) + low(OFF(on, c) + (f'<p style="font-size:44px;line-height:1.12;font-weight:600;width:370px;white-space:normal;color:{on}">{lines(sub, "", "margin-bottom:.35em")}</p>' if sub else ""), 52, 64)
    sys.exit(f"unknown layout {layout}")

JS = """document.fonts.load("800 40px "+F,"čćšžđ Ж").then(()=>document.fonts.ready).then(()=>{
const size=(e,s)=>e.style.fontSize=s+'px';
document.querySelectorAll('.fit').forEach(e=>{let s=+e.dataset.max;for(size(e,s);s>18&&(e.offsetWidth>e.dataset.w||e.offsetHeight>e.dataset.h);s-=2)size(e,s-2)});
document.querySelectorAll('.wide').forEach(e=>{const k=[...e.children];const go=cap=>k.forEach(x=>{size(x,100);size(x,Math.min(cap,100*e.dataset.w/x.offsetWidth))});let cap=520;for(go(cap);cap>40&&e.offsetHeight>e.dataset.h;)go(cap-=6)});
const bad=[];document.querySelectorAll('h1 span,p span,.off,.sum,u').forEach(e=>{const r=e.getBoundingClientRect();if(r.left<20||r.top<16||r.right>1064||r.bottom>1336)bad.push('outside: '+e.textContent)});
document.querySelectorAll('p,.rows').forEach(e=>{if(parseFloat(getComputedStyle(e).fontSize)<26)bad.push('too small: '+e.textContent)});
const a=document.querySelector('h1').getBoundingClientRect(),b=document.querySelector('p');if(b){const r=b.getBoundingClientRect();if(r.top<a.bottom-4&&r.left<a.right&&r.right>a.left)bad.push('text over text')}
if(![...document.fonts].some(f=>f.status==='loaded'))bad.push('letters not loaded, is there internet?');
document.documentElement.dataset.bad=bad.join(' | ')})"""

def css(letters):
    fam, wt, track, lh, caps, q = FONTS[letters]
    links = "".join(f'<link rel=stylesheet href="https://fonts.googleapis.com/css2?family={x}&display=block">' for x in q)
    return links + f"""<style>*{{margin:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;font-family:{fam},sans-serif;background:#fff;font-synthesis:none}}
body>*{{position:absolute}}h1,p{{width:max-content;white-space:nowrap}}h1 span,p span{{display:block}}
h1{{font-weight:{wt};letter-spacing:{track}em;line-height:{lh};{'text-transform:uppercase;' if caps else ''}{'font-style:italic' if letters == 'sport' else ''}}}{'p{font-style:italic}' if letters == 'sport' else ''}
.wide span{{width:max-content;line-height:{max(lh, 1.0) if letters == 'shout' else lh + .04}}}
br{{line-height:28px}}.boxes{{line-height:1.12}}.boxes span{{width:max-content;background:var(--b);padding:.2em .42em .24em;margin-bottom:.1em}}h1.boxes span{{padding:.07em .2em .12em;margin-bottom:.06em}}
.tilt span{{margin-bottom:.13em!important}}.tilt span:nth-child(odd){{transform:rotate(-2deg)}}.tilt span:nth-child(even){{transform:rotate(1.2deg);margin-left:.35em}}
.off{{display:block;width:max-content;font-size:92px;line-height:1;font-weight:{wt};padding:18px 28px 22px;margin-bottom:26px;letter-spacing:{track / 2}em;white-space:nowrap}}
.slip{{background:#fff;padding:64px 50px 40px;width:720px;box-shadow:0 14px 34px rgba(0,0,0,.28);clip-path:polygon(-9% 0,109% 0,109% 104%,-9% 104%)}}.slip hr{{border:0;border-top:5px dashed #141414;margin:34px 0}}
.rows{{width:max-content;white-space:nowrap}}.rows i{{display:block;font-style:normal;line-height:1.45;font-weight:500;letter-spacing:-.04em}}.rows u{{text-decoration:none}}.sum{{font-size:92px;font-weight:700;letter-spacing:-.06em}}
.bars{{height:70px;margin-top:38px;background:repeating-linear-gradient(90deg,#141414 0 6px,#fff 6px 11px,#141414 11px 14px,#fff 14px 24px,#141414 24px 34px,#fff 34px 39px)}}</style>"""

def chrome():
    for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe", shutil.which("google-chrome"), shutil.which("chromium")):
        if p and os.path.exists(p): return p
    sys.exit("Google Chrome is needed to draw the posts.")

def draw(post, base, look, colour, out):
    if "+" in look:
        a, b = look.split("+"); layout, letters = LOOKS[a][0] if a in LOOKS else a, LOOKS[b][1] if b in LOOKS else b
    else:
        if look not in LOOKS: sys.exit(f"unknown look {look}: {', '.join(LOOKS)}")
        layout, letters = LOOKS[look][:2]
    if letters not in FONTS: sys.exit(f"unknown letters {letters}: {', '.join(FONTS)}")
    with tempfile.TemporaryDirectory() as t:
        t, photo, im = Path(t), None, None
        if post.get("photo"):
            src = ImageOps.exif_transpose(Image.open(base / post["photo"])).convert("RGB"); src.thumbnail((2400, 2400)); src.save(t / "photo.jpg", quality=94); photo = "photo.jpg"
            px, py = (float(x) / 100 for x in re.findall(r"[\d.]+", post.get("photo_pos", "50% 50%"))[:2])
            im = ImageOps.fit(src, (W, H), centering=(px, py))
        body = page(post, layout, letters, colour, photo, im)
        fam = json.dumps(FONTS[letters][0].split(",")[0])
        (t / "p.html").write_text(f"<!doctype html><meta charset=utf-8>{css(letters)}<body>{body}<script>const F={fam};{JS}</script>", encoding="utf-8")
        cmd = [chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--virtual-time-budget=9000", f"--window-size={W},{H}"]
        url = (t / "p.html").as_uri()
        # the picture and the check at the same time, each Chrome with a profile of its own
        shot = subprocess.Popen(cmd + [f"--user-data-dir={t / 'a'}", f"--screenshot={Path(out).resolve()}", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        dom = subprocess.run(cmd + [f"--user-data-dir={t / 'b'}", "--dump-dom", url], capture_output=True).stdout.decode("utf-8", "replace")
        shot.wait()
    m = re.search(r'data-bad="([^"]*)"', dom)
    if not Path(out).exists() or not m: sys.exit(f"{look}: the post was not drawn")
    return html.unescape(m[1])

def overview(files, out, first=1):
    """The posts side by side with their numbers, to choose from."""
    w, h, g = 720, 900, 40
    o = Image.new("RGB", (len(files) * (w + g) + g, h + 2 * g + 90), "#E9E9E9"); d = ImageDraw.Draw(o)
    f = ImageFont.load_default(60)
    for i, p in enumerate(files):
        x = g + i * (w + g); o.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x, g + 80)); d.text((x, 22), str(i + first), fill="#141414", font=f)
    o.save(out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("post", nargs="?"); ap.add_argument("--round", type=int); ap.add_argument("--look", help="one look, a mix a+b, or several with commas")
    ap.add_argument("--color"); ap.add_argument("--first", type=int, help="number of the first picture in the overview"); ap.add_argument("--out", default="."); ap.add_argument("--list", action="store_true"); a = ap.parse_args()
    if a.list or not a.post:
        for i, r in enumerate(ROUNDS, 1): print(f"round {i}:"); [print(f"  {k:8} {LOOKS[k][2]}") for k in r]
        print("letters for a mix:", ", ".join(FONTS)); sys.exit()
    path = Path(a.post).resolve(); post = json.loads(path.read_text(encoding="utf-8")); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if not post.get("headline"): sys.exit("post.json needs a headline: a list of lines")
    if a.color and not re.fullmatch(r"#[0-9A-Fa-f]{6}", a.color): sys.exit("--color is #RRGGBB")
    if a.round and a.round > len(ROUNDS): sys.exit(f"the ready looks end at round {len(ROUNDS)}: from here mix them (--look card+shout,poster+slab,...)")
    names = ROUNDS[a.round - 1] if a.round else (a.look or "reel").split(",")
    found = [] if a.color or not post.get("photo") else photo_colours(Image.open(path.parent / post["photo"]))
    colour = (a.color or (found or [""])[0]).upper()
    if not colour: sys.exit("no photo to take a colour from: give one with --color, a deep full colour that fits the subject")
    first = a.first or (3 * a.round - 2 if a.round else 1)
    files, bad = [out / f"{path.stem}-{n.replace('+', '-')}.png" for n in names], []
    for f in files: f.unlink(missing_ok=True)          # never show an old picture as a new one
    with ThreadPoolExecutor(3) as pool: flaws = list(pool.map(lambda x: draw(post, path.parent, x[0], colour, x[1]), zip(names, files)))
    for i, (n, p, b) in enumerate(zip(names, files, flaws), first):
        print(f"{i} {n:12} {p}" + (f"   FIX: {b}" if b else "")); bad += [b] if b else []
    if len(files) > 1: ov = out / f"{path.stem}-overview{(first + 2) // 3}.png"; overview(files, ov, first); print("overview", ov)
    print("colour", colour + (f"   also in the photo: {', '.join(found[1:])}" if found[1:] else "")); sys.exit(1 if bad else 0)
