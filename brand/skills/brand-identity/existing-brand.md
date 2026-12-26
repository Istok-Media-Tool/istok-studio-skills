# A brand that already exists

For a brand with a logo, packaging, a site, a profile, maybe a PDF brand book.
Your job is not to design. It is to **find the identity that is already there,
show where it falls apart, and agree on one system** with the person. The rest
of SKILL.md is used only for the parts the brand is missing.

Three things you never do here:

- propose a new logo, new colours or a new direction, unless they ask for it;
- call something a mistake before you know it wasn't on purpose;
- fill a hole with your own taste and present it as something you found.

## 1. Ask for what exists

One message, and any one of these is enough to start:

> Pošalji mi šta imaš: link sajta, Instagram, PDF brand book ako postoji, slike pakovanja i radnje, logo fajl. Ne mora sve, dovoljno je i samo jedno.

Then ask who made the identity. A designer's or agency's portfolio page often
says what the brand was **meant** to be, and shows it before daily use changed it.
Look for one yourself too (brand name + "branding", "identity", "case study").

If it is not their brand, or they don't work for it, make only the analysis:
nothing of it goes into Studio as a brand and no files are republished.

## 2. Collect and measure

Read every source with a tool **and** with your eyes. A tool says how much there
is of something; only the eye says what it is for.

| Source | How |
|---|---|
| Site | open 3-4 different pages in the browser, screenshot each, run `$SKILL/scripts/site_look.js` in the page: fonts, sizes, colours, buttons, logo files, by how much of each there is |
| Instagram | the last 30-40 posts, through Apify (`apify/instagram-scraper`, a few cents, say so first), saved as JSON; then `brand_audit.py posts`, `sheet`, `colors`. No Apify: the browser, or 3-4 screenshots of the grid from the person |
| PDF brand book | `brand_audit.py pdf book.pdf DIR`, then **look at every page**: rules often live in pictures, not in the text |
| Packaging, shop, uniform, van | their photos, or posts where these are seen |
| Logo | the vector from the site or the person; count the versions in use |
| Words | the site text, 20 captions, the slogan everywhere it stands |

All `brand_audit.py` commands start with `uv run "$SKILL/scripts/brand_audit.py"`; without
arguments it prints how each is used. Without `uv`: `pip install pillow pymupdf`,
then `python3`.

What tools get wrong, so you don't repeat it to the person:

