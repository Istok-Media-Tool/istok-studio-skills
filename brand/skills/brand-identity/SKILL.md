---
name: brand-identity
description: Build a brand's visual identity and write it into Istok Studio as an AI-ready brand book (Brand Context) - one idea, 2-3 authentic graphic directions, logo, colours, type, illustration, photography, motion, outdoor and real-world ideas (van, shop, street, event), 6-10 post templates an AI can rebuild, rules, voice. Also takes a DEVELOPED brand - reads the identity from an Instagram, site or PDF brand book, finds inconsistencies and agrees on one system - and does rebrands with before / after. Use for "napravi vizuelni identitet", "napravi brend identitet", "napravi brand book", "smisli izgled brenda", "boje i fontovi za brend", "napravi šablone objava", "rebrending", "već imam brend", "pokupi identitet sa sajta", "evo moj brand book", "proveri da li je brend konzistentan", "smisli outdoor", "ideje za bilbord", "brendiranje prostora", "brendiranje događaja", "make a brand identity", "brand guidelines", "brand audit", "post templates", "outdoor ideas". Runs AFTER brand-name when there is no name yet.
---

> `$SKILL` below is the folder of this skill (the base directory shown when the skill loads).

# BRAND IDENTITY - a brand book that an AI can work from

Talk to the person in their language (often Serbian), in plain words, one
question at a time. Prompts and notes for yourself are in English.

## One brand book, one language

**Never mix languages in a brand book.** Whoever opens it reads it from top to bottom
in one language: titles, rules, notes under pictures, names of templates and colours,
chapters, everything. This goes for the page in Studio and for any local page or PDF.

- Studio keeps each language separately, and a missing one is filled with the other,
  with Studio's own headings and buttons around it. That is how a mixed page happens.
- **You talk to the person in Serbian**: write every text twice, a complete `sr` and a
  complete `en`, as `{"sr": "...", "en": "..."}`, in every tool, even though the tools'
  descriptions mention only `en`. The Serbian page is then all Serbian, the English
  one all English. **You talk in English**: write only `en`.
- List tools (`set_templates`, `set_identity`, `set_rules`, `set_showcase`) replace the
  whole part: send both languages every time, or one of them is lost.
- Colour roles, prices and links have one text for both pages. Use only the roles the page
  translates (`background`, `text`, `accent`, `surface`, `text_muted`, `line`) and leave
  the role out for other colours; name them in `look` and in the note of the templates.
- `words_use` and `never` are cut at every comma: short phrases, one per line, no notes.
- What stays as it is: names, slogans, real quotes, words of a language the brand
  teaches, and the sample text of a post, which is in the language of the brand's posts.
- Translate so it reads as if it was written in that language, not word for word.

## What you are making

Not a PDF that is opened once. The result is the brand's page in Istok Studio
(**Brand Context**): a person looks at it and understands the brand, and an AI
reads it and makes a post that looks right. So every part has two halves:

- **a finished example** (a picture people judge in one second), and
- **the rule in numbers** (px, hex, font and weight, what is behind what).

An example without numbers can't be repeated. A number without an example can't
be judged. A part that has only one half is not finished.

**You propose, the person chooses.** Everything you made up is `proposed` until
they say yes in the chat; what they said themselves is `approved`. Never
invent facts: customers' sentences, prices, numbers, awards, dates, health
claims. Where a template needs one, write that the real one goes there.

**Save as you go.** Ask them to open the brand's page next to the chat, and
write each part into Studio as soon as it is settled, so they watch it grow and
nothing is lost if the talk stops. Next time, skip what is already there.

## 0. Read first

1. `list_brands`, then `get_brand_context` and `get_brand` from the
   `istok-studio` connector. No connector: say how to connect it, and work
   in a local folder until then.
2. Look at what the person has: site, Instagram, packaging, photos. Look with
   your eyes, at screenshots.
3. No name yet: run `brand-name` first. The logo and the idea need it.
   **No real stories yet** (Studio's `stories` is empty, or there is only a site full of general
   sentences): before any question of your own, start the skill `interview` with the Skill tool,
   then come back here. A site is not a story; what it leaves out is what you need. Skip it only
   when they say they don't want to be asked.
4. Find out the kind of brand, because it decides which photos you ask for:

| Kind | Photos |
|---|---|
| Personal | their face, whole figure, the place they film in, what they wear |
| Product | the product from several sides, the pack, where and how it is used |
| Person behind a product | all of that, and the person working with the product |

Then decide which of the three roads this is. If you can't tell, look first and ask after:

| They have | Road |
|---|---|
| a name and an idea, little else | **New look**, below |
| a working brand: logo, packaging, profile, maybe a PDF book | **read `$SKILL/existing-brand.md` now and follow it**; steps 1-8 here only for what is missing |
| a look they want to be rid of | **Existing look they don't like**, below; collect and measure as in `existing-brand.md`, steps 1-4 |

