#!/usr/bin/env python3
"""The Instagram post editor: a small local page over one post folder.

  python3 editor.py <post folder> [--port 8780]     open the editor (http://localhost:8780)
  python3 editor.py <post folder> --export          save every slide as a PNG in <folder>/export
  python3 editor.py <post folder> --check           report text that does not fit, is too small, too close to the edge
  python3 editor.py <post folder> --brand file...   read a brand book (PDF, picture) or font files into brand.json

One brand, many posts: a brand folder holds _brend/ (brand.json, book.json with the rules and post templates, logo, fonts, the picture catalogue) and one folder per post.
  python3 editor.py <brand folder> --brand book.pdf [--lang en]        the same from a brand book file (book.json is then written by Claude)
  python3 editor.py <brand folder> --studio get_brand.json [--lang en]   fill _brend/ from the answer of Istok Studio's get_brand
  python3 editor.py <brand folder> --google-fonts              download the brand's missing fonts from Google Fonts
  python3 editor.py <brand folder>                             open the editor with all posts of the brand
  python3 editor.py <brand folder> --new post.json             add a post (- reads it from stdin), print its folder
  python3 editor.py <brand folder> --requests                  new pictures the person asked for in the editor
  python3 editor.py <brand folder> --add pic|https://... [--title T] [--group G] [--request ID] [--by "tool, model"] [--cost C] [--prompt P]

The folder holds post.json (the post), brand.json (optional, see SKILL.md), the pictures and export/.
Needs only Python 3.9+; PNG export needs Chrome, Edge or Chromium. pypdf reads PDF brand books, Pillow reads pictures.
"""
import argparse, colorsys, contextlib, concurrent.futures as cf, hashlib, http.server, io, json, os, re, shutil, subprocess, sys, tempfile, threading, time
import urllib.parse, urllib.request, zipfile
from pathlib import Path

A = Path(__file__).resolve().parent.parent / "assets"
SIZES = {"4:5": (1080, 1350), "3:4": (1080, 1440), "1:1": (1080, 1080), "9:16": (1080, 1920)}
MIME = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".json": "application/json",
        ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf", ".png": "image/png", ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml", ".zip": "application/zip"}
IMAGES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
FONTS = {".ttf", ".otf", ".woff", ".woff2"}
BUNDLED = ["Inter", "Bebas Neue", "Anton", "Manrope", "Playfair Display", "DM Serif Display", "Instrument Serif", "Space Grotesk",
           "Bricolage Grotesque", "Unbounded", "Fraunces", "Caveat", "Archivo Black", "JetBrains Mono", "Lora", "Oswald"]
START = {"lang": "sr", "format": "4:5", "style": "clean", "palette": "jadran", "font": "inter", "handle": "@tvoj.profil", "caption": "",
         "slides": [{"layout": "cover", "kicker": "", "title": "Klikni i napiši naslov", "body": "Zatim izaberi stil levo."}]}
LIB = "_brend"
STYLES = ["clean", "poster", "magazine", "collage", "grid", "retro", "film", "postcard", "bignum"]
LAYOUTS = ["cover", "text", "list", "number", "quote", "compare", "end"]; MODES = ["full", "top", "card", "cut"]
LOCK = threading.Lock()
HOLD = {}          # export pages that are still drawing: id -> [event, error]


def write_json(p, d):
    t = p.with_name(f".{p.name}.{os.getpid()}-{threading.get_ident()}.tmp"); t.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(t, p)


def read_json(p, other):
    """A missing file is `other`. A broken one stops the work: written over, somebody's settings would be gone."""
    try: return json.loads(p.read_text(encoding="utf-8"))
    except OSError: return other
    except ValueError as e: raise RuntimeError(f"{p.name} is broken and was left as it is: {e} ({p})")


@contextlib.contextmanager
def turn(lib):
    """One writer at a time in the brand's folder, also between two commands started together."""
    f = lib / ".zauzeto"; end = time.time() + 20
    while True:
        try: os.close(os.open(f, os.O_CREAT | os.O_EXCL)); break
        except FileExistsError:
            try: old = time.time() - f.stat().st_mtime > 30
            except OSError: continue
            if old or time.time() > end: f.unlink(missing_ok=True)
            time.sleep(.05)
    try: yield
    finally: f.unlink(missing_ok=True)


def rev(folder):
    """Changes with every change of the post, whoever made it: the editor, another window or Claude."""
    h = hashlib.sha1()
    for p in (folder / "post.json", home(folder) / "brand.json"):
        try: h.update(p.read_bytes())
        except OSError: pass
    return h.hexdigest()[:12]


def lib_of(folder):
    """The brand's own folder: beside the posts, or inside a single post."""
    return next((p / LIB for p in (folder, folder.parent) if (p / LIB).is_dir()), None)


def home(folder):
    """Where brand.json, the logo and the fonts of this post live."""
    lib = lib_of(folder); return folder if not lib or (folder / "brand.json").exists() else lib


def load(folder):
    p = folder / "post.json"
    if not p.exists(): write_json(p, START)
    s = read_json(p, {}); s.setdefault("format", "4:5")
    if not isinstance(s.get("slides"), list) or not s["slides"]: raise RuntimeError(f"post.json has no slides ({p})")
    s["brand"] = read_json(home(folder) / "brand.json", None); lib = lib_of(folder)
    for x in s["slides"]:                               # a catalogue picture written into post.json by hand comes along
        im = x.get("img") if isinstance(x, dict) else None; n = Path(str(im.get("src") or "-")).name if isinstance(im, dict) else "-"
        if lib and not (folder / n).exists() and (lib / "slike" / n).is_file(): shutil.copyfile(lib / "slike" / n, folder / n)
    return s


# ---------------------------------------------------------------- brand book
def rgb_hex(r, g, b): return "#%02X%02X%02X" % tuple(max(0, min(255, round(x * 255))) for x in (r, g, b))


