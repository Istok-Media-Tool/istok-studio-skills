#!/usr/bin/env python3
"""
Process history of a website: one static folder that keeps every step of how
the site was made (inspiration rounds with likes / dislikes, decisions, colour
tests, screenshots, the handover) so it can be shown later, even after the
picker's localhost links are gone and the image links have expired.

  history/
    process.json        the log (list of steps, oldest first)
    round_1.json ...    written by picker.py when a round is sent
    img/                local copies of every image (no outside links needed)
    index.html          the whole story on one page (built by this script)

Commands:
  python3 history.py add  --dir history --title "Colours" --text "..." [--image a.png ...] [--kind decision|note|test|handover]
  python3 history.py round --dir history --round 2 --candidates c.json [--picks p.json] [--title ...] [--text ...]
        (record a round after the fact; picker.py does this by itself)
  python3 history.py build --dir history [--site "Sobot.rs"] [--lang sr|en]

Everything is relative paths: zip the folder, publish it (Claude artifact,
Vercel) and the link keeps working.
"""
import argparse, datetime, html, json, os, shutil, subprocess, sys, urllib.request

T = {
    "sr": {"title": "Kako je nastajao sajt", "round": "Krug inspiracije", "liked": "sviđa mi se", "disliked": "ne sviđa mi se",
           "none": "bez izbora", "general": "Komentar", "picks": "Izbor", "of": "od", "open": "otvori sliku",
           "kinds": {"round": "Inspiracija", "decision": "Odluka", "note": "Beleška", "test": "Proba", "handover": "Predaja"}},
    "en": {"title": "How the site was made", "round": "Inspiration round", "liked": "like", "disliked": "not for me",
           "none": "no pick", "general": "Comment", "picks": "Picks", "of": "of", "open": "open image",
           "kinds": {"round": "Inspiration", "decision": "Decision", "note": "Note", "test": "Test", "handover": "Handover"}},
}


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def load_log(d):
    p = os.path.join(d, "process.json")
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return {"site": "", "steps": []}