A pasted link to a site or a profile, or an uploaded brand book, means the second road
until they say otherwise.

**New look.** Open with exactly this question:

> Imaš li već neku ideju kako brend treba da izgleda, ili bar šta sigurno ne želiš? Ako nemaš, ja predlažem, a ti biraš.

An idea is saved and gets an honest opinion: what works, what is risky. It
stays one of the directions; at least one of yours always stands next to it.
Several ideas: say what is good and what is risky in each, and which fits best.
Come back to the idea once you know the customer: "At the start you said X. Now
that I know who buys, I think ...". Never just "great idea".

**Existing look they don't like.** Look first, then ask:

> Pogledao sam kako brend sada izgleda. Šta ti se tu ne sviđa, a šta bi da ostane?

Say what people already recognise and must stay, what works against the
customer, and whether it needs a refresh or a full rebrand. They decide. Show
every proposal as before / after. Keep the old identity in `notes` as
"prethodni identitet".

## 1. The core

What the `interview` skill saved is your material: the one idea below nearly always comes out of
a real event, a refusal or a habit. What is already saved is not asked again.

Ask only what is missing: what it sells and for how much, what makes it
different, where people meet the brand most (shelf, feed, street), 2-3
competitors. A general answer ("we are quality") gets a request for one real case.

**Customers, 1-3 groups**: who they are, what bothers them, what they want, what
stops them from buying, and the words they use for it. People answer "who is
your ideal customer" badly, but they easily send a screenshot of a message,
comments, reviews, a voice note or old posts. Ask for that material first and
read the customer, their words and the real stories out of it.

**How they talk.** Ask for one sample of the person's own words, as its own
question, before you write any copy for the brand:

> Pošalji mi nešto što si već napisao ili rekao: poruku kupcu, objavu, video. Ako nemaš ništa, ispričaj mi kao prijatelju kako je sve počelo. Slobodno izdiktiraj, ne ulepšavaj.

Never ask "what is your tone of voice": nearly everyone answers "professional but
friendly", and every brand ends up the same. What the sample is for: section 7.

Then find **the one idea**: a picture, a custom, an object or a movement that
belongs to this brand and that a competitor could not put on their page. Good
sources: where the thing comes from, what it does in the hand, a local story,
the sound of the name.

Test it on three questions before showing it:

- Can it be drawn without words?
- Does it give the brand its own words? (weather, for a brand about rain: "danas pada grmljavina")
- Does it give at least five different pictures, not one?

If not, look further. Everything below grows out of this idea: the shape of the
letters, the symbol, the characters, the names of colours, the regular series.

## 2. Inspiration

Three sources: pictures the person uploads, their Pinterest board or one pin
(through Apify, a few cents; without it, through the browser), or your own
search with words from the core and the customers. Put the pictures on one local
page where a click means like and a second click means no, then ask **why** for the
strongest few: colour, letters, light, or nerve. Say it back in one sentence.

