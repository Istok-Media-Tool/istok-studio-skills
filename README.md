# ISTOK video-edit skills

Claude Code skills for editing talking-head reels (Instagram / TikTok / Shorts).
Record everything in one take, with mistakes and retakes. Claude cuts it by your
script, then adds zoom, captions, B-roll, close-ups, a title behind your head,
music that hits your key words, and chapter graphics, all in the **Istok
house style**.

> **For ISTOK course students only.** The repository is public so installing
> and updating is one command, but the skills are licensed only to people
> enrolled in the ISTOK course. See [LICENSE](LICENSE).

## Install

The easy way: paste this to Claude Code. It installs the skills and every program they use, after one yes from you:

```
Install everything for Istok Studio, following https://github.com/Istok-Media-Tool/istok-studio-skills/blob/main/INSTALL.md
```

By hand:

```
/plugin marketplace add Istok-Media-Tool/istok-studio-skills
/plugin install video-edit@istok-studio-skills
/plugin install web-design@istok-studio-skills
/plugin install brand@istok-studio-skills
```

Then ask Claude: **"Check my setup for the video-edit skills."**

### New versions arrive by themselves

The easy way above turns on automatic updates. Installed by hand, or a while ago? Paste this to Claude Code once:

```
Turn on automatic updates for the Istok Studio skills, following step 2 of https://github.com/Istok-Media-Tool/istok-studio-skills/blob/main/INSTALL.md
```

Claude Code then checks for a new version a few minutes after you start working. The new version is used the next
time you open Claude. To update right away: `/plugin marketplace update istok-studio-skills`

## What you need

- **A Mac** (Apple Silicon or Intel) **or a PC with Windows 10 / 11.** Claude installs the rest:
  [INSTALL.md](INSTALL.md). On a PC that is one script, and the list below is for a Mac.
