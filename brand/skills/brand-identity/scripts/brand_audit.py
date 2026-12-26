#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow", "pymupdf"]
# ///
"""Reads an existing brand. Run with uv, which fetches what it needs:

uv run brand_audit.py posts posts.json DIR [OWNER]   downloads the pictures of posts (Apify instagram-scraper JSON), named by
                                                     number, date and owner; posts of other accounts (collabs) go to DIR/others
uv run brand_audit.py sheet DIR out.jpg [COLUMNS]    all pictures of a folder on one numbered sheet, to look at together
uv run brand_audit.py colors DIR                     main colours of a folder of pictures, and in how many pictures each one is big
uv run brand_audit.py pdf book.pdf DIR               a PDF brand book: every page as a picture, text, embedded fonts, drawn colours"""
import collections, io, json, pathlib, sys, urllib.request

PIC = {".jpg", ".jpeg", ".png", ".webp"}


def pics(d):
    out = sorted(p for p in pathlib.Path(d).iterdir() if p.suffix.lower() in PIC)
    return out or sys.exit(f"no pictures in {d}")


def posts(src, d, owner=None):
    from PIL import Image
    d = pathlib.Path(d)
    items = json.loads(pathlib.Path(src).read_text())
    items = sorted((x for x in items if x.get("displayUrl")), key=lambda x: x.get("timestamp", ""), reverse=True)
    count = collections.Counter()
    for i, x in enumerate(items, 1):
        who = x.get("ownerUsername", "")
        to = d if not owner or who == owner else d / "others"
        to.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(urllib.request.Request(x["displayUrl"], headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
                Image.open(io.BytesIO(r.read())).convert("RGB").save(to / f"{i:02d}_{x.get('timestamp', '')[:10]}_{who}_{x.get('shortCode', '')}.jpg", quality=90)
            count[who] += 1
        except Exception as e:
            print(f"{i:02d} not saved: {e}")
    print(dict(count))


def sheet(d, out, cols=6):
    from PIL import Image, ImageDraw, ImageFont
    ps, w, h, g = pics(d), 300, 375, 8
    rows = -(-len(ps) // cols)
    s = Image.new("RGB", (cols * (w + g) + g, rows * (h + g) + g), "#808080")
    dr, font = ImageDraw.Draw(s), ImageFont.load_default(26)
    for i, p in enumerate(ps):
        im = Image.open(p).convert("RGB")
        im.thumbnail((w, h))
        x, y = g + i % cols * (w + g), g + i // cols * (h + g)
        s.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))
        n = p.stem.split("_")[0][:6]
        dr.rectangle((x, y, x + 16 + 14 * len(n), y + 34), fill="black")
        dr.text((x + 7, y + 2), n, fill="white", font=font)
    s.save(out, quality=88)
    print(out, s.size, len(ps), "pictures")


def colors(d):
    from PIL import Image
    ps, big, total = pics(d), collections.Counter(), collections.Counter()
    for p in ps:
        im = Image.open(p).convert("RGB")
        im.thumbnail((160, 160))
        # 6 levels a channel, then the average of each bin: close shades count as one colour
        bins = collections.defaultdict(list)
        b = im.tobytes()
        px = list(zip(b[::3], b[1::3], b[2::3]))
        for c in px:
            bins[tuple(v * 6 // 256 for v in c)].append(c)
        for k, v in bins.items():
            total[k] += len(v) / len(px)
            if len(v) > .12 * len(px):
                big[k] += 1
        for k, v in bins.items():
            mean.setdefault(k, []).extend(v[:200])
    for k, share in total.most_common(14):
        m = mean[k]
        print("#" + "".join(f"{sum(c[i] for c in m) // len(m):02X}" for i in range(3)), f"{share / len(ps):6.1%} of all, big in {big[k]}/{len(ps)}")


mean = {}


def pdf(src, d):
    import pymupdf as fitz
    d = pathlib.Path(d)
    d.mkdir(parents=True, exist_ok=True)
    doc, fonts, cols, text = fitz.open(src), collections.Counter(), collections.Counter(), []
    for n, page in enumerate(doc, 1):
        page.get_pixmap(matrix=fitz.Matrix(1400 / page.rect.width, 1400 / page.rect.width)).save(d / f"{n:03d}.png")
        text.append(f"--- page {n}\n{page.get_text()}")
        for b in page.get_text("dict")["blocks"]:
            for s in (s for l in b.get("lines", []) for s in l["spans"]):
                fonts[f"{s['font'].split('+')[-1]} {s['size']:.0f} pt"] += len(s["text"].strip())
                cols[f"#{s['color']:06X} text"] += 1
        for g in page.get_drawings():
            if g.get("fill"):
                cols["#" + "".join(f"{round(v * 255):02X}" for v in g["fill"][:3]) + " shape"] += 1
    (d / "text.txt").write_text("\n".join(text))
    print(f"{len(doc)} pages in {d}, text in text.txt")
    print("embedded fonts:", sorted({f[3].split("+")[-1] for p in doc for f in p.get_fonts()}) or "none (text is outlines or pictures: read the pages by eye)")
    print("used:", fonts.most_common(16))
    print("colours:", cols.most_common(20))


a = sys.argv[1:]
if len(a) in (3, 4) and a[0] == "posts":
    posts(*a[1:])
elif len(a) in (3, 4) and a[0] == "sheet":
    sheet(a[1], a[2], *(int(x) for x in a[3:]))
elif len(a) == 2 and a[0] == "colors":
    colors(a[1])
elif len(a) == 3 and a[0] == "pdf":
    pdf(*a[1:])
else:
    sys.exit(__doc__)