A reference shows the direction. Never copy its logo, characters, layout or
sentences. A private document someone was shown (another company's brand book)
may teach you structure; never publish it, quote it or name its owner.

## 3. Two or three directions

Offer the 2-3 that fit out of the techniques below (or another real one), one
sentence each on why, and **show them on this brand's own things**: the same
post in each direction, side by side, with the real name.

| Direction | What makes it real |
|---|---|
| Cut paper and gouache | uneven hand-cut edges, flat colour, no outlines |
| Studio colour | one seamless colour, hard flash, one odd prop |
| Print shop | halftone, two inks, slightly off register |
| Scrapbook | torn photos, tape, real handwriting |
| Watercolour | paper grain, pigment that pools at the edge |
| Zagreb school cartoon | wobbly line, limited animation, a lot of empty space |

**Out, because everyone gets them from an AI**: purple-blue gradients, glossy 3D
blobs, smooth corporate characters, glass cards, glow, cream paper with an old
serif and a gold line, a stock photo with a colour over it.

The chosen direction is also the style of the graphics inside the videos.

## 4. The system

Build in this order; each step uses the one before. Show after every group, not
only at the end.

1. **Logo.** Draw it as vector paths (SVG, letters as outlines, `viewBox`, one
   colour), never with an image model. Hide one thing in it that people like to
   find. The first logo file is the one the page recolours, so upload that SVG
   first. A personal brand may have only the name set in a font. Show it in use
   (light, dark, on a photo, small), with its clear space and smallest width, and
   show 4-6 ways it must **not** be used (stretched, recoloured, shadow, outline,
   rotated, on a busy picture, retyped in another font).
2. **Symbol and seal** for small places: avatar, icon, lid, sticker. Check the
   symbol at 32 px.
3. **Colour in pairs.** Each pair is background + letters, one pair per picture.
   Two neutral colours for long texts. Then the ratio (60 background, 30
   picture, 10 letters). Run `python3 "$SKILL/scripts/brand_tools.py" contrast <hex> <hex>`:
   4.5 or more for small text, 3 for large. A pair that passes only for large
   letters is allowed; write down which colour small text gets there.
4. **Type.** One font with character for headlines, one calm font for the rest,
   both with the letters of the brand's languages (č ć š ž đ). Contrast comes
   from size and weight: thin and huge next to a heavy logo, or the reverse.
   Fixed sizes in px on a post 1080 wide, always the same: headline, number,
   copy, small (30 or more).
   **Contrast** has few tricks; pick the 2-3 this brand uses and show each on a
   post: a huge word next to a tiny one, thin next to heavy, italic serif next to a
   plain sans, one thing in the accent colour and the rest neutral, one thing
   alone in a lot of empty space.
5. **Illustration world**, if the direction has one: 3-5 characters who each
   have a job (one explains, one brings news, one tells the forecast), and one
   pattern. Fix the style in one ready prompt.
6. **Photography**: light, background, what people do, where the empty space
   for text is. One ready prompt.
7. **Motion**: how the logo arrives and leaves, in seconds, and its one sound.
8. **Icons**: one stroke, one patch of colour, the 6-10 this brand needs.
9. **In the world**: 4-6 ideas for places and objects that only this brand could
   have (Dodola, a brand about rain: "the umbrella is our billboard"), at least two
   of them cheap enough to do this week. **Read `$SKILL/in-the-world.md` now and
   follow it**: moments first, then objects, twelve ideas, then the tests. Show the
   ideas as sentences before making pictures. Never a wall of mockups with a logo.
   Print files (billboard, label, flyer) only when the brand really needs them.

### Making pictures

- The picture is made by an image model (FAL). **Letters and logo are not**:
  they are set in HTML over the picture, in the brand's font, with the SVG.
  When a logo has to lie on a real object (van, bag, box), give the model the
  logo as a reference image and compare every letter with the original after.
- Say the cost before a round of pictures and generate in parallel.
- Give the brand's flat colour as an exact hex, check it with an eyedropper,
  and correct the background when it is off.
- For a personal brand, the photos are of the person who uploaded them, in
  their space, with their permission.

## 5. Videos

The way videos are cut is the same for every brand: the way the Istok skills do
it. Don't offer editing styles. What the brand decides is how they **look**:

- **the picture**: warm and filmic, clean and bright, or high contrast; daylight or lamps;
- **the place**, and what is always in the shot;
- **clothes and props**, in the brand's colours or neutral;
- **who is in it**: the face of the brand, or only hands and the product;
- **graphics**, in the direction chosen in step 3.

Show 2-3 looks on **their own photo** of the place or the face, side by side. "Warm,
filmic" means nothing to people; their own kitchen in three versions does.

Write 4-6 filming rules, each with a picture: what is in the hands, how the
video starts, how often the picture changes, how it ends. For a brand that already
films, take them from its best videos, not from your head.

Then make **3-4 frames of future videos** (9:16), with a caption and a graphic in
place. By default every frame is **this person in the place where they film**, made
from the photos they uploaded; other people only when the scene needs them.
A brand without a face: hands, the product and the place. No photo of the place
yet: ask for it, don't invent a studio. Save them as a chapter.

## 6. Post templates

6-10 kinds of posts this brand will really publish. Cover the three levels, so
there is a template for every kind of message:

- **minimal**: one sentence, no picture;
- **balanced**: picture and headline (new thing, mood, story, offer, a customer's words);
- **informational**: steps or facts, usually a carousel;
- plus a cover for a reel and **one regular series** nobody else could have.

For each: `id`, name, format, when to use it, **layout**, and what the person
must bring. The page puts two buttons next to it, Claude and ChatGPT, which
open a chat with a prompt for exactly that post, built from this layout and the
brand's rules.

**The layout is the prompt.** Test: could someone who has never seen the
picture rebuild it from the text? It has to say where each thing stands (px from
the edge), its size, font, weight and colour, what is in front of what, how many
words fit, and what stays empty. 350-900 characters, no adjectives. People
forget these, so check them: the size for a **longer** word than the one in the
example, line height, the exact shape and height of any curved edge, wording
that changes with the product, and which colour name is which hex.

Finish each example: HTML at the exact size, real text, then
`python3 "$SKILL/scripts/brand_tools.py" shot page.html out.png 1080 1350`.
Name the files `template--<id>.jpg` and `book--<name>.jpg`.

### On-screen text

- Break lines by hand, by meaning. No short word left alone at the end of a line.
- 9:16: everything important between y 260 and 1330 and x 150 and 930.
- Text only on a calm, one-colour area.
- Captions: no coloured letters, no ALL CAPS, no thick outline, no strong shadow.

## 7. Rules and voice

8-12 rules, each one sentence that can be checked by looking, with one do and
one don't example. "Be modern" is not a rule. "One pair of colours in one
picture" is. Always cover text over a picture and captions.

**The voice comes from the person, never from you.** There is no default tone: not
playful, not "warm and friendly". A serious person gets a serious brand. Talk to
them the way they write to you: the questions here use "ti", switch to "vi" if they do.

1. **Listen to the sample** from section 1. Note only what is there, each with a
   quote: do they joke, how long are the sentences, "ti" or "vi", "ja" or "mi",
   which words come back, plain or trade words, how they praise their own thing.
   Short messages typed to you are a hint, not a sample. A text an agency or an AI
   wrote is not their voice: ask who wrote it if it sounds like that.
2. **Write the same post three ways**, about their real product, same facts, same
   length: one closest to how they already talk, one more serious, one looser. Use
   another real fact than the one in the sample, or they only recognise their own
   message. Already very serious: the next step up is official and impersonal.
   Mix the order, don't say which is which and don't recommend one yet. Ask:

   > Koju bi objavio pod svojim imenom, a koju nikad?

   The "never" says as much as the choice. "A bit of the first, a bit of the third":
   write that one version and ask again.
3. **Say it back in one sentence they can deny**: "Ozbiljan si, kratak, ne šališ se
   i obraćaš se sa vi. Je l' to ti?" Correct it until they say yes.

No sample and they don't want to give one: still write the three, spread wide
apart, and let them choose. Nobody has chosen yet: leave `voice` empty, save your guess
only as a `proposed` rule, and say that the tone is still a guess.

**A personal brand sounds like the person. A company doesn't have to**: a serious
owner may sell toys. For a company, put the customers' own words next to the
owner's sample, ask who is speaking (the owner, the team, the brand), and make the
three versions from both.

After the yes, save: `voice` as plain facts (sentence length, ti / vi, ja / mi, humour yes
or no), and one `approved` voice rule whose "do" is a sentence from the version they
chose and whose "don't" is one from the version they would never publish. Then show them
the words the brand uses and the words it never uses, 3-6 of each, and save the
ones they confirm. Two languages: check the tone in
each one; ti / vi doesn't carry over to English.

## 8. Look at it

Open every picture at full size, then all templates together, small, like a
profile grid. Fix before showing:

- diacritics cut off, text outside the safe area, text touching the subject;
- a logo that differs from the SVG; letters an image model drew;
- two templates that look the same; a picture that would suit any brand;
- an idea in the world that still works with a competitor's logo on it;
- small text under 30 px or under contrast 4.5.

Then the hard test: give one template's prompt from the page to a helper agent
with no other context, for **another** product than the one in the example, and
ask it what it had to guess. If the post comes back wrong, the layout text is wrong.
Fix the text, not the post.

Last, the proof that the page works: using only what is in the brand, write one
reel idea, its first two sentences and one post. If they could belong to any brand
in the field, say exactly what is missing ("this is general because I have no real
customer story") and ask for that one thing.

## 9. Write it into Studio

| What | Tool |
|---|---|
| idea, look, voice, words, languages | `update_brand` (language: see "One brand book, one language") |
| colours and fonts; captions | `set_fonts_colors`, `set_subtitle_style` |
| customers' words, real stories, filming space, look of videos and graphics | `update_brand` (`customer_voice`, `stories`, `space`, `visual_style`) |
| logo with its use and mistakes, sizes, icons, filming rules | `set_identity` |
| templates and chapters (symbol, ratio, contrast, illustration, photography, frames of future videos, motion, applications) | `set_templates` |
| rules with examples | `set_rules` |
| products, customers, competitors | `add_product`, `set_showcase`, `add_link` |
| logo SVG, font files, photos of the face, place and product | `get_upload_link`, part logo / font / face / space / product |
| all pictures at once | one `get_upload_link`, part visuals, no tag: the file names carry it |

A variable font file has `[wght]` in its name. Write colours one per line,
`#HEX role`, with `background`, `text` and `accent` first.

Before you say it is done, read the page the person will open: one sentence in the other
language, or a small EN / SR mark next to a text, means that text is missing. Write it.

At the end call `get_brand_context` and read it as a stranger would. Then give
the person the link to the page and ask which proposals they approve. What they
approve becomes `approved`, the rest stays `proposed`. Inspiration pictures belong
to other people: they never go into posts or onto the brand's page.

**Then go back to what they came for.** If the brand was made because of something else
(a landing page, posts, a reel), say in one sentence that the brand is ready and start
that job yourself. If not, propose the next step from `get_studio_guide`.
