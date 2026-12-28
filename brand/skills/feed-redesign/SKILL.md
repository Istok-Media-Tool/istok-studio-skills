---
name: feed-redesign
description: Redesign a whole Instagram feed so it looks like one brand, back in time and from now on - reads the brand book from Istok Studio (stops and sends to brand-identity when there is none), pulls the last 30-40 posts, shows what makes the profile look like a mess, proposes 2-3 cover systems on the person's own posts, redraws every cover, makes a Now / New page of the profile, a zip with covers ready to swap (reels can be changed on published posts, images and carousels only from now on) and saves the cover rules into the brand. Use for "redizajniraj moj Instagram", "sredi mi feed", "redizajn feeda", "kakofonija na Instagramu", "profil mi je šaren", "napravi nove covere", "naslovne za reelove", "da mi profil izgleda skladno", "kako bi izgledao moj Instagram u novom brendu", "redesign my Instagram feed", "make my profile look consistent", "new reel covers". For one new post use the brand's templates; for no brand at all use brand-identity first.
---

> `$SKILL` below is the folder of this skill (the base directory shown when the skill loads).

# FEED REDESIGN - one profile, one hand

A profile where ten people each did it their own way gets one system: on what is
already published, as far as Instagram allows, and on everything that comes next.
Talk to the person in their language, in plain words, one question at a time.

You never log in to Instagram, never swap a cover, never archive or delete a post.
You make the pictures; the person puts them up.

## 0. The brand book comes first

`list_brands`, then `get_brand_context` for the brand this profile belongs to (without
a name you get their MAIN brand, which may be another firm).

To start you need: colours, a headline font, the logo, and at least a few rules or
templates. **Something is missing: stop here**, don't guess it from the feed. Say:

> Feed prati brend, a u tvom Brand Booku još nema [šta fali]. Bez toga bih samo napravio još jedan stil više. Prvo to rešimo, pa se vraćamo na feed.

and go to `brand-identity` (a brand that exists: its road for existing brands). A saved
`starter-look` rule counts as a brand book: its look, colour and fonts are the system,
so skip section 3. No connection to Istok Studio: say how to connect it (Setup page,
step "Istok Studio"), or work from a brand book they send (PDF, page or folder).

The brand's rules outrank everything below, including its rules for text and photos.

## 1. Pull the feed

Work in a new folder. All commands: `uv run "$SKILL/scripts/feed.py" ...`; without
arguments it prints how each is used. No `uv`: `pip3 install --user pillow playwright imageio-ffmpeg`, then `python3`.

**Apify connected:** say the price first (`apify/instagram-scraper` charges per post,
about a third of a cent, so 40 posts are around ten cents) and ask if you may go. Then
`resultsType: "posts"`, `resultsLimit: 40`, with a charge limit of 0.5 USD. Save the whole
answer as `posts.json` and run `feed.py start posts.json DIR account`.
Only the person's own profile, or one they work for.

**No Apify:** don't make them install it for one use. They save the covers or send
screenshots of the grid; crop them to one picture per post, newest first, and use
`start --shots`. Links, captions and slides are then missing: ask only for what you need.

Posts of other accounts (collabs) come along. They are marked `keep` and stay as they
are. The person can say "leave this one" for any post: set `"keep": true`.

## 2. Say what makes it a mess

`feed.py sheet DIR before before.jpg` and **look at it**. Then open the covers one by
one. Count, don't judge: how many headline fonts, how many background colours, where
the logo stands and in how many versions, how many covers have no headline at all,
how many are a random frame of a video. Name also what already works and stays.

Show the sheet and three to five of these facts with post numbers. No lecture. Nobody
did it wrong; there was no system.

Write into `items.json`, for every post you will draw, a short `title` (3-6 words, what it
is about, taken from the cover or the caption). The zip needs it.

## 3. Two or three systems, on their own posts

A system is not one template repeated forty times. It is a few things that never
change and a few kinds of covers that take turns.

- **Never changes:** background colours and their order of importance, the headline's
  font, sizes and place, the logo's place and size, the margins.
- **Kinds, 4-6:** for example a person cut out on a plate, a photo with a frame, one big
  word, a list, a question in a bubble, an object on plain colour. Each kind has a
  reason: what it is for.

The brand already has post templates: they ARE the kinds. Take the 4-6 that fit what this
profile publishes most, add only what is missing and say what you added. A template made
for a post becomes a reel cover with the numbers in section 4. A rule for video beats a
template for posts.

Take six of their real posts, different kinds, at least two reels, and draw them in 2-3
systems, all inside the brand book. The systems must differ in more than colour. Each system
has its own folder: put fonts, logo and cut-outs into `DIR/a` first, then `feed.py copy DIR
DIR-b`, draw, and `feed.py compare systems.jpg 03,05,08,09,12,14 DIR DIR-b`. Show it and ask:

> Koji od ova tri ti najviše liči na tvoj profil?

"A bit of this, a bit of that" is an answer: draw that. Don't draw the rest before they choose.

## 4. Draw every cover

