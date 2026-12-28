#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow", "playwright", "imageio-ffmpeg"]
# ///
"""Redesigns an Instagram feed. Run with uv, which fetches what it needs. DIR is the work folder.

uv run feed.py start posts.json DIR OWNER     saves the covers from Apify instagram-scraper JSON into DIR/before/NN.jpg and
                                              DIR/items.json (number, kind, date, caption, link). Newest is 01, pinned first
uv run feed.py start --shots FOLDER DIR OWNER the same from cover pictures the person sent (sorted by file name = newest first);
                                              then set "kind" of every item in items.json by hand: reel, carousel or image
uv run feed.py media DIR NN [NN ...]          saves the inner slides and the video of these posts into DIR/media (needs start from Apify)
uv run feed.py frames DIR NN [SECONDS ...]    frames of the video of post NN (after media): without seconds one sheet with times,
                                              with seconds full frames DIR/media/NN-3.2s.png
uv run feed.py cutout IN OUT.png              cuts out the person or thing in front (Mac, on this computer, free)
uv run feed.py copy DIR NEW                   an empty work folder with the same posts, for drawing another system
uv run feed.py compare OUT.jpg NN,NN,NN DIR [DIR ...]  the same posts in every system, one row per folder
uv run feed.py sheet DIR before|after OUT.jpg every cover on one sheet, three in a row as on the profile, next rows in the next block
uv run feed.py draw DIR [NN ...]              draws DIR/covers.html into DIR/after/NN.jpg and checks every cover
uv run feed.py page DIR [sr|en]               DIR/page/index.html: the profile Now / New, opens without the internet
uv run feed.py zip DIR OUT.zip [sr|en]        covers to swap now, covers for later, and a list with links

covers.html: one <style> and one <section id="n07"> per cover. Size comes from items.json: reel 1080x1920, else 1080x1350."""
import concurrent.futures, html, io, json, pathlib, platform, re, shutil, subprocess, sys, tempfile, unicodedata, urllib.request, zipfile

PIC = {".jpg", ".jpeg", ".png", ".webp"}
KIND = {"Video": "reel", "Sidecar": "carousel", "Image": "image"}


def load(d):
    f = pathlib.Path(d) / "items.json"
    return json.loads(f.read_text()) if f.exists() else sys.exit(f"no items.json in {d}: run start first")


def get(url):
    if not url.startswith("https://"):
        raise ValueError("not an https link")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
        return r.read()


def save(data, to):
    from PIL import Image, ImageOps
    ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB").save(to, quality=92)