def pdf_facts(path):
    try: from pypdf import PdfReader
    except ImportError: raise RuntimeError("pypdf is missing: python3 -m pip install --user pypdf")
    written, used, fonts, said = {}, {}, {}, {"role": {}, "font": {}}
    num = r"(-?\d*\.?\d+)\s+"
    handles = {}
    for pg in PdfReader(str(path)).pages[:120]:
        try: text = pg.extract_text() or ""
        except Exception: text = ""
        named(text, said)
        for h in re.findall(r"(?<![\w.])@[A-Za-z0-9_][\w.]{2,28}\w", text): handles[h] = handles.get(h, 0) + 1
        for h in re.findall(r"(?i:instagram)\W{0,4}(@[A-Za-z0-9_][\w.]{2,28}\w)", text): handles[h] += 1
        for h in re.findall(r"#\s?([0-9A-Fa-f]{6})\b", text): written["#" + h.upper()] = written.get("#" + h.upper(), 0) + 1
        for m in re.findall(r"RGB\D{0,4}(\d{1,3})\D{1,3}(\d{1,3})\D{1,3}(\d{1,3})\b", text):
            if all(int(x) < 256 for x in m): h = rgb_hex(*[int(x) / 255 for x in m]); written[h] = written.get(h, 0) + 1
        try: raw = pg.get_contents().get_data().decode("latin-1")
        except Exception: raw = ""
        for m in re.findall(num * 3 + r"(?:rg|scn|sc)\b", raw):
            v = [float(x) for x in m]
            if all(0 <= x <= 1 for x in v): h = rgb_hex(*v); used[h] = used.get(h, 0) + 1
        for m in re.findall(num * 4 + r"(?:k|scn|sc)\b", raw):
            c, mm, y, k = [float(x) for x in m]
            if all(0 <= x <= 1 for x in (c, mm, y, k)): h = rgb_hex((1 - c) * (1 - k), (1 - mm) * (1 - k), (1 - y) * (1 - k)); used[h] = used.get(h, 0) + 1
        try:
            for f in (pg["/Resources"].get_object().get("/Font") or {}).get_object().values():
                n = re.sub(r"^[A-Z]{6}\+", "", str(f.get_object().get("/BaseFont", "")).lstrip("/"))
                if n: fonts[n] = fonts.get(n, 0) + 1
        except Exception: pass
    rank = lambda d: [k for k, _ in sorted(d.items(), key=lambda x: -x[1])]
    if handles and max(handles.values()) > 1: said["handle"] = max(handles, key=handles.get)
    said["count"] = written
    # the colours a brand book names in writing are the brand; drawn ones only fill the gaps
    return rank(written) or rank(used), rank(fonts), said


ROLE = [(0, r"background|\bbase\b|pozadin|podlog"), (1, r"\btext\b|\bink\b|\btekst"), (2, r"primary|\bmain\b|primarn|glavn|osnovn"), (3, r"second|accent|sekundarn|akcen|drug[aeo]")]
FACE = r"\s*(?:fonts?|typeface|slova|pismo)?\s*[:\u2013\u2014-]\s*([A-Z][A-Za-z0-9]+(?: [A-Z][A-Za-z0-9]+){0,3})"


def named(text, said):
    """What the book says in words: "#7A2E1D Primary", "Body font: Manrope"."""
    for line in text.splitlines():
        hs = list(re.finditer(r"#\s?([0-9A-Fa-f]{6})\b", line))
        first = bool(hs) and any(re.search(w, line[:hs[0].start()], re.I) for _, w in ROLE)     # "Text: #1B1B1B", not "#1B1B1B Text"
        for i, m in enumerate(hs):
            after = line[m.end():hs[i + 1].start() if i + 1 < len(hs) else len(line)]
            before = line[hs[i - 1].end() if i else 0:m.start()]
            for part in ((before, after) if first else (after, before)):
                hit = next((k for k, w in ROLE if re.search(w, part, re.I)), None)
                if hit is not None: said["role"].setdefault(hit, "#" + m[1].upper()); break
    for k, w in (("head", r"(?:headlines?|headings?|titles?|display|naslov\w*)"), ("body", r"(?:body(?: text| copy)?|paragraphs?|text|tekst\w*)")):
        m = re.search(r"(?i:\b" + w + ")" + "(?i:" + FACE.split("[:")[0] + ")[:" + FACE.split("[:", 1)[1], text)
        if m: said["font"].setdefault(k, m[1])


def image_colors(path):
    from PIL import Image
    im = Image.open(path).convert("RGB"); im.thumbnail((240, 240))
    q = im.quantize(12, method=Image.Quantize.MEDIANCUT if hasattr(Image, "Quantize") else 0); pal = q.getpalette()
    return ["#%02X%02X%02X" % tuple(pal[i * 3:i * 3 + 3]) for _, i in sorted(q.getcolors(), reverse=True)]


def hsl(h):
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; x, l, s = colorsys.rgb_to_hls(r, g, b); return x, s * (1 - abs(2 * l - 1)), l


def roles(colors):
    """[background, text, accent, second accent] out of a list of brand colours."""
    cs = list(dict.fromkeys(c.upper() for c in colors if re.fullmatch(r"#[0-9A-Fa-f]{6}", c)))[:14]
    if not cs: return None
    # the list comes most used first: a shade mentioned once must not push out the real ground or text colour
    light = next((c for c in cs if hsl(c)[2] >= .82), max(cs, key=lambda c: hsl(c)[2])); dark = next((c for c in cs if hsl(c)[2] <= .24), min(cs, key=lambda c: hsl(c)[2]))
    if hsl(light)[2] < .82: light = "#FFFFFF"
    if hsl(dark)[2] > .24: dark = "#141414"
    rest = [c for c in cs if c not in (light, dark)] or [dark]
    chroma = lambda c: hsl(c)[1] * (1 - .035 * cs.index(c)) if c in cs else 0
    acc = max(rest, key=chroma)
    far = lambda c: min(abs(hsl(c)[0] - hsl(acc)[0]), 1 - abs(hsl(c)[0] - hsl(acc)[0])) + .35 * chroma(c)
    others = [c for c in rest if c != acc]
    return [light, dark, acc, max(others, key=far) if others else light]


