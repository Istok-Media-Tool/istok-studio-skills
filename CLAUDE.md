# Working on these skills

- Every skill starts with the **brand gate**: it reads the brand, and with no brand it
  tells the person what would be guessed before anything is made. Without it people get
  the same generic result as everybody else, so no skill ships without it.
- The text lives in `brand_gate.py`. After adding or changing a skill run
  `python3 brand_gate.py`; `python3 brand_gate.py --check` must pass before a push.
  Never edit the block inside a `SKILL.md`.
- A new skill gets the full gate by itself. `LIGHT` is for technical steps on existing
  material, `NONE` only for skills that make the brand or only measure something.
- **The font Impact is forbidden everywhere**, also as a fallback (Istok, 2026-12-16 and
  2027-01-01), and a finished page is opened as a page, never linked as an .html file. Both
  rules are `HOUSE` in `brand_gate.py` and go into every skill. `--check` and `publish.py`
  refuse when Impact is anywhere in the code.
- **Everything must work on a Mac and on a PC with Windows** (Istok, 2027-01-02). What differs is in
  `video-edit/skills/basic/scripts/host.py` and `basic/WINDOWS.md`: no symlinks, no hard-coded Homebrew or
  `~/Library/Fonts` paths, no Swift without `look.py`. A push that touches `video-edit/` runs
  `tests/edit_test.py` on a real Windows (GitHub Actions, "Windows"); it must be green.