def start(src, d, owner, shots=False):
    d = pathlib.Path(d)
    if (d / "items.json").exists():
        sys.exit(f"{d}/items.json is already there. Use a new folder, so nothing is lost.")
    (d / "before").mkdir(parents=True, exist_ok=True)
    owner = owner.lstrip("@").lower()
    if shots:
        files = sorted(p for p in pathlib.Path(src).iterdir() if p.suffix.lower() in PIC) or sys.exit(f"no pictures in {src}")
        rows = [dict(kind="?", date="", caption="", url="", owner=owner, pinned=False, likes=None) for _ in files]
        jobs = [p.read_bytes for p in files]
    else:
        raw = json.loads(pathlib.Path(src).read_text())
        raw = [x for x in (raw if isinstance(raw, list) else raw.get("items", [])) if x.get("displayUrl")]
        raw = list({x.get("shortCode") or x["displayUrl"]: x for x in raw}.values())
        raw.sort(key=lambda x: x.get("timestamp") or "", reverse=True)
        raw.sort(key=lambda x: not x.get("isPinned"))
        rows = [dict(kind=KIND.get(x.get("type"), "image"), date=(x.get("timestamp") or "")[:10], caption=x.get("caption") or "",
                     url=x.get("url") or "", owner=(x.get("ownerUsername") or owner).lower(), pinned=bool(x.get("isPinned")),
                     likes=x["likesCount"] if (x.get("likesCount") or -1) >= 0 else None, video=x.get("videoUrl") or "",
                     slides=[c.get("displayUrl") for c in x.get("childPosts") or [] if c.get("displayUrl")]) for x in raw]
        jobs = [lambda u=x["displayUrl"]: get(u) for x in raw]
    w = max(2, len(str(len(rows))))
    for i, r in enumerate(rows, 1):
        r["n"], r["title"], r["keep"] = str(i).zfill(w), "", r["owner"] != owner

    def one(i):
        try:
            save(jobs[i](), d / "before" / f"{rows[i]['n']}.jpg")
        except Exception as e:
            return f"{rows[i]['n']} not saved: {e}"
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        bad = [b for b in ex.map(one, range(len(rows))) if b]
    (d / "items.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    n = {k: sum(r["kind"] == k and not r["keep"] for r in rows) for k in ("reel", "carousel", "image", "?")}
    print(f"{len(rows)} posts:", ", ".join(f"{v} {k}" for k, v in n.items() if v))
    pins = [r["n"] for r in rows if r["pinned"]]
    if pins:
        print("pinned, always on top of the profile:", *pins)
    other = [r["n"] for r in rows if r["keep"]]
    if other:
        print("posts of other accounts, they stay as they are:", *other)
    print(*bad, sep="\n")


def media(d, nums):
    d = pathlib.Path(d)
    (d / "media").mkdir(exist_ok=True)
    for r in load(d):
        if r["n"] not in nums:
            continue
        try:
            for k, u in enumerate(r.get("slides") or [], 1):
                save(get(u), d / "media" / f"{r['n']}-{k}.jpg")
            if r.get("video"):
                (d / "media" / f"{r['n']}.mp4").write_bytes(get(r["video"]))
            print(r["n"], "ok", len(r.get("slides") or []), "slides", "+ video" if r.get("video") else "")
        except Exception as e:
            print(r["n"], "not saved:", e, "(links from Apify live only a few days)")


def cover(d, r, which):
    d = pathlib.Path(d)
    a = d / "after" / f"{r['n']}.jpg"
    b = d / "before" / f"{r['n']}.jpg"
    f = a if which == "after" and a.exists() and not r["keep"] else b
    return f if f.exists() else None


def ffmpeg():
    import imageio_ffmpeg
    return shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe()


def frames(d, n, secs):
    m = pathlib.Path(d) / "media"
    v = m / f"{n}.mp4"
    if not v.exists():
        sys.exit(f"no {v}: run media {n} first")
    run = lambda *x: subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", *x], check=True)
    if secs:
        for t in secs:
            o = m / f"{n}-{float(t):g}s.png"
            run("-ss", t, "-i", str(v), "-frames:v", "1", str(o))
            print(o if o.exists() else f"no frame at {t} s")
        return
    from PIL import Image, ImageDraw, ImageFont
    info = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(v)], capture_output=True, text=True).stderr
    h, mi, se = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info).groups()
    step = max(.5, (int(h) * 3600 + int(mi) * 60 + float(se)) / 40)
    with tempfile.TemporaryDirectory() as tmp:
        run("-i", str(v), "-vf", f"fps=1/{step}:start_time=0:round=down,scale=180:-2", f"{tmp}/%03d.jpg")
        fs = sorted(pathlib.Path(tmp).glob("*.jpg"))
        w, hh = Image.open(fs[0]).size
        s = Image.new("RGB", (10 * (w + 4), -(-len(fs) // 10) * (hh + 26)), "white")
        dr, font = ImageDraw.Draw(s), ImageFont.load_default(18)
        for i, f in enumerate(fs):
            x, y = i % 10 * (w + 4), i // 10 * (hh + 26)
            dr.text((x + 2, y), f"{i * step:.1f} s", fill="black", font=font)
            s.paste(Image.open(f), (x, y + 24))
        s.save(m / f"{n}-frames.jpg", quality=86)
    print(m / f"{n}-frames.jpg", len(fs), "frames")


CUT = """import Vision
import CoreImage
import Foundation
let a = CommandLine.arguments
guard let img = CIImage(contentsOf: URL(fileURLWithPath: a[1]), options: [.applyOrientationProperty: true]) else { print("can't read the picture"); exit(1) }
let h = VNImageRequestHandler(ciImage: img), r = VNGenerateForegroundInstanceMaskRequest()
try h.perform([r])
guard let o = r.results?.first else { print("nothing in front found"); exit(1) }
let b = try o.generateMaskedImage(ofInstances: o.allInstances, from: h, croppedToInstancesExtent: false)
try CIContext().writePNGRepresentation(of: CIImage(cvPixelBuffer: b), to: URL(fileURLWithPath: a[2]), format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
"""


def cutout(src, out):
    if platform.system() != "Darwin" or int(platform.mac_ver()[0].split(".")[0]) < 14 or not shutil.which("swift"):
        sys.exit("The free cut-out needs a Mac with macOS 14 and Apple's command line tools. Use the photo with its background in a frame, or a background removal model on FAL (say the price first).")
    with tempfile.TemporaryDirectory() as tmp:
        f = pathlib.Path(tmp) / "cut.swift"
        f.write_text(CUT)
        x = subprocess.run(["swift", str(f), str(pathlib.Path(src).resolve()), str(pathlib.Path(out).resolve())], capture_output=True, text=True, timeout=120)
    if x.returncode or not pathlib.Path(out).exists():
        sys.exit("no cut-out: " + (x.stdout + x.stderr).strip()[-300:])
    from PIL import Image
    im = Image.open(out)
    box = im.getchannel("A").getbbox()
    print(out, im.size, "the cut-out itself is at x %d-%d, y %d-%d" % (box[0], box[2], box[1], box[3]) if box else "empty")


def copy(d, new):
    new = pathlib.Path(new)
    if new.exists():
        sys.exit(f"{new} is already there")
    new.mkdir(parents=True)
    shutil.copy(pathlib.Path(d) / "items.json", new)
    for f in ("before", "media", "a"):
        if (pathlib.Path(d) / f).is_dir():
            shutil.copytree(pathlib.Path(d) / f, new / f)
    print(new)


def grid(cells, out, cols, blocks=1):
    """cells: (label, picture or None, red). Three columns to a block, as on the profile."""
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    w, h, g, top, gap = 240, 320, 4, 26, 40
    rows = -(-len(cells) // (cols * blocks))
    bw = cols * (w + g)
    s = Image.new("RGB", (blocks * bw + (blocks - 1) * gap, rows * (h + top + g)), "#d8d8d8")
    dr, font = ImageDraw.Draw(s), ImageFont.load_default(20)
    for i, (label, f, red) in enumerate(cells):
        b, k = divmod(i, cols * rows)
        x, y = b * (bw + gap) + k % cols * (w + g), k // cols * (h + top + g)
        dr.text((x + 2, y), label, fill="#c00000" if red else "black", font=font)
        if f:
            s.paste(ImageOps.fit(Image.open(f).convert("RGB"), (w, h)), (x, y + top))
    s.save(out, quality=88)
    print(out, s.size, len(cells), "covers")


def sheet(d, which, out):
    cells = []
    for r in load(d):
        f = cover(d, r, which)
        old = which == "after" and not r["keep"] and f and f.parent.name == "before"
        cells.append((r["n"] + (" pinned" if r["pinned"] else "") + (" OLD, not drawn" if old else ""), f, old))
    grid(cells, out, 3, max(1, min(3, -(-len(cells) // 15))))


def compare(out, nums, dirs):
    cells = [(f"{n}  {pathlib.Path(d).name}", f if (f := pathlib.Path(d) / "after" / f"{n}.jpg").exists() else None, not f.exists()) for d in dirs for n in nums]
    grid(cells, out, len(nums))


# What the eye may miss, measured on the drawn page. The profile shows the middle 3:4 of every cover.
CHECK = """async (el) => { const R = el.getBoundingClientRect(), reel = R.height > 1500, out = new Set(), lines = [];
 const cut = reel ? 240 : 0, side = reel ? 0 : 34, fams = new Set(), urls = new Set();
 const cx = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
 const width = f => { cx.font = '80px ' + f; return cx.measureText('mWil1Qg').width };
 const missing = f => ['monospace', 'serif'].every(g => width('"' + f + '",' + g) == width(g));
 const scale = e => { let k = 1; for (; e && e != el; e = e.parentElement) { const t = getComputedStyle(e).transform; if (t != 'none') { const m = new DOMMatrix(t); k *= Math.hypot(m.a, m.b) } } return k };
 const clear = (i, x, y) => { const b = i.getBoundingClientRect(); if (i.tagName != 'IMG' || getComputedStyle(i).objectFit != 'fill') return false;
  try { cx.canvas.width = cx.canvas.height = 1; cx.drawImage(i, (x - b.left) / b.width * i.naturalWidth, (y - b.top) / b.height * i.naturalHeight, 1, 1, 0, 0, 1, 1); return cx.getImageData(0, 0, 1, 1).data[3] < 40 } catch { return false } };
 const over = (p, x, y) => { for (const t of document.elementsFromPoint(x, y)) { if (t == p || p.contains(t) || t.contains(p)) return false; if (t.tagName == 'IMG' ? !clear(t, x, y) : getComputedStyle(t).backgroundColor != 'rgba(0, 0, 0, 0)' || getComputedStyle(t).backgroundImage != 'none') return true } return false };
 for (const e of [el, ...el.querySelectorAll('*')]) { if (e.tagName == 'IMG' && !e.naturalWidth) out.add('picture missing: ' + e.getAttribute('src'));
  if (e.tagName == 'image') urls.add(e.href.baseVal); for (const m of getComputedStyle(e).backgroundImage.matchAll(/url\\("?(.*?)"?\\)/g)) urls.add(m[1]) }
 for (const u of urls) if (!u.startsWith('#')) { const i = new Image(); i.src = u; try { await i.decode() } catch { out.add('picture missing: ' + u.split('/').pop().slice(0, 60)) } }
 const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
 while (w.nextNode()) { const t = w.currentNode, p = t.parentElement; if (!t.data.trim() || ['STYLE','SCRIPT'].includes(p.tagName)) continue;
  if (!p.checkVisibility({ visibilityProperty: true, opacityProperty: true })) continue;
  const c = getComputedStyle(p), q = document.createRange(), name = '"' + t.data.trim().slice(0, 28) + '"'; q.selectNodeContents(t);
  fams.add(c.fontFamily.split(',')[0].trim().replace(/["']/g, ''));
  if (!p.closest('[data-small]') && parseFloat(c.fontSize) * scale(p) < 29.5) out.add('letters under 30 px: ' + name);
  for (const b of q.getClientRects()) { if (b.width < 2) continue; const l = b.left - R.left, r = b.right - R.left, y = b.top - R.top, z = b.bottom - R.top;
   if (l < 0 || r > 1080 || y < 0 || z > R.height) out.add('text runs off the picture: ' + name);
   else if (l < side + 26 || r > 1080 - side - 26 || y < cut + 20 || z > R.height - cut - 20) out.add('text is cut off or at the edge on the profile: ' + name);
   else if (r > 930 && y < cut + 110) out.add('text is under the small icon in the top right corner: ' + name);
   for (let e = p; e && e != el; e = e.parentElement) if (getComputedStyle(e).overflow != 'visible') { const o = e.getBoundingClientRect(), m = b.height * .2; if (b.left < o.left - 2 || b.right > o.right + 2 || b.top < o.top - m || b.bottom > o.bottom + m) out.add('text is cut by its own box: ' + name) }
   for (let k = 0; k < 9; k++) if (over(p, b.left + b.width * (k + .5) / 9, b.top + b.height * (k % 2 ? .35 : .6))) { out.add('something lies over the text: ' + name); break }
   lines.push([name, l, y, r, z]) } }
 for (const f of fams) if (!['serif', 'sans-serif', 'monospace', 'system-ui', 'cursive', 'inherit'].includes(f) && missing(f)) out.add('no such font, another one is drawn: ' + f);
 return [[...out], lines] }"""


def unseen(full, bare, lines):
    """Text that changes nothing on the picture: same colour as the ground, or wholly behind something."""
    from PIL import Image, ImageChops
    diff = ImageChops.difference(Image.open(io.BytesIO(full)).convert("RGB"), Image.open(io.BytesIO(bare)).convert("RGB"))
    for name, *box in lines:
        l, t, r, b = max(0, int(box[0])), max(0, int(box[1])), min(diff.width, int(box[2]) + 1), min(diff.height, int(box[3]) + 1)
        if r > l and b > t and max(hi for _, hi in diff.crop((l, t, r, b)).getextrema()) < 60:
            yield f"text can't be seen: {name}"


def draw(d, only):
    from playwright.sync_api import sync_playwright
    d = pathlib.Path(d)
    src = (d / "covers.html").read_text()
    items = {r["n"]: r for r in load(d)}
    ids = re.findall(r'<section[^>]*\bid="n(\d+)"', src)
    twice = {i for i in ids if ids.count(i) > 1}
    lost = [i for i in ids if i not in items] + [n for n in only if n not in ids]
    if twice or lost:
        sys.exit(f"covers.html: drawn twice {sorted(twice)}, no such post or cover {lost}")
    odd = [i for i in ids if items[i]["kind"] == "?"]
    if odd:
        sys.exit(f"set kind (reel, carousel or image) in items.json for: {odd}")
    (d / "after").mkdir(exist_ok=True)
    size = "".join(f"#n{i}{{height:{1920 if items[i]['kind'] == 'reel' else 1350}px}}" for i in ids)
    tmp = d / "_draw.html"
    tmp.write_text('<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:0}section[id^="n"]{position:relative;width:1080px;'
                   f"overflow:hidden;background:#fff}}{size}</style>{src}")
    todo, bad = only or ids, 0
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
            g = b.new_page(viewport={"width": 1080, "height": 1920})
            g.goto(tmp.resolve().as_uri())
            g.evaluate("document.fonts.ready")
            fonts = g.evaluate("[...document.fonts].filter(f => f.status == 'error').map(f => f.family)")
            if fonts:
                print("FIX fonts not loaded:", *sorted(set(fonts)))
            for n in todo:
                el = g.locator(f"#n{n}")
                el.scroll_into_view_if_needed()
                found, lines = el.evaluate(CHECK)
                full = el.screenshot(type="jpeg", quality=92)
                (d / "after" / f"{n}.jpg").write_bytes(full)
                bare = el.screenshot(type="jpeg", quality=92, style="*{-webkit-text-fill-color:transparent!important;text-shadow:none!important;text-decoration-color:transparent!important}text,tspan{fill:transparent!important;stroke:transparent!important}")
                for m in found + list(dict.fromkeys(unseen(full, bare, lines))):
                    bad += 1
                    print(f"FIX {n}", m)
            b.close()
    finally:
        tmp.unlink(missing_ok=True)
    left = [n for n, r in items.items() if n not in ids and not r["keep"]]
    print(f"{len(todo)} drawn, {bad} to fix." + (f" No new cover yet: {' '.join(left)}" if left else ""))


W = {
    "sr": dict(new="Novo", now="Sada", pc="Računar", tel="Telefon", prev="Prethodna", next="Sledeća", close="Zatvori", open="Otvori na Instagramu",
               same="Ova objava ostaje kakva jeste.", todo="Novi cover još nije nacrtan.", t="predlog novog feeda", list="Spisak objava", a="1 Reelovi - zameni odmah", b="2 Slike i karuseli - za nove objave",
               ah="Reelovi: cover može da se zameni na objavljenom reelu", bh="Slike i karuseli: za nove objave", hint="Broj ispred naziva je isti kao broj slike u folderu.",
               how="Na telefonu otvori reel, tri tačke, Edit, Cover, pa dodaj sliku iz galerije. Sačuvaj i pogledaj profil.", see="Otvori objavu"),
    "en": dict(new="New", now="Now", pc="Computer", tel="Phone", prev="Previous", next="Next", close="Close", open="Open on Instagram",
               same="This post stays as it is.", todo="The new cover isn't drawn yet.", t="new feed proposal", list="List of posts", a="1 Reels - change now", b="2 Images and carousels - for new posts",
               ah="Reels: the cover can be changed on a published reel", bh="Images and carousels: for new posts", hint="The number before the name is the number of the picture in the folder.",
               how="On your phone open the reel, tap the three dots, Edit, Cover, then add the picture from your gallery. Save and look at your profile.", see="Open the post"),
}
ICON = {"pin": '<path fill="#fff" d="M14.500 2l7.500 7.500-2 1.200-.8-.2-4 4 .1 3.500-1.800 1.800-4.500-4.500L3.500 21 3 20.500 8.700 15 4.200 10.500 6 8.700l3.500.1 4-4-.2-.8z"/>',
        "carousel": '<path fill="#fff" d="M4 2h11a3 3 0 013 3v11a2 2 0 01-2 2H5a3 3 0 01-3-3V4a2 2 0 012-2zM20 7v11a2 2 0 01-2 2H7c.500 1.200 1.500 2 3 2h8a4 4 0 004-4v-8c0-1.500-.8-2.500-2-3z"/>',
        "reel": '<path fill="#fff" fill-rule="evenodd" d="M7 2h10a5 5 0 015 5v10a5 5 0 01-5 5H7a5 5 0 01-5-5V7a5 5 0 015-5zm2.500 5.500v9l7.500-4.500z"/>'}
CSS = """*{box-sizing:border-box;margin:0}body{font:15px/1.45 system-ui,sans-serif;color:#111;background:#fff}button{font:inherit;color:inherit;background:none;border:0;cursor:pointer;padding:0}
.bar{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid #e8e8e8;display:flex;gap:12px;justify-content:center;padding:10px}.seg{display:flex;background:#f0f0f0;border-radius:12px;padding:3px}
.seg button{min-height:42px;padding:0 20px;border-radius:9px;font-weight:600;color:#555}.seg [aria-pressed=true]{background:#fff;color:#111;box-shadow:0 1px 3px #0003}
main{max-width:1000px;margin:0 auto}.tel main{max-width:430px;box-shadow:0 0 0 1px #e6e6e6}header{padding:26px 16px 20px;text-align:center}h1{font-size:22px}
.g{display:grid;grid-template-columns:repeat(3,1fr);gap:2px}.g button{position:relative;aspect-ratio:3/4;overflow:hidden;background:#eee}.g img{width:100%;height:100%;object-fit:cover;display:block}
.g svg{position:absolute;right:7px;top:7px;width:20px;filter:drop-shadow(0 0 1px #000) drop-shadow(0 0 2px #0009)}button:focus-visible{outline:3px solid #06f;outline-offset:-3px}
dialog{border:0;border-radius:16px;padding:0;margin:auto;width:min(900px,94vw);max-height:94vh;overflow:auto}dialog::backdrop{background:#000b}.two{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:18px}
.two img{width:100%;max-height:66vh;object-fit:contain;background:#f4f4f4;border-radius:8px;display:block}figcaption{font-weight:600;margin-bottom:6px}#t{padding:0 18px 14px;white-space:pre-line;overflow-wrap:anywhere}
.nav{position:sticky;bottom:0;background:#fff;border-top:1px solid #e8e8e8;display:flex;justify-content:space-between;padding:8px 14px}.nav button{min-height:44px;padding:0 12px;font-weight:600}@media(max-width:700px){.wide{display:none}}"""
JS = """const $=s=>document.getElementById(s);let v='after',i=0;
D.forEach((o,k)=>{const b=document.createElement('button');b.setAttribute('aria-label',o.n+' '+o.title);const m=new Image;m.alt='';m.src=o[v];b.append(m);if(I[o.icon])b.insertAdjacentHTML('beforeend','<svg viewBox="0 0 24 24">'+I[o.icon]+'</svg>');b.onclick=()=>show(k);$('g').append(b)});
function show(k){i=(k+D.length)%D.length;const o=D[i];$('a').src=o.before;$('b').src=o.after;$('t').textContent=(o.note?W[o.note]+'\\n\\n':'')+o.caption;if(o.url){const a=document.createElement('a');a.href=o.url;a.target='_blank';a.rel='noopener';a.textContent=W.open;$('t').append('\\n\\n',a)}$('d').open||$('d').showModal()}
$('p').onclick=()=>show(i-1);$('q').onclick=()=>show(i+1);$('x').onclick=()=>$('d').close();$('d').onclick=e=>{if(e.target==$('d'))$('d').close()};
addEventListener('keydown',e=>{if($('d').open){if(e.key=='ArrowRight')show(i+1);if(e.key=='ArrowLeft')show(i-1)}});
document.querySelectorAll('.seg button').forEach(b=>b.onclick=()=>{b.parentNode.querySelectorAll('button').forEach(z=>z.setAttribute('aria-pressed',z==b));if(b.dataset.v){v=b.dataset.v;$('g').querySelectorAll('img').forEach((m,k)=>m.src=D[k][v])}else document.body.classList.toggle('tel',b.dataset.w=='tel')});"""


def page(d, lang="sr"):
    from PIL import Image
    d, w = pathlib.Path(d), W[lang]
    items = load(d)
    out = d / "page"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    data = []
    for r in items:
        o = dict(n=r["n"], title=r["title"], caption=r["caption"], url=r["url"] if r["url"].startswith("https://") else "", icon="pin" if r["pinned"] else r["kind"])
        for which in ("before", "after"):
            f = cover(d, r, which)
            if not f:
                sys.exit(f"no cover for {r['n']}")
            name = f"{f.parent.name}-{r['n']}.jpg"
            if not (out / name).exists():
                im = Image.open(f).convert("RGB")
                im.thumbnail((720, 1280))
                im.save(out / name, quality=86)
            o[which] = name
        o["note"] = "same" if r["keep"] else "todo" if o["before"] == o["after"] else ""
        data.append(o)
    own = next((r["owner"] for r in items if not r["keep"]), "")
    seg = lambda cls, *b: f'<div class="seg {cls}">' + "".join(f'<button {a} aria-pressed="{str(k == 0).lower()}">{t}</button>' for k, (a, t) in enumerate(b)) + "</div>"
    js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    (out / "index.html").write_text(
        f'<!doctype html><html lang="{"sr-Latn" if lang == "sr" else "en"}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">'
        f'<title>{html.escape(own)} · {w["t"]}</title><style>{CSS}</style><body><div class="bar">'
        + seg("", ('data-v="after"', w["new"]), ('data-v="before"', w["now"])) + seg("wide", ('data-w="pc"', w["pc"]), ('data-w="tel"', w["tel"]))
        + f'</div><main><header><h1>@{html.escape(own)}</h1></header><div class="g" id="g"></div></main><dialog id="d"><div class="two"><figure><figcaption>{w["now"]}</figcaption><img id="a" alt=""></figure>'
        f'<figure><figcaption>{w["new"]}</figcaption><img id="b" alt=""></figure></div><div id="t"></div><div class="nav"><button id="p">{w["prev"]}</button><button id="x">{w["close"]}</button><button id="q">{w["next"]}</button></div></dialog>'
        f"<script>const D={js(data)},I={js(ICON)},W={js(w)};{JS}</script></body></html>")
    print(out / "index.html", len(data), "posts,", sum(o["before"] != o["after"] for o in data), "changed")


def plain(s):
    s = unicodedata.normalize("NFKD", s.replace("đ", "dj").replace("Đ", "Dj")).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^A-Za-z0-9 ]", " ", s)).strip()[:60].strip()


def pack(d, out, lang="sr"):
    d, w, rows = pathlib.Path(d), W[lang], ["", ""]
    items = [r for r in load(d) if not r["keep"] and (d / "after" / f"{r['n']}.jpg").exists()]
    nameless = [r["n"] for r in items if not r["title"]]
    if nameless:
        sys.exit(f"write a short title in items.json for: {' '.join(nameless)}")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for r in items:
            k = r["kind"] != "reel"
            f = f"{w['b' if k else 'a']}/{r['n']} {plain(r['title'])}.jpg"
            z.write(d / "after" / f"{r['n']}.jpg", f)
            link = f'<a href="{html.escape(r["url"])}" target="_blank" rel="noopener">{w["see"]}</a>' if r["url"].startswith("https://") else ""
            rows[k] += f'<li><img src="{html.escape(f)}" alt=""><b>{r["n"]} {html.escape(r["title"])}</b><span>{r["date"]}</span>{link}</li>'
        part = lambda k, h, p="": f"<h2>{h}</h2>{p}<ul>{rows[k]}</ul>" if rows[k] else ""
        z.writestr(f"{w['list']}.html", '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                   f'<title>{w["list"]}</title><style>body{{font:16px/1.45 system-ui,sans-serif;max-width:1100px;margin:0 auto;padding:24px}}ul{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:20px}}li{{display:flex;flex-direction:column;gap:4px}}img{{width:100%;border:1px solid #ddd;border-radius:8px}}</style>'
                   f'<h1>{w["list"]}</h1><p>{w["hint"]}</p>' + part(0, w["ah"], f'<p>{w["how"]}</p>') + part(1, w["bh"]))
    mb = pathlib.Path(out).stat().st_size / 1e6
    print(f"{out} {mb:.1f} MB, {sum(r['kind'] == 'reel' for r in items)} reels, {sum(r['kind'] != 'reel' for r in items)} other")


a = sys.argv[1:]
c = a[0] if a else ""
if c == "start" and len(a) == 5 and a[1] == "--shots":
    start(a[2], a[3], a[4], True)
elif c == "start" and len(a) == 4:
    start(*a[1:])
elif c == "media" and len(a) > 2:
    media(a[1], a[2:])
elif c == "frames" and len(a) > 2:
    frames(a[1], a[2], a[3:])
elif c == "cutout" and len(a) == 3:
    cutout(*a[1:])
elif c == "copy" and len(a) == 3:
    copy(*a[1:])
elif c == "compare" and len(a) > 3:
    compare(a[1], a[2].split(","), a[3:])
elif c == "sheet" and len(a) == 4 and a[2] in ("before", "after"):
    sheet(*a[1:])
elif c == "draw" and len(a) > 1:
    draw(a[1], a[2:])
elif c == "page" and len(a) in (2, 3) and a[-1] in (a[1], *W):
    page(*a[1:])
elif c == "zip" and len(a) in (3, 4) and a[-1] in (a[2], *W):
    pack(*a[1:])
else:
    sys.exit(__doc__)
