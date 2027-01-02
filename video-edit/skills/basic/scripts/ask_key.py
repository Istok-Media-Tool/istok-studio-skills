#!/usr/bin/env python3
"""
A window with a hidden field for a transcription key, for Windows (on a Mac: the osascript command in
basic/SKILL.md). The key goes straight into its file; it is never printed and never goes through the chat.

  python3 ask_key.py groq|elevenlabs [--language sr|en]
"""
import argparse
from pathlib import Path

KEYS = {"groq": ("Groq", "gsk_"), "elevenlabs": ("ElevenLabs", "sk_")}
TEXT = {"sr": ("Nalepi {} API klju\u010d (po\u010dinje sa {}):", "Sa\u010duvaj", "Otka\u017ei"),
        "en": ("Paste the {} API key (starts with {}):", "Save", "Cancel")}


def save(which, key):
    key = (key or "").strip()
    if not key.startswith(KEYS[which][1]):
        return f"not saved: does not start with {KEYS[which][1]}" if key else "not saved: closed without a key"
    f = Path.home() / ".config" / which / "api_key"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(key, encoding="utf-8")
    f.chmod(0o600)
    return "saved"


def window(which, lang):
    import tkinter as tk
    label, ok, cancel = TEXT[lang]
    got = []
    w = tk.Tk()
    w.title("Istok Studio")
    w.attributes("-topmost", True)      # otherwise it opens behind Claude and nobody sees it
    tk.Label(w, text=label.format(*KEYS[which]), padx=24, pady=16).pack()
    e = tk.Entry(w, show="\u2022", width=52)
    e.pack(padx=24)
    row = tk.Frame(w, pady=16)
    row.pack()

    def done(*_):
        got.append(e.get())
        w.destroy()
    w.ok = tk.Button(row, text=ok, width=12, command=done)
    w.ok.pack(side="left", padx=6)
    tk.Button(row, text=cancel, width=12, command=w.destroy).pack(side="left", padx=6)
    e.bind("<Return>", done)
    w.after(280000, w.destroy)
    w.after(100, e.focus_force)
    w.entry, w.got = e, got
    return w


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("which", choices=KEYS)
    ap.add_argument("--language", choices=TEXT, default="sr")
    a = ap.parse_args()
    w = window(a.which, a.language)
    w.mainloop()
    print(save(a.which, w.got[0] if w.got else ""))