`DIR/covers.html`: one `<style>` with the brand's fonts (`@font-face`, real files) and
colours, then one `<section id="n07">` per post. Pictures, fonts and the logo by relative path, from `DIR/a`.
`feed.py draw DIR` draws them all; `feed.py draw DIR 07 12` only those.

**Words.** The headline says the same thing as the old cover or the first line of the
caption, in the same language. Don't write new claims, numbers or prices. A typo on the
old cover: correct it and say so. A small label above the headline is fine when the brand has
one, if it only names the topic; show the list of labels you made up. Two lines, three at most, broken by hand, by meaning.
A post that sold something with a date or price that has passed: draw it without the
date, and list it.

**Pictures.** In this order: the photo or frame from the post itself, a picture from the
brand in Studio, a cut-out of either.

- `feed.py media DIR 07` saves the post's slides and video; `feed.py frames DIR 07` shows the whole
  video as small frames with times, `feed.py frames DIR 07 3.2` saves that one in full size. Sharp, eyes open.
- Words burned into every frame: crop above them, or cut the person out. Never a patch over them.
- `feed.py cutout photo.png a/lara.png`. A person cut off by the edge of the photo must touch that
  same edge of the plate or of the cover, otherwise they float.
- The same person in the same clothes on every cover is a new kind of monotony: change the
  frame, the size and the kind, and use things and places too.

Only when there is no usable photo of a **thing**, offer to make one with FAL, with the
price. Never generate a real person's face or put them where they weren't, and never a
stock lookalike of a customer.

**Sizes, because Instagram cuts.** The profile shows the middle 3:4 of every cover:

| Kind | Size | On the profile you see |
|---|---|---|
| reel | 1080 × 1920 | y 240-1680, so all words between y 300 and 1620 |
| image, carousel | 1080 × 1350 | x 34-1046, so all words between x 80 and 1000 |

The top right corner of what the profile shows has a small icon: no words there.

The same kind stands at the same place **on the profile** in both sizes. From a post to a reel:
x = (x - 34) × 1.067, y = y × 1.067 + 240, every size × 1.067 (x 80, y 92, 88 px become x 49, y 338,
94 px). A kind with no headline on top starts with its first thing at that height.
On a reel the background or the photo runs to all four edges; above y 240 and below y 1680 only what
may be lost: no words, no logo, no visible end of a cut-out.

The script reports `FIX` for missing pictures and fonts, words that are cut, covered, invisible or
under 30 px (`data-small` on an element allows it, for a logo line). It does NOT see a covered face, words
burned into a photo, a bad cut-out or an ugly line break. **Open every cover.**

## 5. Look at the whole

`feed.py sheet DIR after after.jpg`, next to `before.jpg`: three in a row as on the profile, the
rows go on in the next block. A feed is judged small and all at once:

- Would you know it is one brand with the names covered?
- Two of the same kind next to or right above each other? Change the kind, not the order of posts.
- One strong colour in a clump? Spread it. Strong colours are the rarest thing.
- Does any row look empty, or like a price list?
- Read all headlines in a row at this size. Can't read one: bigger, or fewer words.

Then `feed.py page DIR sr` (or `en`, the language of the profile) and open `DIR/page/index.html` for
them: Now / New, every post opens with both versions. Publishing it on a link only if they ask.
Collect changes by number ("12 and 17"), redraw those, make the page again.

## 6. Hand it over, and say what can't be done

`feed.py zip DIR feed.zip sr` when they are happy. Say it plainly, with their numbers:

> **Možeš odmah:** na 16 reelova zameni cover (na telefonu: reel, tri tačke, Edit, Cover, slika iz galerije).
> **Ne može:** na objavljenim slikama i karuselima Instagram ne dozvoljava zamenu prve slike. Te slike su za nove objave. Stare možeš da ostaviš, da ih s vremenom potisnu nove, ili da arhiviraš one koje najviše štrče.

- Start with the reels in the first nine posts: that is what a visitor sees. Do one, look
  at the profile, then the others.
- Never advise deleting. Archiving hides a post and can be undone; don't push even that
  for posts with many likes or saves.
- Posting old things again with a new cover is fine for the few that are still worth it.
- If their app shows no cover option for a reel, that reel stays; menus differ by version.

## 7. From now on

Ask once:

> Da ovo upišem u Brand Book, pa da svaka sledeća objava bude u istom stilu?

After a yes:

- `set_rules`: 3-5 rules, area `posts`, each checkable by looking, with numbers: place and size of the
  headline, which backgrounds and how often, logo, how reel covers are cut. `approved`,
  because they chose it. Read the existing rules first: change the one that is there
  rather than adding one that says the opposite.
- `set_templates`: the kinds, each with a `layout` someone could rebuild without seeing the picture.
- `get_upload_link`: the best cover of each kind, named `template--<id>.jpg`.
- Read it back with `get_brand_context`. Only then say it is saved.

If their Claude blocks one of these: switch the chat from automatic to asking for permission,
and try again. Don't tell them to allow the tool for good.

Finish with the sentence for next week: "Napravi cover za reel o ..., za [brend]".