def contrast(a, b):
    def lum(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    x, y = sorted((lum(a), lum(b))); return (y + .05) / (x + .05)


def clean_font(n):
    n = re.sub(r"(?i)[-_, ]?(regular|bold|black|heavy|light|medium|semi|demi|extra|ultra|thin|book|italic|oblique|roman|variable|vf|mt|ps|std|pro)+\b", "", re.sub(r"[-_]", " ", n))
    n = re.sub(r"(?i)(regular|semibold|extrabold|bold|black|medium|light|italic|mt|psmt)+$", "", n).strip()
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", n).strip()


def face(stem):
    """Weight and slant from a font file name: "Lora-SemiBoldItalic" -> 600, italic."""
    k = re.sub(r"[-_ ]", "", stem).lower(); w = 400
    for n, r in ((200, "extralight|ultralight"), (100, "thin|hairline"), (800, "extrabold|ultrabold"), (600, "semibold|demibold|demi$"), (900, "black|heavy"), (700, "bold"), (300, "light"), (500, "medium")):
        if re.search(r, k): w = n; break
    d = {"w": w}
    if re.search("italic|oblique", k): d["it"] = 1
    if re.search(r"variable|\[|wght|vf$", k): d["vf"] = 1
    return d


def nearest(name):
    k = name.replace(" ", "").lower()
    for b in BUNDLED:
        if b.replace(" ", "").lower() == k: return b
    if re.search("mono|courier|code", k): return "JetBrains Mono"
    if re.search("condensed|narrow|compress|impact|league|din", k): return "Bebas Neue"
    if re.search("serif(?!.*sans)|garamond|times|georgia|didot|bodoni|caslon|baskerville|minion|tiempos|canela", k) and "sans" not in k: return "Playfair Display"
    if re.search("script|hand|brush", k): return "Caveat"
    return "Inter"


def take(b, k, v, kept):
    """A new value from the brand. What was corrected by hand since the last import stays; in a palette colour by colour."""
    was = (b.setdefault("imported", {})).get(k); now = b.get(k)
    if now is None or now == v or now == was: b[k] = v
    elif k == "palette" and was and len(was) == len(now) == len(v):
        b[k] = [n if n != w else x for n, w, x in zip(now, was, v)]; kept.append(k)
    else: kept.append(k)
    b["imported"][k] = v


def add_brand(folder, files, kept=None):
    kept = [] if kept is None else kept
    p = folder / "brand.json"
    b = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"name": "", "colors": [], "files": []}
    names, said = [], {}
    for f in files:
        e = f.suffix.lower()
        if e in FONTS:
            n = re.sub(r"[^\w -]", "", clean_font(f.stem)) or "Brend"
            b["files"] = [x for x in b.get("files", []) if x["file"] != f.name] + [{"name": n, "file": f.name, **face(f.stem)}]
            key = lambda s: s.replace(" ", "").lower(); book = [key(x) for x in b.get("fontsFound", [])[:2]]
            b.setdefault("fonts", {}); had = b["fonts"].get("own", 0)
            if len(book) > 1 and key(n) == book[1] != book[0]: part = "body"
            else: part = "head" if not had or [key(n)] == book[:1] or b["fonts"].get("head") == n else "body"
            b["fonts"][part] = n
            if not had and part == "head" and not b.get("fontsFound"): b["fonts"]["body"] = n
            b["fonts"].setdefault("head", n); b["fonts"].setdefault("body", n); b["fonts"]["own"] = had + 1
            if b.get("missing"): b["missing"] = [x for x in b["missing"] if key(x) != key(n)]
            continue
        if e in IMAGES and (e == ".svg" or re.search("logo|znak", f.stem, re.I)):
            b["logo"] = f.name
            if b.get("palette"): continue                           # the logo gives colours only when nothing better did
        if e == ".pdf": colors, names, said = pdf_facts(f)
        elif e in IMAGES - {".svg"}: colors = image_colors(f)
        elif e == ".svg": colors = ["#" + h.upper() for h in re.findall(r"#([0-9a-fA-F]{6})\b", f.read_text(errors="ignore"))]
        else: raise RuntimeError(f"cannot read {e or 'this file'}")
        if colors: b["colors"] = colors[:14]
        pal = roles(colors) if colors else None
        for k, h in (said.get("role") or {}).items():
            n = said.get("count", {})          # "text (#0A0A0A" once, against a colour the book repeats: not a role
            if not pal or n.get(h, 0) * 3 < n.get(pal[k], 0): continue
            if h not in pal[:k] and (k > 1 or contrast(h, pal[1 - k]) >= 4.5): pal[k] = h
        if pal: take(b, "palette", pal, kept)
        if said.get("handle"): take(b, "handle", said["handle"], kept)
        b["source"] = f.name
    told = said.get("font") or {}
    if names or told:
        real = [told[k] for k in ("head", "body") if k in told] or list(dict.fromkeys(filter(None, map(clean_font, names)))); b["fontsFound"] = real[:6]
        if not real: b["fonts"] = b.get("fonts") or {"head": "Inter", "body": "Inter"}
        elif set_fonts(b): kept.append("fonts")
    write_json(p, b); return b


# ---------------------------------------------------------------- the brand from Istok Studio, the picture catalogue
def slug(t, other="objava"):
    t = t.lower().translate(str.maketrans({"š": "s", "đ": "dj", "č": "c", "ć": "c", "ž": "z", **dict(zip("абвгдезијклмнопрстћуфхцчшђжљњџ", "a b v g d e z i j k l m n o p r s t c u f h c c s dj z lj nj dz".split()))}))
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:48].strip("-") or other


def fetch(u):
    q = urllib.parse.urlparse(u)
    if q.scheme != "https" and q.hostname not in ("localhost", "127.0.0.1"): raise RuntimeError("only https addresses")
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r: b = r.read(40_000_001)
    except urllib.error.HTTPError as e: raise RuntimeError(f"the server answered {e.code}" + (" (links from Istok Studio last 1 hour: call get_brand again)" if e.code in (400, 401, 403) else ""))
    except urllib.error.URLError as e:          # a Python without its own certificates
        if "CERTIFICATE" not in str(e) or not shutil.which("curl"): raise RuntimeError(f"no connection: {e.reason}")
        b = subprocess.run(["curl", "-fsSL", "--proto", "=https", "--max-time", "60", "--", u], capture_output=True, check=True).stdout
    if len(b) > 40_000_000: raise RuntimeError("the file is over 40 MB")
    return b


def usable(b):
    """A photo from an iPhone (HEIC) becomes a JPG, everything else stays as it is."""
    if b[4:8] != b"ftyp" or b[8:12] not in (b"heic", b"heix", b"mif1", b"msf1", b"hevc", b"heim", b"heis"): return b
    with tempfile.TemporaryDirectory() as d:
        a, o = Path(d) / "a.heic", Path(d) / "a.jpg"; a.write_bytes(b)
        if shutil.which("sips"): subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "90", str(a), "--out", str(o)], capture_output=True, timeout=60)
        if not o.exists():
            try:
                from PIL import Image; import pillow_heif; pillow_heif.register_heif_opener(); Image.open(a).convert("RGB").save(o, quality=90)
            except Exception: raise RuntimeError("heic")
        return o.read_bytes()


def kind(b):
    """What the picture really is, whatever its name says."""
    if b[:8] == b"\x89PNG\r\n\x1a\n" and b"IEND" in b[-4096:]: return ".png"
    if b[:3] == b"\xff\xd8\xff" and b"\xff\xd9" in b[-65536:]: return ".jpg"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP": return ".webp"
    if b[:4] == b"GIF8": return ".gif"
    if re.match(rb"(\xef\xbb\xbf)?\s*(<\?xml.*?\?>|<!--.*?-->|<!DOCTYPE svg.*?>|\s)*<svg[\s>]", b[:20000], re.S): return ".svg"
    raise RuntimeError("this is not a whole picture (PNG, JPG, WEBP, GIF or SVG)")


def put(d, stem, ext, b):
    p = d / (stem + ext); k = 2
    while p.exists() and p.read_bytes() != b: p = d / f"{stem}-{k}{ext}"; k += 1
    p.write_bytes(b); return p


def catalog(lib):
    ok = {p.name: p.stat().st_mtime for p in (lib / "slike").glob("*") if p.suffix.lower() in IMAGES}
    known = [x for x in read_json(lib / "katalog.json", []) if x.get("file") in ok]; have = {x["file"] for x in known}
    return known + [{"file": n, "title": Path(n).stem.replace("-", " "), "group": "Moje slike"} for n in sorted(ok, key=ok.get) if n not in have]


def add_pic(lib, b, title, **more):
    (lib / "slike").mkdir(parents=True, exist_ok=True)
    e = kind(b)
    with turn(lib):
        p = put(lib / "slike", slug(title, "slika"), e, b)
        d = {"file": p.name, "title": title, **{k: v for k, v in more.items() if v}, "at": int(time.time())}
        write_json(lib / "katalog.json", [x for x in catalog(lib) if x["file"] != p.name] + [d]); return d