- [Homebrew](https://brew.sh), then:
  `brew install ffmpeg ffmpeg-full rubberband node` and `brew install --cask font-inter`
- Xcode Command Line Tools: `xcode-select --install`
- Python 3.9+ with `numpy`, `scipy`, `opencv-python`
- For the title behind the head, chapter cards, scrapbook and illustrated story: the HyperFrames
  skills and CLI (`npx hyperframes`)

## Transcription (recommended: an ElevenLabs key)

Speech is transcribed in this order: **ElevenLabs** Scribe v2, then **Groq**
Whisper, then local Whisper. With a key, a transcript takes seconds instead of
minutes. One of the two keys is enough, and the free plans are fine.

The language is detected automatically. Any language works, and Serbian always
comes out in Latin script.

1. Create a key:
   - ElevenLabs: [elevenlabs.io/app/settings/api-keys](https://elevenlabs.io/app/settings/api-keys)
     → Create API Key, enable Speech to Text. Copy the key that starts with `sk_`
     (it is shown only once).
   - Groq: [console.groq.com/keys](https://console.groq.com/keys) → Create API Key
     (starts with `gsk_`).
2. Tell Claude: **"Open a window so I can enter my ElevenLabs key"** (or Groq key).
   Paste the key into that window, **never into the chat**. It is stored only on
   your computer (`~/.config/elevenlabs/api_key` or `~/.config/groq/api_key`).

Without a key everything still works, only slower, through local
[Whisper](https://github.com/openai/whisper): `pip install -U openai-whisper`.

## What's inside

| Skill | What it does |
|---|---|
| `istok` | **the whole edit in one go** - say "apply the istok skill" (or "primeni istok skill") and Claude runs every skill below in order and renders the whole video with its own choices; then the editor opens so you change what you want and it renders again; "open the edit visualizer" shows, full screen, how the reel was put together (media bins, clips flying onto a timeline, the finished reel playing) |
| `script` | writes the script before you film (the Yellow Bird method): researches the story for twists and for unusual objects, props and visual proofs, gives you the lists, then builds a scenario with a microhook about every 10 s, a twist and a props list, and checks the gaps |
| `series-reference` | adds ONE reference to a series people are watching right now (Netflix's official weekly Top 10, HBO / Max hits checked by search) where the script has room and the show explains the point better - scores every candidate, says "no reference" when nothing is strong enough, writes the line, the tag and a visual with no footage or logos |
| `storyboard` | plans the shoot from any script: 10-14 frames of YOU (from one photo of you where you film) with the real props, as a comic strip with the spoken line in speech bubbles; a shooting plan grouped by camera setup (front, close inserts, top-down, location) with camera / light / sound and, for every setup, a cartoon bird's-eye view of the room to scale (you, the phone on its tripod 2-3 m away with the zoom, the COB light pointing into a white wall, the monitor close to you - each one circled) plus the iPhone screen with the zoom button to tap, and a how-to-film basics box; the order of the day and a tick-off checklist that works on the phone and prints. Works with an image tool (ElevenLabs, fal) or without one |
| `basic` | cuts a raw take by the script (transcription + silence detection), picks the best take of every repeated line, tight pacing, checks every render |
| `plan-editor` | interactive editor in the browser: zoom by word, caption fixes, B-roll, close-up sliders, takes side by side, title, music places |
| `zoom` | content-driven punch-in zoom, centred on the face, never cutting off what you show |
| `subtitle` | phrase captions (ASS + libass) that break where you pause and never cover a face |
| `title-behind` | a huge title behind your head (you are cut out in front of it) |
| `music` | finds tracks, rearranges them so the strongest moments land on your key words, ends on the track's own final chord, mixes under the voice |
| `chapter-cards` | one planned card system for the parts of the video, with a timeline |
| `scrapbook` | TikTok "scrapbook" look around the head: cut-out letters, a paper note, marker doodles that follow the head through zooms |
| `illustrated-story` | one hand-drawn world told with you: drawn scenes wiped in by leaves, signs that pop on your words, a character flying out of the drawing, an object on your palm that follows your hand |
| `room-graphics` | drawn watercolour characters that live in the real room: they walk in through the real door, stand on the floor at the right size, go behind the desk and the speaker, react to your words, walk out - with real steps and small sounds |
| `akvarel-stil` | the one graphics look for every video: watercolour puppets in the band-painting hand, with the painting code and a reference |
| `3d-grafike` | real 3D characters, animals and props in YOUR brand's style (your colours, in felt, clay, glossy toy, paper, wood or watercolour) that stand on your real table, shelf or floor: with shadows, behind or in front of you, following the camera, acting on the exact word. The character is first drawn with ElevenLabs or fal, then modelled in [Blender](https://www.blender.org/download/) (free; Claude offers to install it the first time) |

## Website skill (web-design plugin)

```
/plugin install web-design@istok-studio-skills
```

Say **"napravi sajt"** / **"make a website"**. Claude will not build anything
until it has the brief: who you are and your true facts, your own words and
tone, inspiration (it sends you to Pinterest with exact searches, or finds
candidates itself and opens a page where you click what you like and what
you don't), your photos - or scenes of you generated from 3-5 photos, which
needs an image tool connected (fal or ElevenLabs) - your sign or logo, and
what visitors should do. It writes `brief.md`, you say OK, then it builds,
checks on desktop and phone, and publishes on Vercel when you ask.

## Brand skills (brand plugin)

```
/plugin install brand@istok-studio-skills
```

Say **"ispitaj me o mom brendu"** / **"interview me about my business"**. Claude first reads your
site, your Instagram and your reviews, then asks one short question at a time, about things that really
happened: a job you turned down, a mistake that cost you, what a customer never sees. You type or talk, about
15 minutes. Every answer is saved in your brand in Istok Studio, and posts, scripts and the identity are made
from it. The other skills call this interview by themselves whenever they need something only you know.

Say **"smisli ime za moj brend"** / **"find a name for my brand"**. Claude
first looks at what every competitor in your field is called and shows where
they all sound the same, writes ten bad names, asks the naming questions, then
proposes names across the name types (no abbreviations, no Greek gods, no
"Best"). The shortlist is shown in context - on a sign, a post, a pack, in a
sentence - scored in a 1-10 table, and checked for meanings, trademarks,
domain and handle. With the Istok Studio connector, the chosen name and its
story are written into your brand.

Say **"napravi brend identitet"** / **"make a brand identity"**. Claude reads
what the brand already has, finds one idea nobody else could use, shows 2-3
directions on your own posts, then builds the logo, colours, type, pictures and
6-10 post templates. Everything lands on the brand's page in Istok Studio, where
each template has a button that opens Claude or ChatGPT with a prompt for that post.

Don't want any of that? Say **"samo mi napravi objavu"** / **"just make me a post"**.
Claude draws your post in three ready looks, three more as many times as you like,
and remembers the one you choose, so every next post looks like the same firm.

Say **"otvori editor za moj brend"** / **"open the post editor for my brand"**, or ask for a post or
a carousel. Claude reads the brand book first (from Istok Studio, or a PDF you send), writes the slides and
opens one editor that works for any brand: your colours, fonts, logo, post templates, rules and pictures are
in it. Click a text to change it, then save PNGs ready to post. It needs Google Chrome or Microsoft Edge.
Connect fal or ElevenLabs in Claude and it also suggests new visuals for every post and draws them in your brand's
style: you see the ideas and the price first, and nothing is made without your yes.

Say **"proveri da li je ovo u brendu"** / **"is this on brand"** and send what you or somebody else made: a post,
a video, a landing page, a caption. Claude measures it against your brand book in Istok Studio, says whether it
belongs, marks what is wrong on the picture, and gives a ready fix for each thing: the new sentence, the exact
colour, the exact size. If the whole piece misses the brand, you see a proposal of a new version.

Say **"redizajniraj moj Instagram"** / **"redesign my Instagram feed"** once the
brand book is there. Claude pulls your last posts, shows what makes the profile a
mess, proposes 2-3 cover systems on your own posts, redraws every cover and gives you a
Now / New page and a zip. Covers of published reels can be swapped; published images
and carousels can't, so those covers are for what comes next.

Already have a brand? Say **"već imam brend, evo sajt i Instagram"** / **"here is
my brand book"** and paste a link or a PDF. Claude reads the identity out of it,
shows where it falls apart (five headline fonts, three slogans), agrees with you
on what stays, and writes the one system into Studio.

## Your own style

The skills follow the Istok house style (summary: `video-edit/skills/basic/STYLE.md`). When
you tell Claude a lasting preference ("always bigger captions", "no music on my
videos"), it writes it to `~/.config/video-edit/style.md`, and from then on your
rules win over the house style.

The plan editor is in English. For Serbian, put `{"ui_language": "sr"}` in
`~/.config/video-edit/settings.json`.

## How to use it

Just talk to Claude, in any language. The fastest way: give it the raw
video and the script and say **"apply the istok skill"** - it does the
whole edit and sends you the video, then opens the editor for your changes.
No video yet? Say **"write a script"** with your idea or story, then **"make a storyboard"** for the frames and the shooting plan (or just the storyboard for a script you already have). Or ask
for one step at a time:

- "I recorded the video in one take, cut it by the script" (attach the video and script)
- "Open the editor", "add zoom", "add captions", "put B-roll here"
- "Put the title MODA behind my head"
- "Add music that hits the punchline"
- "Make a card for each part"
- "Make an illustrated story: lemons, a drawn city, a lemon on my palm"