def save_log(d, log):
    json.dump(log, open(os.path.join(d, "process.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def keep_image(d, src, name):
    """Copy a local file or download a URL into history/img; return the relative path."""
    os.makedirs(os.path.join(d, "img"), exist_ok=True)
    ext = os.path.splitext(src.split("?")[0])[1].lower() or ".jpg"
    rel = f"img/{name}{ext}"
    dst = os.path.join(d, rel)
    if os.path.exists(dst):
        return rel
    try:
        if src.startswith("http"):
            req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r, open(dst, "wb") as f:
                f.write(r.read())
        else:
            shutil.copyfile(src, dst)
    except Exception as e:
        print(f"could not keep {src}: {e}", file=sys.stderr)
        return None
    return rel


def record_round(d, n, items, picks=None, title="", text=""):
    """Store a round with local copies of its images. items = candidates list."""
    base_items = []
    for i, it in enumerate(items):
        src = it.get("path") or it.get("url")
        if it.get("path") and not os.path.isabs(it["path"]):
            src = os.path.join(it.get("_base", "."), it["path"])
        rel = keep_image(d, src, f"r{n}_{i:02d}_{it.get('id', i)}") if src else None
        base_items.append({k: it.get(k) for k in ("id", "direction", "note", "source", "link")} |
                          {"img": rel, "orig_url": it.get("url")})
    rnd = {"round": n, "date": now(), "title": title, "text": text, "items": base_items,
           "picks": picks or {"likes": [], "dislikes": [], "general": ""}}
    json.dump(rnd, open(os.path.join(d, f"round_{n}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log = load_log(d)
    log["steps"] = [s for s in log["steps"] if not (s.get("kind") == "round" and s.get("round") == n)]
    log["steps"].append({"kind": "round", "round": n, "date": rnd["date"], "title": title, "text": text})
    save_log(d, log)
    return rnd


CSS = """
*{box-sizing:border-box}body{margin:0;background:#f6f6f3;color:#1b1b1b;font:16px/1.55 -apple-system,Segoe UI,Inter,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:48px 28px 90px}
h1{font-size:40px;letter-spacing:-.03em;margin:0 0 6px}.sub{color:#777;margin:0 0 46px}
.step{position:relative;padding:0 0 46px 40px;border-left:2px solid #ddd;margin-left:10px}
.step:last-child{border-color:transparent}
.dot{position:absolute;left:-11px;top:2px;width:20px;height:20px;border-radius:50%;background:#1b1b1b;border:4px solid #f6f6f3}
.k{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:#888}.k b{color:#1b1b1b}
h2{font-size:24px;letter-spacing:-.02em;margin:4px 0 8px}
.txt{max-width:760px;white-space:pre-wrap;margin:0 0 16px;color:#333}
.g{columns:5 190px;column-gap:12px}
.c{break-inside:avoid;margin:0 0 12px;border-radius:10px;overflow:hidden;background:#fff;outline:3px solid transparent;position:relative}
.c img{width:100%;display:block}.c.like{outline-color:#d9b44a}.c.no{outline-color:#d0453b}.c.no img{opacity:.5}
.c .cap{padding:7px 9px;font-size:12px;color:#666}.c .cm{padding:0 9px 8px;font-size:12px;color:#1b1b1b;font-style:italic}
.b{position:absolute;top:8px;right:8px;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:700}
.like .b{background:#d9b44a;color:#111}.no .b{background:#d0453b;color:#fff}
.sum{font-size:13px;color:#666;margin:0 0 12px}
.imgs{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px}
.imgs a img{width:100%;border-radius:10px;display:block;box-shadow:0 4px 18px rgba(0,0,0,.08)}
.more{display:inline-block;margin-top:6px;font-size:13px;color:#555}
"""


def card(it, state, comment, t):
    cls = {"like": "like", "no": "no"}.get(state, "")
    badge = f'<span class="b">{t["liked"] if state == "like" else t["disliked"]}</span>' if cls else ""
    cap = " · ".join(x for x in (it.get("direction"), it.get("note")) if x)
    img = f'<a href="{html.escape(it["img"])}" target="_blank"><img src="{html.escape(it["img"])}" loading="lazy"></a>' if it.get("img") else ""
    cm = f'<div class="cm">„{html.escape(comment)}“</div>' if comment else ""
    return f'<div class="c {cls}">{img}{badge}<div class="cap">{html.escape(cap)}</div>{cm}</div>'


def round_block(rnd, t, only_grid=False):
    st, cm = {}, {}
    for k, s in (("likes", "like"), ("dislikes", "no")):
        for o in rnd["picks"].get(k, []):
            st[o["i"]] = s
            if o.get("comment"):
                cm[o["i"]] = o["comment"]
    nl, nd = len(rnd["picks"].get("likes", [])), len(rnd["picks"].get("dislikes", []))
    summ = f'{t["picks"]}: ♥ {nl} · ✕ {nd} {t["of"]} {len(rnd["items"])}' if (nl or nd) else t["none"]
    gen = rnd["picks"].get("general")
    gen = f'<p class="txt"><b>{t["general"]}:</b> {html.escape(gen)}</p>' if gen else ""
    grid = "".join(card(it, st.get(i), cm.get(i), t) for i, it in enumerate(rnd["items"]))
    return f'<p class="sum">{summ}</p>{gen}<div class="g">{grid}</div>'


def page(title, sub, body):
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{CSS}</style></head><body><div class="wrap"><h1>{html.escape(title)}</h1><p class="sub">{html.escape(sub)}</p>{body}</div></body></html>'


def build(d, site="", lang="sr"):
    t = T[lang]
    log = load_log(d)
    site = site or log.get("site", "")
    if site and not log.get("site"):
        log["site"] = site
        save_log(d, log)
    blocks = []
    for s in log["steps"]:
        kind = s.get("kind", "note")
        head = f'<div class="k"><b>{t["kinds"].get(kind, kind)}</b> · {html.escape(s.get("date", ""))}</div>'
        if kind == "round":
            rp = os.path.join(d, f'round_{s["round"]}.json')
            if not os.path.exists(rp):
                continue
            rnd = json.load(open(rp, encoding="utf-8"))
            ttl = s.get("title") or f'{t["round"]} {s["round"]}'
            txt = f'<p class="txt">{html.escape(s["text"])}</p>' if s.get("text") else ""
            body = round_block(rnd, t)
            # standalone page per round as well
            open(os.path.join(d, f'round_{s["round"]}.html'), "w", encoding="utf-8").write(
                page(f'{site} – {ttl}', rnd["date"], txt + body))
            blocks.append(f'<div class="step"><span class="dot"></span>{head}<h2>{html.escape(ttl)}</h2>{txt}{body}'
                          f'<a class="more" href="round_{s["round"]}.html">round_{s["round"]}.html</a></div>')
        else:
            txt = f'<p class="txt">{html.escape(s["text"])}</p>' if s.get("text") else ""
            imgs = "".join(f'<a href="{html.escape(p)}" target="_blank"><img src="{html.escape(p)}" loading="lazy"></a>' for p in s.get("images", []))
            imgs = f'<div class="imgs">{imgs}</div>' if imgs else ""
            blocks.append(f'<div class="step"><span class="dot"></span>{head}<h2>{html.escape(s.get("title", ""))}</h2>{txt}{imgs}</div>')
    title = f'{site} – {t["title"]}' if site else t["title"]
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(title, f'{len(log["steps"])} · {now()}', "".join(blocks)))
    print("built", os.path.join(d, "index.html"))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("add"); a.add_argument("--dir", default="history"); a.add_argument("--title", required=True)
    a.add_argument("--text", default=""); a.add_argument("--image", nargs="*", default=[])
    a.add_argument("--kind", default="note", choices=["decision", "note", "test", "handover"]); a.add_argument("--date")
    r = sp.add_parser("round"); r.add_argument("--dir", default="history"); r.add_argument("--round", type=int, required=True)
    r.add_argument("--candidates", required=True); r.add_argument("--picks"); r.add_argument("--title", default=""); r.add_argument("--text", default="")
    r.add_argument("--date")
    b = sp.add_parser("build"); b.add_argument("--dir", default="history"); b.add_argument("--site", default=""); b.add_argument("--lang", default="sr", choices=list(T))
    x = ap.parse_args()
    os.makedirs(x.dir, exist_ok=True)
    if x.cmd == "add":
        log = load_log(x.dir)
        n = len(log["steps"]) + 1
        imgs = [p for p in (keep_image(x.dir, src, f"s{n:02d}_{i}") for i, src in enumerate(x.image)) if p]
        log["steps"].append({"kind": x.kind, "date": x.date or now(), "title": x.title, "text": x.text, "images": imgs})
        save_log(x.dir, log); build(x.dir)
    elif x.cmd == "round":
        items = json.load(open(x.candidates, encoding="utf-8"))
        base = os.path.dirname(os.path.abspath(x.candidates))
        for it in items:
            it["_base"] = base
        picks = json.load(open(x.picks, encoding="utf-8")) if x.picks else None
        rnd = record_round(x.dir, x.round, items, picks, x.title, x.text)
        if x.date:
            log = load_log(x.dir)
            for s in log["steps"]:
                if s.get("kind") == "round" and s.get("round") == x.round:
                    s["date"] = x.date
            save_log(x.dir, log)
        build(x.dir)
    else:
        build(x.dir, x.site, x.lang)


if __name__ == "__main__":
    main()