def requests(lib): return read_json(lib / "zahtevi.json", [])


def studio_colors(rows):
    """"#FFC9DF Pink: background" -> [background, text, main, second] and all colours."""
    cs = [(m[1].upper(), m[2].strip(), m[3].strip()) for m in (re.match(r"\s*(#[0-9A-Fa-f]{6})\b\s*([^:]*):?(.*)", str(r)) for r in rows or []) if m]
    if not cs: return [], None
    free = [c for c in cs if not re.search(r"\b(only|samo|never|nikad)\b", c[2], re.I)] or cs      # "only for the jacket" is no colour for text
    def one(rx, *not_these):
        return next((c[0] for part in (2, 1) for c in free if c[0] not in not_these and re.search(rx, c[part], re.I)), None)
    guess = roles([c[0] for c in free])
    bg = one(ROLE[0][1]) or guess[0]; ink = one(ROLE[1][1], bg) or guess[1]
    if contrast(bg, ink) < 4.5: ink = max(("#141414", "#FFFFFF"), key=lambda c: contrast(bg, c))
    main = one(ROLE[2][1], bg, ink) or one(ROLE[3][1], bg, ink) or next((c for c in sorted((c[0] for c in free), key=lambda c: -hsl(c)[1]) if c not in (bg, ink)), ink)
    rest = [c[0] for c in free if c[0] not in (bg, ink, main)]
    second = one(ROLE[3][1], bg, ink, main) or (max(rest, key=lambda c: hsl(c)[1]) if rest else bg)
    return [c[0] for c in cs], [bg, ink, main, second]


def studio(base, src, lang=""):
    """The answer of Istok Studio's get_brand -> _brend/ (brand.json, logo, fonts, catalogue). Safe to run again: the person's own things stay."""
    raw = src.read_text(encoding="utf-8"); d = json.JSONDecoder().raw_decode(raw[re.search(r"[\[{]", raw).start():])[0]
    if isinstance(d, list): d = json.loads(d[0]["text"])
    t = d.get("brand") if isinstance(d.get("brand"), dict) else None
    if t is None: raise RuntimeError("this is not the answer of get_brand")
    lib = base / LIB; (lib / "slike").mkdir(parents=True, exist_ok=True); old = read_json(lib / "brand.json", {}); note = []
    b = {**old, "name": d.get("name") or t.get("name") or "", "studio": d.get("id") or "", "page": d.get("page") or "", "files": old.get("files", [])}
    if lang: b["lang"] = lang
    colors, pal = studio_colors(t.get("colors")); b["colors"] = colors[:14]
    was = old.get("imported") or {}; kept = []; b["imported"] = {**was}
    if pal: take(b, "palette", pal, kept)
    elif "palette" in old and old["palette"] != was.get("palette"): kept.append("palette")
    else: b.pop("palette", None); note.append("no colours in the brand: the person picks a palette")
    ig = json.dumps((t.get("links") or {}), ensure_ascii=False); m = re.search(r"instagram\.com/([A-Za-z0-9_.]+)", ig) or re.search(r'instagram"\s*:\s*"@?([A-Za-z0-9_.]+)"', ig)
    if m: take(b, "handle", "@" + m[1], kept)
    files = d.get("files") or []; ext = lambda f: Path(str(f.get("name") or "")).suffix.lower(); fontfiles = []
    items = {x.get("id"): x.get("name") for x in t.get("products") or []}
    have = {x.get("src"): x for x in catalog(lib)}; got, bad = 0, []
    logos = []; wanted = [f["url"] for f in files if f.get("url") and "istok:" + str(f.get("id") or Path(str(f.get("name") or "slika")).name) not in have]
    with cf.ThreadPoolExecutor(6) as pool: ready = {u: pool.submit(fetch, u) for u in wanted}      # all at once, six at a time
    load_ = lambda u: ready[u].result() if u in ready else fetch(u)
    for f in files:
        name = Path(str(f.get("name") or "slika")).name; part = str(f.get("part") or ""); label = str(f.get("label") or f.get("tag") or ""); src_id = "istok:" + str(f.get("id") or name)
        try:
            if ext(f) in FONTS: p = lib / name; p.write_bytes(load_(f["url"])); fontfiles.append(p)
            elif part == "logo":
                q = load_(f["url"]); p = lib / (slug(Path(name).stem, "logo") + kind(q)); p.write_bytes(q); logos.append(p.name)
            elif ext(f) in IMAGES and not re.match(r"(template|example)\b", label) and src_id not in have:      # finished posts are not material
                title = re.sub(r"^(book|visuals?)[-_ ]+", "", Path(name).stem).replace("-", " ").strip().capitalize()
                if label in items and items[label] and items[label].lower() not in title.lower(): title = f"{items[label]}, {title.lower()}"
                add_pic(lib, load_(f["url"]), title, group=GROUPS.get(part, "Iz brenda"), src=src_id); got += 1
        except Exception as e: bad.append(f"{name}: {e}")
    if logos and b.get("logo") not in logos: b["logo"] = next((x for rx in (r"glavni|primar|main", r"^logo.*(crn|black|dark)", r"^logo") for x in logos if re.search(rx, x)), logos[0])
    f = t.get("fonts") or {}; real = [x for x in (f.get("heading"), f.get("body") or f.get("heading")) if x]
    if real: b["fontsFound"] = real
    write_json(lib / "brand.json", b)
    if fontfiles: b = add_brand(lib, fontfiles)
    if real:
        if old.get("fonts"): b["fonts"] = old["fonts"]
        if set_fonts(b): kept.append("fonts")
        write_json(lib / "brand.json", b)
    bk, more = book(lib, t, files, load_, bool(old.get("studio") and not was)); bad += more
    return {"folder": str(base), "brand": b["name"], "rules": len(bk["rules"]), "templates": [x["id"] for x in bk["templates"]], "templates_without_start": [x["id"] for x in bk["templates"] if not x.get("start")], "palette": b.get("palette"), "fonts": b.get("fonts"), "missing_fonts": b.get("missing", []), "logo": b.get("logo"), "logos": logos,
            "handle": b.get("handle"), "new_pictures": got, "catalogue": len(catalog(lib)), "not_loaded": bad, **({"kept_your_corrections": kept} if kept else {}), "note": note}


def both(v):
    """A text of the brand in both languages, whatever it was written in."""
    if isinstance(v, dict): v = {k: str(v.get(k) or "").strip() for k in ("sr", "en")}; return {"sr": v["sr"] or v["en"], "en": v["en"] or v["sr"]}
    return {"sr": str(v or "").strip(), "en": str(v or "").strip()}


