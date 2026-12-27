---
name: starter-look
description: A post for somebody who has no brand identity and doesn't want to make one - their own post drawn in three ready, designed looks to choose from, three more as many times as they like, and the chosen look remembered in Istok Studio so every next post, video and site looks like the same firm. Use whenever a post, story picture or graphic is asked for and there is no brand, or the person says "ne treba mi identitet", "samo mi napravi objavu", "daj mi objavu", "nemam brend", "nemam boje ni font", "svejedno mi je kako izgleda", "just make me a post", "I don't have a brand", and when a brand in the Studio has a saved starter look ("starter-look" rule) and needs the next post. For a real identity use brand-identity.
---

> `$SKILL` below is the folder of this skill (the base directory shown when the skill loads).

# STARTER LOOK - pick a post, not an identity

The person wants a post now. They choose between three finished posts, never between
fonts and colours, and never hear the words "identity", "typography" or "layout".
Talk in their language, short.

**First `list_brands`.** Without a name `get_brand_context` returns the member's MAIN
brand, which may be another firm. Read the context only of the firm this post is for;
not on the list means it has no brand yet. **It has a saved look** (the rule
`starter-look`): no choosing and no questions about
the brand, also when the Studio's answer says STOP: go straight to "The next post".

## 1. What you need

At most two questions, in one message, only what you don't know: the firm's name and
what it sells; what this post is about. Ask for a photo in the same message, but
don't wait for one if they have none.

Never invent a price, a discount, a date, an address or a fact. Leave a visible
[placeholder] and say which ones. "Tomorrow" and "today" stay as they said it, but tell
them which day the post has to go out.

## 2. The words

One thought, said the way a person says it, from something real: a detail in the
photo, a fact from their work. No "elevate", no empty praise, no "we are proud".
Two tests: put a competitor's name on it, put another occasion in it. If it still
works, write another. The same words go into all three looks, so they choose the look.

Write `post.json` (the fields are at the top of `$SKILL/scripts/looks.py`):

- `headline`: 1-3 lines, broken by meaning; no short word left alone at a line's end.
- `headline_tall`: the same words in 3-5 short lines.
- `sub`: 1-2 lines, what it is and when or where.
- `offer`: only for a sale, short: "-20%", "2 za 1"; the amount unknown: "[popust]".
- `photo`: their own, untouched. **Look at it first.** A face or the product in the
  top third: `"text": "bottom"`, and `photo_pos_wide` so it stays in the wide crops
  too. The small text covers the product at the bottom: shorten `sub`. `focus`:
  the one detail the headline talks about, for the marker's circle; guess it from the
  photo, draw, correct.

## 3. Three looks

```bash
python3 "$SKILL/scripts/looks.py" post.json --round 1 --out looks
```

The colour comes from the photo and is the same in all three. Look whether it is the
colour of the PRODUCT, not of the table or the wall; if not, take one of the others the
script prints, or your own with `--color "#RRGGBB"`.
No photo: always give a deep, full colour that fits what they sell.

**Open every picture before you show it.** Nothing over a face or the product, every
letter readable, no "FIX" in the output (the script sees text over text and over the
edge, it does NOT see a covered product). Correct post.json and draw again. Then show
the overview and say, for example:

> Evo tvoje objave u tri izgleda: 1 je mirna, 2 je glasna, 3 je pisana rukom.
> Koja ti se sviđa? Ako nijedna, napraviću još tri.

`--list` prints a short description of every look. "I don't care": take 1 and go on.

## 4. None of them: three more, until one is right

- **Next:** `--round 2`, then `--round 3`. With each new three ask one light question
  they may skip: "Je l' ti neka bar bliža?"
- **After round 3** the ready looks are used up; from here mix them:
  `--look card+shout,poster+slab,strips+book` = the layout of the first, the letters of
  the second. First ask for ONE thing: what bothers them, or a post by somebody else
  that they like. Too loud: card, print, reel with book or inter. Too plain: poster,
  labels, sport. Wrong colour: the same look with another `--color`. They liked
  something in an earlier one: keep that half.
- The numbers run on (1-3, 4-6, 7-9; for mixes `--first 10`), so "the second one from
  before" stays clear.
- Never show a combination twice, and never three that look alike. If it is the words
  they don't like, change the words, not the look.
- Go on as long as they want. Don't push them to settle and don't offer an identity
  as the way out.

## 5. "Should I remember this one?"

When they choose, give them the finished picture, then ask exactly one thing:

> Hoćeš da zapamtim ovo kao tvoj stalni izgled? Onda će ti sve sledeće objave biti u
> istom stilu.

They already said "remember it": don't ask, save.

**No:** the look is only for this post. Next time they choose again.

**Yes:** save it in Istok Studio:

1. `list_brands`. The firm is already there: use that one, and don't touch a colour or
   font that is already set. Otherwise `create_brand` (their name, own, `has_face`
   false unless they are in the pictures). Its answer suggests asking about the brand
   part by part: don't, they said no to that.
2. `update_brand`: `about` = what the firm is, only what they said ("a bakery"), not the
   product of this one post.
3. `set_fonts_colors`: the colour with the role "main", #141414 "text", #FFFFFF
   "background"; the fonts of the look, by the names in `FONTS` in looks.py.
   Video captions: for Rubik, Bitter or Source Serif 4 also `set_subtitle_style` (that
   font, 600, #FFFFFF on #141414, bottom). The other letters are hard to read that
   small: leave the captions as they are.
4. `set_rules`: one rule, id `starter-look`, area `always`, status `approved`:
   "Starter look chosen by the owner: look=marker, color=#C0282D. Draw every post with
   the starter-look skill in exactly this look and colour; only the photo and the
   words change. Videos and sites take the same colour and fonts. The owner doesn't
   want an identity now: don't warn and don't ask for one."
5. Read it back with `get_brand_context`. Only then say it is remembered.

No connection to the Studio: write the same into `~/.config/istok-studio/BRAND.md`
(name, what they sell, that rule, the fonts) and say it is remembered on this computer.

## The next post

Write the words and `post.json` as in 1 and 2. Something is missing (a price, a time):
draw it with a [placeholder] and ask for it under the picture.

```bash
python3 "$SKILL/scripts/looks.py" post.json --look marker --color "#C0282D" --out .
```

The look and the colour are the saved ones, **also when the new photo has other
colours**. No photo: the same command without the `photo` field. Never offer three again on your own. One post, checked with your own eyes, done.

"I want another colour" or "another look": change it, and save it over the old rule
and fonts, because they meant from now on. When they make a real identity later
(brand-identity), it replaces this: remove the rule `starter-look`.

## At the end

After they choose, or under a next post; not with the three looks: **What I guessed**, one line each: the colour, anything in the text they didn't say,
and every [placeholder] still to fill.
