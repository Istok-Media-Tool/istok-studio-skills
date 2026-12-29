# Text and sound that belong to the graphic

## Sound (free, `scripts/sound.py`)
Little sounds make a small figure real, too many make it a cartoon. 1-3 kinds per scene, quiet (-18 to -26 dB under the voice), on the exact frame: a foot
touches, a thing is put down, a wing lands. Nothing under an important word. Do it after `comp.py`, it writes a new file and does not touch the picture:
`python3 $S/sound.py lesson_3D_v1.mp4 lesson_3D_v2.mp4 tap@70.12 --walk 64.3,66.1,3.7`. Built-in: step, tap, pop, page, rattle, clink. Better ones (a real chirp,
a page of a book, a bell, a laugh): a file from the sound library or the sound tool the user has (ask before it costs money), given the same way: `chirp.wav@70.1:-20`.
Seconds = (scene start frame + frame in the scene) / fps.

## Text (HyperFrames, free)
A label, a number, a year or a speech bubble next to the figure. 1-4 words, big, never over the face, in the user's own caption font and colours when there are any.
Text is made in HyperFrames and laid on top; things that must look real (a sign in the hand, a name on a bag) are modelled in Blender instead.
1. A folder with this `index.html` (the size and length of the scene, transparent, no background):
```html
<!doctype html><html><head><meta charset="utf-8"><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>html,body{margin:0;background:transparent}#root{position:relative;width:1920px;height:1080px;overflow:hidden}
#lab{position:absolute;left:330px;top:560px;font:800 64px Montserrat;color:#fff;text-shadow:0 3px 18px rgba(0,0,0,.45)}#lab span{display:inline-block}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="8" data-width="1920" data-height="1080">
<div id="lab" class="clip" data-start="4.1" data-duration="3" data-track-index="1"><span>GROWS FAST</span></div></div>
<script>window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});
tl.from("#lab span",{y:40,opacity:0,duration:.35,ease:"back.out(1.6)"},4.1).to("#lab span",{opacity:0,duration:.25},6.8);window.__timelines["main"]=tl;</script></body></html>
```
2. `npx hyperframes render <folder> --format png-sequence --fps <fps of the video> -o label/frames`
3. `"text": "label/frames"` in `scene.json`; `comp.py --test` shows it. It moves with the camera like everything else (`"text_fixed": true` = stays on the screen;
use that when there is a punch-in, otherwise the letters are enlarged and get soft, and put the place for each shot into the HTML).