def book(lib, t, files, load_=fetch, first=False):
    """Rules and post templates of the brand book -> book.json, shown in the editor. `start`, written by Claude, survives a new import."""
    had = read_json(lib / "book.json", {}); old = {x.get("id"): x for x in had.get("templates", [])}
    if first and had: shutil.copyfile(lib / "book.json", lib / "book.ranije.json"); had = {}      # made before rules carried "from": nothing says which are the person's own
    bad = []; pics = {}; rows = t.get("templates")
    rows = (rows.get("list") if isinstance(rows, dict) else rows) or []; ids = {str(x.get("id")) for x in rows if isinstance(x, dict)}
    for f in files:
        m = re.match(r"template:(.+)", str(f.get("label") or f.get("tag") or ""))
        if not m or m[1] not in ids: continue
        try:
            q = load_(f["url"]); (lib / "templates").mkdir(exist_ok=True); p = lib / "templates" / (slug(m[1]) + kind(q)); p.write_bytes(q); pics[m[1]] = p.name
        except Exception as e: bad.append(f"{f.get('name')}: {e}"); pics[m[1]] = old.get(m[1], {}).get("pic")
    out = {"rules": [{"area": str(x.get("area") or "always"), "text": both(x.get("rule")), "from": "studio"} for x in t.get("rules") or []
                     if isinstance(x, dict) and x.get("rule") and x.get("status", "approved") == "approved" and x.get("area", "always") in AREAS],
           "templates": [{"id": str(x.get("id")), "name": both(x.get("name") or x.get("id")), **{k: both(x.get(k)) for k in ("use", "needs", "layout")}, "format": str(x.get("format") or ""), "from": "studio",
                          "pic": pics.get(str(x.get("id"))), **({"start": old[x["id"]]["start"]} if old.get(x.get("id"), {}).get("start") else {})} for x in rows if isinstance(x, dict) and x.get("id")]}
    said = {json.dumps(x["text"], sort_keys=True) for x in out["rules"]}; ids = {x["id"] for x in out["templates"]}
    out["rules"] += [x for x in had.get("rules", []) if x.get("from") != "studio" and json.dumps(both(x.get("text")), sort_keys=True) not in said]      # added by hand
    out["templates"] += [x for x in had.get("templates", []) if x.get("from") != "studio" and x.get("id") not in ids]
    write_json(lib / "book.json", out); return out, bad


AREAS = ("always", "posts", "text_on_image", "voice")
GROUPS = {"product": "Proizvodi", "face": "Ljudi", "people": "Ljudi", "space": "Prostor"}


def set_fonts(b):
    """Head and body as the brand names them: the person's own file, else a bundled font, else the closest one."""
    key = lambda x: x.replace(" ", "").lower(); own = {key(x["name"]): x["name"] for x in b.get("files", [])}; ours = {key(x): x for x in BUNDLED}
    real = b["fontsFound"]; pick = [own.get(key(x)) or ours.get(key(x)) or nearest(x) for x in real[:2]]
    f = b.get("fonts") or {}; new = [pick[0], pick[-1]]; was = (b.get("imported") or {}).get("fonts"); mine = bool(was and f.get("head") and [f["head"], f.get("body")] not in (was, new))      # chosen by hand: stays
    b["fonts"] = {**{k: v for k, v in f.items() if k in ("caps", "weight")}, "head": f["head"] if mine else new[0], "body": f.get("body", f["head"]) if mine else new[1], **({"own": len(own)} if own else {})}
    b.setdefault("imported", {})["fonts"] = new
    b["missing"] = list(dict.fromkeys(x for x in real[:2] if key(x) not in own and key(x) not in ours))
    return mine


def google_fonts(lib):
    """The brand's missing fonts from Google Fonts (free, open licence), as whole files saved beside brand.json."""
    b = read_json(lib / "brand.json", {}); got = []; weights = {}
    for name in b.get("missing", []):
        try: css = fetch("https://fonts.googleapis.com/css?family=" + urllib.parse.quote_plus(name) + ":400,500,600,700,800,900&subset=latin,latin-ext,cyrillic").decode()
        except RuntimeError: continue                    # not a Google font: the person adds the file
        for face_ in re.findall(r"@font-face\s*{(.*?)}", css, re.S):
            w = re.search(r"font-weight:\s*(\d+)", face_); u = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+\.(ttf|otf|woff2?))\)", face_)
            if not w or not u: continue
            f = f"{slug(name)}-{w[1]}.{u[2]}"; (lib / f).write_bytes(fetch(u[1])); got.append(f)
            b["files"] = [x for x in b.get("files", []) if x["file"] != f] + [{"name": name, "file": f, "w": int(w[1])}]; weights.setdefault(name, []).append(int(w[1]))
    if b.get("fontsFound"): set_fonts(b)
    write_json(lib / "brand.json", b); return {"saved": got, "weights": weights, "fonts": b.get("fonts"), "missing_fonts": b.get("missing", [])}


def posts(base):
    out = []
    for p in sorted((p.parent for p in base.glob("*/post.json") if p.parent.name[0] not in "._"), key=lambda p: -(p / "post.json").stat().st_mtime):
        try: s = load(p); s.pop("brand"); out.append({"id": p.name, "post": s})
        except RuntimeError as e: out.append({"id": p.name, "bad": str(e)})
    return out


def wrong(d):
    """What the drawing code would silently replace or leave out."""
    out = []; one = lambda v, l, what: v in l or out.append(f"{what} {v!r} does not exist: use one of {', '.join(l)}")
    one(d.get("format", "4:5"), list(SIZES), "format"); one(d.get("style", "clean"), STYLES, "style")
    js = (A / "core.js").read_text(encoding="utf-8"); ids = lambda n: re.findall(r'\bid:"([\w-]+)"', js[js.index(f"const {n}=["):].split("];")[0])
    if isinstance(d.get("palette"), str): one(d["palette"], ["brand"] + ids("PALETTES"), "palette")
    if isinstance(d.get("font"), str): one(d["font"], ["brand"] + ids("FONTS"), "font")
    for i, s in enumerate(d["slides"], 1):
        if not isinstance(s, dict): out.append(f"slide {i} is not an object"); continue
        one(s.get("layout", "text"), LAYOUTS, f"slide {i}: layout"); im = s.get("img")
        if im is not None and not isinstance(im, dict): out.append(f'slide {i}: img must be {{"src": "file.jpg", "mode": "full"}}')
        elif im and im.get("src"): one(im.get("mode") or "full", MODES, f"slide {i}: img.mode")
        if any(not isinstance(x, str) for x in s.get("items") or []): out.append(f'slide {i}: every item is a text; in compare "Heading | text"')
    return out


