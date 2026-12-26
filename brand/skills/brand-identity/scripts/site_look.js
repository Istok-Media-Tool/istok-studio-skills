// Run in the page (browser tool). What the site really uses, by how much of it there is: fonts, sizes, colours, logo files.
(() => {
  const fonts = {}, sizes = {}, text = {}, fills = {}, radius = {}, seen = {};
  const cx = Object.assign(document.createElement("canvas"), { width: 1, height: 1 }).getContext("2d", { willReadFrequently: true });
  // Through a canvas, because browsers report rgb(), lab(), oklch() ... depending on how the CSS was written.
  const hex = (c) => {
    if (c in seen) return seen[c];
    cx.clearRect(0, 0, 1, 1); cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
    const [r, g, b, a] = cx.getImageData(0, 0, 1, 1).data;
    return (seen[c] = a < 128 ? null : "#" + [r, g, b].map((x) => x.toString(16).padStart(2, "0")).join("").toUpperCase());
  };
  const add = (o, k, n) => { if (k) o[k] = (o[k] || 0) + n; };
  for (const e of document.querySelectorAll("body, body *")) {
    const s = getComputedStyle(e), r = e.getBoundingClientRect();
    if (!r.width || !r.height || s.visibility === "hidden") continue;
    const n = [...e.childNodes].filter((x) => x.nodeType === 3).map((x) => x.textContent.trim()).join("").length;
    if (n) {
      add(fonts, `${s.fontFamily.split(",")[0].replace(/["']/g, "")} ${s.fontWeight}${s.fontStyle === "italic" ? " italic" : ""}`, n);
      add(sizes, `${Math.round(parseFloat(s.fontSize))}px`, n);
      add(text, hex(s.color), n);
    }
    add(fills, hex(s.backgroundColor), Math.round(r.width * r.height));
    if (["A", "BUTTON"].includes(e.tagName) && hex(s.backgroundColor)) add(radius, `button ${hex(s.backgroundColor)} on ${hex(s.color)} radius ${s.borderRadius}`, 1);
  }
  const top = (o) => Object.fromEntries(Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, 16));
  return JSON.stringify({
    url: location.href, title: document.title, fonts: top(fonts), sizes: top(sizes), text: top(text), fills: top(fills), buttons: top(radius),
    logos: [...new Set([...document.querySelectorAll("img, link[rel*=icon], meta[property='og:image']")].filter((i) => /logo|icon|brand/i.test((i.src || i.href || i.content || "") + (i.alt || ""))).map((i) => i.src || i.href || i.content))].slice(0, 12),
    links: [...new Set([...document.links].filter((a) => a.host === location.host).map((a) => a.pathname))].slice(0, 30),
  });
})()