- **Posts of other accounts** (collabs, tags) come with the profile. Keep them apart
  (`posts` does it when you give the brand's account name) and never count them as the
  brand's own inconsistency. The founder's own account is worth a separate look.
- **Colours of photos are not brand colours.** Take the brand's hex from a flat
  background, the logo file or the CSS. Small differences between screenshots
  of one colour are compression, not two colours.
- **A font in a picture can't be named for certain.** Say "looks like Montserrat"
  and ask for the source file. Certain names come only from the site's CSS or
  from fonts embedded in a PDF. `Type3` in a PDF means the name is hidden.
- A reel's cover is one frame. For captions and graphics in videos, open a few reels.

## 3. Two columns: meant and real

Put what the brand book, the designer or the person says next to what is really
out there, row by row: logo, slogan, colours, fonts, photography, graphics,
voice, packaging, video.

No brand book? The left column is then what is **most repeated and strongest** in
the material, marked as your reading. The most frequent thing is not automatically
the right one: ask which one they are proud of.

**Check the book against itself first.** Books have mistakes too: a rule on one page
that another page forbids, a number in the text that differs from the one in the
picture, a hex written under a swatch that isn't the colour of the swatch, a font in use
that isn't on the list, a misspelt name. List them with page numbers and ask which one
holds. Never pick silently, and never write both into Studio.

Then compare it with the live site and the pack: fonts per job, colours, product names,
slogan. Say what matches too, not only what doesn't.

A brand book may be older than the brand. Where the two differ, don't assume that
the book is right. Ask: "U knjizi je X, a poslednjih godinu dana svuda koristiš Y.
Šta od toga važi?"

## 4. Sort what you found

Every difference goes into exactly one group, with proof (post number and date,
page address, page of the PDF) and with how often it appears:

| Group | Meaning | What happens |
|---|---|---|
| **Core** | the same everywhere, people recognise it | stays, becomes a rule |
| **On purpose** | differs with a reason: a season, a special edition, a sub-brand | stays, gets written down as an allowed exception |
| **Drift** | the same job done in several ways, for no reason | reduced to one |
| **Error** | clearly wrong: placeholder text, a broken page, a stretched logo, text nobody can read | fixed |

**Count by job, not in total.** "You use 30 fonts" helps nobody. "Headlines on posts
appear in five fonts, captions in four, prices in three" says what to decide.
The same goes for colours, logos and slogans.

Go through this list, because these are the usual ones:

- fonts per job: headline, copy, captions, price, sticker;
- versions of the logo: with and without the symbol, colours, on a photo, proportions;
- slogans: how many, and where each one stands;
- colours: the same colour in several hexes; site and profile that look like two brands;
- photographs: light, background, distance, filters; phone next to studio;
- graphics and Canva templates that came from outside the brand;
- voice: formal and informal "you", emoji, two languages, mixed dialects (ekavica and ijekavica), the brand speaking as "I" and as "we". Their posts are the sample for the voice steps in section 7 of SKILL.md, but ask who wrote them: an agency's tone is not theirs until they say so;
- names: the same product written in several ways; opening hours, prices, addresses that differ between site and profile;
- captions in videos: each video in its own style;
- readability: contrast below 4.5 for small text (`brand_tools.py contrast`), text too small for a phone.

If nothing serious is off, say so. A brand may be consistent, and an invented
problem costs you their trust.

## 5. Show it

One local page, short, so the person sees the problem instead of reading about it:

1. **What is strong and stays** (always first, 3-5 things).
2. All their posts on one sheet, small, as a visitor sees the profile.
3. For each job, **their own examples side by side**: all headlines in one row, all
   logos in one row, all yellows in one row.
4. At most 5-7 differences, ordered by how much a customer sees them. The rest in
   one list at the bottom.

Plain words, no blame. Somebody made each of those posts with the best intentions,
and often it is the person you are talking to.

## 6. Decide together

One question at a time, biggest first, each with your recommendation and a reason:

> Naslove na objavama sada imaš u pet fontova. Predlažem da ostane ovaj sa table na radnji, jer ga ljudi već znaju. Da li da ga uzmemo za sve naslove, ili je neki od ostalih tu s razlogom?

When you choose what stays, this order usually wins: what is on expensive and
lasting things (sign, packaging, uniform), then what customers recognise, then
what is easy to read on a phone, then taste.

Fewer is the goal, not one: usually one font for headlines, one for the rest; two or
three main colours and a small set for seasons or flavours; one slogan; one main logo and
one small version. Leave the person room: write what is **fixed**, what is **free**, and
what is **never** done.

Show every decision as **before / after on their own posts**: take 3-4 real posts and
set them again in the agreed system, same photo, same text. If "after" isn't clearly
better or loses the brand's charm, the rule is wrong, not the post.

## 7. Write it into Studio

As in step 9 of SKILL.md, with these differences:

- What stands in their official brand book **and** they confirmed still holds, or what
  they decided in this talk: `approved`. What you read out of posts and the site: `proposed`.
- Each rule comes from a real decision, with "do" and "don't" from their material.
- Allowed exceptions are rules too ("Christmas may use red, the logo stays black").
- What was dropped goes to `notes` as "prethodni identitet", with the reason, so it doesn't come back.
- Upload their real logo, fonts, packaging and best photos. A licensed font: ask if they may use it, don't take the file from a site.
- Post templates come from **their best existing posts**, cleaned up, before you invent a new one.
- For every chapter that has nothing real behind it, say it is missing and offer to build it with SKILL.md.

A PDF book is not copied page by page. Rules that can be checked go in as rules with
numbers; history and philosophy become two sentences in the core. At the end list what
the PDF says that you left out, and why.

## 8. The clean-up list

A system on a page changes nothing by itself. End with a short list in this order:

1. **today, free**: profile picture, bio, slogan, pinned posts, covers of highlights, wrong text on the site;
2. **from the next post on**: templates, captions, photographs;
3. **when it runs out**: packaging, bags, flyers. Never tell anyone to throw away printed stock;
4. **only if they decide so**: signs, vehicles, uniforms.

Old posts stay as they are. Offer to run the same check again in three months:
the numbers from step 4 show whether the profile came together.