def new_post(base, d, near=None):
    """near = the folder of the post.json it comes from: its pictures may lie beside it."""
    if not (isinstance(d, dict) and isinstance(d.get("slides"), list) and d["slides"]): raise RuntimeError("the post has no slides")
    b = read_json(base / LIB / "brand.json", {})
    for k, v in (("palette", "brand" if b.get("palette") else None), ("font", "brand" if b.get("fonts") else None), ("style", b.get("style")), ("lang", b.get("lang")), ("logo", b.get("logo_on")), ("handle", b.get("handle"))):
        if (v or (k == "logo" and v is False)) and k not in d: d[k] = v
    bad = wrong(d)
    if bad: raise RuntimeError("; ".join(bad))
    found = {}
    for i, s in enumerate(d["slides"], 1):
        src = str((s.get("img") or {}).get("src") or "")
        if not src: continue
        f = next((x for x in ([base / LIB / "slike" / Path(src).name] + ([near / src] if near else [])) if x.is_file()), None)
        if not f: raise RuntimeError(f"slide {i}: there is no picture {src} in {LIB}/slike or beside the post's file")
        q = usable(f.read_bytes()); n = f.name if f.suffix.lower() not in (".heic", ".heif") else f.stem + ".jpg"      # a photo from an iPhone
        found[n] = q; s["img"]["src"] = n
    d = {**{k: v for k, v in START.items() if k != "slides"}, "handle": "", **d}; n = slug(d.get("name") or "objava"); p = base / n; k = 2
    while p.exists(): p = base / f"{n}-{k}"; k += 1
    p.mkdir(parents=True)
    for n, q in found.items(): (p / n).write_bytes(q)      # the post stays whole
    write_json(p / "post.json", d); return p


# ---------------------------------------------------------------- export
def chrome():
    c = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
         "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"]
    for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        if os.environ.get(v): c += [os.environ[v] + r"\Google\Chrome\Application\chrome.exe", os.environ[v] + r"\Microsoft\Edge\Application\msedge.exe"]
    c += [shutil.which(x) or "" for x in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge")]
    for x in c:
        if x and os.path.exists(x): return x
    raise RuntimeError("PNG export needs Google Chrome or Microsoft Edge - install one of them")


def run_chrome(args, url):
    k = os.urandom(6).hex(); HOLD[k] = [threading.Event(), None]
    try:
        r = _chrome(args, f"{url}&id={k}")
        if HOLD[k][1] or not HOLD[k][0].is_set(): raise RuntimeError("the slide could not be drawn: " + (HOLD[k][1] or r.stderr[-300:]))
        return r
    finally: HOLD.pop(k, None)


def _chrome(args, url):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory() as d:
        return subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--force-device-scale-factor=1",
                               f"--user-data-dir={d}", *args, url], capture_output=True, text=True, timeout=90)


def export(folder, port, base=""):
    s = load(folder); w, h = SIZES.get(s.get("format"), SIZES["4:5"]); tmp = Path(tempfile.mkdtemp(dir=folder, prefix=".export-"))
    try:
        def one(i):
            p = tmp / f"{i + 1:02d}.png"; r = run_chrome([f"--window-size={w},{h}", f"--screenshot={p}"], f"http://127.0.0.1:{port}{base}/render?i={i}")
            if not p.exists(): raise RuntimeError(f"slide {i + 1} was not saved: {r.stderr[-300:]}")
        with cf.ThreadPoolExecutor(3) as ex: list(ex.map(one, range(len(s["slides"]))))
        if s.get("caption"): (tmp / "caption.txt").write_text(s["caption"], encoding="utf-8")
        names = sorted(p.name for p in tmp.iterdir())
        with zipfile.ZipFile(tmp / "objava.zip", "w") as z:
            for n in names: z.write(tmp / n, n)
        out = folder / "export"; out.mkdir(exist_ok=True)
        for p in out.iterdir():                                     # only what an earlier export made
            if re.fullmatch(r"\d\d\.png|caption\.txt|objava\.zip", p.name): p.unlink()
        for p in tmp.iterdir(): shutil.move(str(p), out / p.name)
        return names
    finally: shutil.rmtree(tmp, ignore_errors=True)


def sheet(folder, port):
    """pregled.png: the whole carousel in one picture, to judge its rhythm. Not part of what is posted."""
    s = load(folder); n = len(s["slides"]); w, h = SIZES.get(s.get("format"), SIZES["4:5"]); c = min(4, n); rows = -(-n // c); k = .4
    run_chrome([f"--window-size={int(c * (w * k + 16) + 16)},{int(rows * (h * k + 16) + 16)}", f"--screenshot={folder / 'pregled.png'}"], f"http://127.0.0.1:{port}/render?sheet={c}")
    return folder / "pregled.png"


MEANS = {"overflow": "shorten the text", "words": "over 45 words, split it", "hook": "over 12 words in the first title", "small": "letters under 27 px", "edge": "text too close to the edge",
         "glyph": "the font has no such letter (č, š, Cyrillic...): another font", "picture": "the picture file is missing or broken", "melts": "the drawing has the colour of its ground: another ground or tone", "overlap": "two texts over each other", "handle": "the profile name is cut", "stars": "a star is drawn as a star: use *word* around one word or phrase", "items": "items are drawn only in the layouts list and compare", "contrast": "text too close to the colour behind it", "empty": "nothing on the slide"}


def notes(s):
    """Not errors: what makes a post dull. For Claude, before the person sees it."""
    out, sl = [], s["slides"]; pic = [bool(re.search(r'"src": *"[^"]', json.dumps(x.get("img")))) for x in sl]; lay = [x.get("layout", "text") for x in sl]
    if not any(pic): out.append("no picture in the whole post: plan at least one visual, best on slide 1")
    elif not pic[0]: out.append("slide 1 has no picture, and it is the one that has to stop the thumb")
    for i in range(len(sl) - 2):
        if lay[i] == lay[i + 1] == lay[i + 2]: out.append(f"slides {i + 1}-{i + 3} have the same layout ({lay[i]})"); break
    for i in range(len(sl) - 3):
        if any(pic) and not any(pic[i:i + 4]): out.append(f"slides {i + 1}-{i + 4}: four in a row without a picture"); break
    return out


def check(folder, port):
    r = run_chrome(["--dump-dom"], f"http://127.0.0.1:{port}/render?check=1"); m = re.search(r'<pre id="report">(.*?)</pre>', r.stdout, re.S)
    if not m: raise RuntimeError("the check page did not load: " + r.stderr[-300:])
    return json.loads(m[1].replace("&quot;", '"').replace("&amp;", "&"))


# ---------------------------------------------------------------- server
def handler(root):
    many = not (root / "post.json").exists() and ((root / LIB).is_dir() or any(root.glob("*/post.json")))       # a brand with its posts, or one post

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def ours(self):   # only pages this server gave out may talk to it
            host = (self.headers.get("Host") or "").split(":")[0]; o = self.headers.get("Origin")
            return host in ("localhost", "127.0.0.1") and (not o or urllib.parse.urlparse(o).netloc == self.headers.get("Host"))

        def send(self, code, body, ct="application/json", rev=""):
            b = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
            self.send_response(code); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store"); self.send_header("X-Content-Type-Options", "nosniff")
            if rev: self.send_header("X-Rev", rev)
            self.end_headers(); self.wfile.write(b)

        def file(self, base, rel):
            p = (base / urllib.parse.unquote(rel)).resolve()
            if base.resolve() not in p.parents or not p.is_file() or p.suffix.lower() not in MIME: return self.send(404, {"error": "not found"})
            self.send(200, p.read_bytes(), MIME[p.suffix.lower()])

        def where(self):
            """(post folder, its address, the rest of the path); the folder is None on the page with all posts"""
            u = urllib.parse.urlparse(self.path).path
            if not many: return root, "", u
            m = re.match(r"/p/([^/]+)(/.*)$", u)
            if not m: return None, "", u
            n = urllib.parse.unquote(m[1]); f = root / n
            if "/" in n or "\\" in n or n[0] in "._" or not (f / "post.json").is_file(): return None, "", "/none"
            return f, "/p/" + m[1], m[2]

        def do_GET(self):
            try: self.get()
            except (BrokenPipeError, ConnectionResetError): pass
            except Exception as e: self.send(500, {"error": str(e)})

        def get(self):
            if not self.ours(): return self.send(403, {"error": "no"})
            folder, _, u = self.where()
            if folder is None:
                if u == "/": return self.file(A, "home.html")
                if u == "/posts":
                    with LOCK: return self.send(200, {"brand": read_json(root / LIB / "brand.json", None), "posts": posts(root), "deleted": sorted({re.sub(r"-\d{8}-\d{6}(-\d+)?$", "", x.name) for x in (root / "_obrisano").glob("*") if (x / "post.json").is_file()})})
                if u.startswith("/f/"): return self.file(root / LIB, u[3:])
                if not u.startswith("/a/") and u not in ("/hold", "/ready"): return self.send(404, {"error": "not found"})
            if u == "/": return self.file(A, "editor.html")
            if u == "/lib":
                lib = lib_of(folder)
                with LOCK: return self.send(200, {"has": bool(lib), "many": many, "pics": catalog(lib) if lib else [], "requests": requests(lib) if lib else [], "book": read_json(lib / "book.json", None) if lib else None}, rev=rev(folder))
            if u.startswith("/l/") and lib_of(folder): return self.file(lib_of(folder) / "slike", u[3:])
            if u.startswith("/t/") and lib_of(folder): return self.file(lib_of(folder) / "templates", u[3:])
            if u == "/render": return self.file(A, "render.html")
            if u in ("/hold", "/ready"):
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query); h = HOLD.get(q.get("id", [""])[0])
                if h and u == "/hold": h[0].wait(40)
                elif h:
                    if q.get("bad"): h[1] = q.get("why", ["error"])[0]
                    h[0].set()
                return self.send(200, b"", "text/plain")
            if u == "/state":
                with LOCK: return self.send(200, {**load(folder), "_rev": rev(folder)})
            if u.startswith("/a/"): return self.file(A, u[3:])
            if u.startswith("/f/"): return self.file(folder if (folder / urllib.parse.unquote(u[3:])).is_file() else home(folder), u[3:])
            self.send(404, {"error": "not found"})

        def do_POST(self):
            if not self.ours(): return self.send(403, {"error": "no"})
            u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query); n = int(self.headers.get("Content-Length") or 0)
            if n > 80_000_000: return self.send(413, {"error": "big"})
            body = self.rfile.read(n); folder, base, path = self.where()
            try:
                if folder is None:
                    if path == "/restore" and many:              # the last deleted post of that name comes back
                        i = str(json.loads(body).get("id") or "-"); t = root / "_obrisano"
                        with LOCK:
                            x = max((x for x in t.glob("*") if re.fullmatch(re.escape(i) + r"-\d{8}-\d{6}(-\d+)?", x.name) and (x / "post.json").is_file()), key=lambda x: x.name, default=None)
                            if not x: return self.send(404, {"error": "not found"})
                            q, k = root / i, 2
                            while q.exists(): q = root / f"{i}-{k}"; k += 1
                            shutil.move(str(x), str(q))
                        return self.send(200, {"id": q.name})
                    if path in ("/copy", "/remove") and many:
                        p = root / str(json.loads(body).get("id") or "-")
                        if p.parent != root or p.name[0] in "._" or not (p / "post.json").is_file(): return self.send(404, {"error": "not found"})
                        with LOCK:
                            if path == "/copy":
                                q, k = root / f"{p.name}-kopija", 2
                                while q.exists(): q = root / f"{p.name}-kopija-{k}"; k += 1
                                shutil.copytree(p, q, ignore=shutil.ignore_patterns("export", ".export-*", "pregled.png"))
                                d = read_json(q / "post.json", {}); t = re.sub(r"[*\\\n]+", " ", str(d["slides"][0].get("title") or "")).strip()[:60]; d["name"] = f"{d.get('name') or t or p.name} ({'copy' if d.get('lang') == 'en' else 'kopija'})"; write_json(q / "post.json", d)
                            else:                       # nothing is lost: it moves aside
                                t = root / "_obrisano"; t.mkdir(exist_ok=True); x = t / f"{p.name}-{time.strftime('%Y%m%d-%H%M%S')}"; k = 2
                                while x.exists(): x = x.with_name(re.sub(r"(-\d{8}-\d{6}).*", rf"\1-{k}", x.name)); k += 1
                                shutil.move(str(p), str(x))
                        return self.send(200, {"ok": 1})
                    if path != "/new": return self.send(404, {"error": "not found"})
                    d = json.loads(body); lang = "en" if d.get("lang") == "en" else "sr"
                    with LOCK: p = new_post(root, {"lang": lang, "name": str(d.get("name") or "")[:80], "slides": [{"layout": "cover", "kicker": "", "title": "", "body": ""}]})
                    return self.send(200, {"id": p.name})
                lib = lib_of(folder)
                if path == "/use" and lib:           # a catalogue picture is copied into the post, so the post stays whole
                    f = next((x for x in catalog(lib) if x["file"] == json.loads(body).get("file")), None)
                    if not f: return self.send(404, {"error": "not found"})
                    p = lib / "slike" / f["file"]; return self.send(200, {"name": put(folder, p.stem, p.suffix, p.read_bytes()).name})
                if path == "/request" and lib:
                    d = json.loads(body); text = str(d.get("text") or "").strip()[:1000]
                    if not text: return self.send(400, {"error": "empty"})
                    with LOCK: write_json(lib / "zahtevi.json", requests(lib) + [{"id": os.urandom(3).hex(), "text": text, "cut": bool(d.get("cut")), "post": folder.name, "slide": int(d.get("slide") or 1), "format": str(d.get("format") or "4:5")}])
                    return self.send(200, {"ok": 1})
                if path == "/unrequest" and lib:
                    with LOCK: write_json(lib / "zahtevi.json", [x for x in requests(lib) if x["id"] != json.loads(body).get("id")])
                    return self.send(200, {"ok": 1})
                if path == "/state":
                    d = json.loads(body); assert isinstance(d, dict) and isinstance(d.get("slides"), list) and d["slides"], "no slides"
                    b = d.pop("brand", None); was = d.pop("_rev", None)
                    with LOCK:
                        if was is not None and was != rev(folder): return self.send(409, {"error": "changed"})
                        write_json(folder / "post.json", d)
                        if b: write_json(home(folder) / "brand.json", b)
                        return self.send(200, {"ok": 1, "rev": rev(folder)})
                if path == "/reveal":
                    p = folder / "export"; p.mkdir(exist_ok=True)
                    if sys.platform == "win32": os.startfile(p)
                    else: subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(p)], timeout=10)
                    return self.send(200, {"ok": 1})
                if path == "/upload":
                    name = Path(q["name"][0]).name; e = Path(name).suffix.lower(); what = q.get("kind", ["image"])[0]
                    if e in (".heic", ".heif"): body = usable(body); e = ".jpg"
                    if e not in (IMAGES if what in ("image", "logo", "lib") else IMAGES | FONTS | {".pdf"}): return self.send(400, {"error": "type"})
                    if what == "lib" and lib:
                        try: kind(body)
                        except RuntimeError: return self.send(400, {"error": "picture"})
                        with LOCK: return self.send(200, add_pic(lib, body, Path(name).stem.replace("-", " ").replace("_", " ")[:60], group="Moje slike"))
                    if what in ("image", "logo") and e != ".svg":
                        try: e = kind(body)
                        except RuntimeError: return self.send(400, {"error": "picture"})
                    p = put(folder if what == "image" else home(folder), re.sub(r"[^\w-]+", "-", Path(name).stem).strip("-")[:60] or "slika", e, body)
                    if what != "brand": return self.send(200, {"name": p.name})
                    with LOCK: return self.send(200, {"name": p.name, "brand": add_brand(p.parent, [p])})
                if path == "/export": return self.send(200, {"files": export(folder, self.server.server_address[1], base), "folder": str(folder / "export")})
            except Exception as ex: return self.send(500, {"error": str(ex)})
            self.send(404, {"error": "not found"})
    return H


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder"); ap.add_argument("--port", type=int, default=8780); ap.add_argument("--export", action="store_true")
    ap.add_argument("--check", action="store_true"); ap.add_argument("--brand", nargs="+")
    ap.add_argument("--studio"); ap.add_argument("--google-fonts", action="store_true"); ap.add_argument("--new"); ap.add_argument("--requests", action="store_true"); ap.add_argument("--add"); ap.add_argument("--lang", choices=("sr", "en"), default="")
    for x in ("title", "group", "request", "by", "cost", "prompt"): ap.add_argument("--" + x, default="")
    a = ap.parse_args()
    folder = Path(a.folder).expanduser().resolve()
    if not folder.exists() and (a.check or a.export or a.requests or a.google_fonts or not (a.studio or a.brand or a.new or a.add) and not folder.parent.exists()): sys.exit(f"there is no folder {folder}")
    folder.mkdir(parents=True, exist_ok=True); show = lambda d: print(json.dumps(d, ensure_ascii=False, indent=1))
    if a.studio: return show(studio(folder, Path(a.studio).expanduser(), a.lang))
    if a.google_fonts: return show(google_fonts(lib_of(folder) or sys.exit("there is no brand here yet: first --studio or --brand, on the brand folder")))
    if a.new:
        f = None if a.new == "-" else Path(a.new).expanduser().resolve()
        try: return print(new_post(folder, json.loads(f.read_text(encoding="utf-8") if f else sys.stdin.read()), f.parent if f else None))
        except (OSError, ValueError, RuntimeError) as e: sys.exit(f"the post was not added: {e}")
    if a.requests: return show(requests(lib_of(folder)) if lib_of(folder) else [])
    if a.add:
        lib = lib_of(folder) or folder / LIB; lib.mkdir(exist_ok=True); asked = next((x for x in requests(lib) if x["id"] == a.request), None)
        if a.request and not asked: sys.exit(f"there is no request {a.request}")
        try: b = usable(fetch(a.add) if re.match(r"https?://", a.add) else Path(a.add).expanduser().read_bytes()); kind(b)
        except (OSError, RuntimeError) as e: sys.exit(f"the picture was not added: {e}")
        show(add_pic(lib, b, a.title or (asked["text"][:60] if asked else Path(urllib.parse.urlparse(a.add).path).stem), group=a.group or ("Nove slike" if a.by else "Moje slike"), by=a.by, cost=a.cost, prompt=a.prompt, request=a.request))
        if asked: write_json(lib / "zahtevi.json", [x for x in requests(lib) if x["id"] != a.request])
        return
    if a.brand:
        base = folder; folder = home(folder) if (folder / "post.json").exists() else folder / LIB; folder.mkdir(exist_ok=True)
        got = []
        for f in map(lambda x: Path(x).expanduser().resolve(), a.brand):
            if not f.is_file(): sys.exit(f"there is no file {f}")
            if f.parent != folder: shutil.copyfile(f, folder / f.name)
            got.append(folder / f.name)
        old = read_json(folder / "brand.json", {}); kept = []; b = add_brand(folder, got, kept)
        if folder.name == LIB: b["name"] = b.get("name") or base.name
        if a.lang: b["lang"] = a.lang
        write_json(folder / "brand.json", b)
        gone = sorted({h.upper() for h in re.findall(r"#[0-9a-fA-F]{6}\b", json.dumps([b.get("look"), read_json(folder / "book.json", {})]))} - {h.upper() for h in b.get("colors", []) + b.get("palette", []) + ["#FFFFFF", "#000000"]})
        return show({**{k: v for k, v in b.items() if k != "imported"}, **({"kept_your_corrections": sorted(set(kept))} if kept else {}),
                     **({"changed": {k: [old[k], b[k]] for k in ("palette", "handle", "fonts", "logo") if k in old and old[k] != b.get(k)}} if old else {}),
                     **({"old_colours_in_look_or_book": gone} if gone and old else {})})
    batch = a.export or a.check
    if batch and not (folder / "post.json").exists(): sys.exit("give the folder of one post")
    if batch: load(folder)                                          # a broken post.json is named here, not deep in Chrome
    try: srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0 if batch else a.port), handler(folder))
    except OSError: sys.exit(f"port {a.port} is taken: maybe this editor already runs there, else use another --port")
    port = srv.server_address[1]
    if not batch:
        print(f"editor: http://localhost:{port}", flush=True)
        try: srv.serve_forever()
        except KeyboardInterrupt: return
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    if a.check:
        rep = check(folder, port); print(json.dumps(rep)); bad = [r for r in rep if r["issues"]]; w = wrong(load(folder))
        for x in w: print("FIX " + x)
        for r in bad: print(f"FIX slide {r['slide']}: " + "; ".join(f"{k} = {MEANS.get(k, k)}" for k in r["issues"]))
        if not bad and not w: print("OK - every slide fits")
        for x in notes(load(folder)): print("NOTE " + x)
        for r in rep:
            for k in r.get("notes", []): print(f"NOTE slide {r['slide']}: " + {"half": "the lower half is empty: bigger title, a picture, one more thought, or look.<layout>.valign bottom", "light": "a light photo goes dark under the text: img.mode top keeps it bright", "tiny": "the picture is small and will be blurred at this size"}[k])
    if a.export: print("\n".join(str(folder / "export" / n) for n in export(folder, port))); print("the whole post in one picture, for you to look at: " + str(sheet(folder, port)))


if __name__ == "__main__":
    try: main()
    except (RuntimeError, FileNotFoundError, json.JSONDecodeError) as e: sys.exit(f"error: {e}")
