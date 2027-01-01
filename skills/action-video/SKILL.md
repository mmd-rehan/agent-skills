---
name: action-video
description: Guided, step-by-step making of an action video, from idea and 3D draft to character sheets, clips from any AI video model and the finished film. Use for /action-video or any request to make or continue one.
---

# Action video

Take the person from an idea to a finished action film, one step at a time. The method: plan camera and movement in a free, rough 3D draft; measure a style they like as numbers; make reference pictures ("sheets") of every character, object and place; turn the draft into a precise, timed text prompt; let the video model the person chooses draw the real film; keep the good takes and join them.

The rule behind every step: a vague request gets the average of everything the model has seen. "Cinematic" could mean a wedding video or a zombie series. Numbers, timings and prepared references get what the person has in mind.

## How to run this

- **One step at a time.** Say which step this is ("Step 4 of 10: the 3D draft"), do your part, show the result, ask for what you need, then **stop and wait**. Never answer your own question or invent files that have not arrived.
- **Ask short, plain questions**, at most three at once, each with a recommended choice. Use the question or decision-card tool if there is one, otherwise numbered options. The person may not be a developer: do the technical work yourself and explain terms in a few words.
- **When you need files**, create the folder first, give its full path, say exactly what to put there, and ask them to say "done". Then list the folder and confirm what you found. If it is empty or a file won't open, say so and wait again.
- **Everything in numbers.** Save every decision as a number with a unit: seconds, metres, metres per second, lens mm, degrees, % of the frame, hex colours, counts. This covers style, draft, sheets, prompt, model limits and prices, not only the style file. When the person says "slow", "big" or "dark", offer a number, get a yes and write that down. Mark each value **measured**, **estimated** or **chosen**. Only things that can't be a number, such as a mood or a spoken line, stay as words, and those still get a start and end second.
- **Skipping is allowed.** If they already have a style, characters or clips, use those and move on. "Go back to step N" works too.
- **Money.** Anything that uses credits (pictures too) needs a clear yes for that batch, after you show the number of items, the price of each, the total and the balance. A yes covers that batch only. If you can't find the price, say so instead of guessing. Never buy a plan or start a trial for them.
- **Their computer.** The final film is never rendered there. The rough draft is light; if you have a cloud workspace, make it there anyway. Otherwise run one capture at a time.
- **Follow standing rules** in project memory, CLAUDE.md or project instructions (saving, sound, approvals). They win over this file.
- **Save everything to their disk**, not only to the chat or a cloud folder. If the disk can't be reached, name the files still missing from it.

### Folders and progress

Work in the folder the person names; otherwise the current project folder. Create:

```
action-videos/
  reference-bank/          shared by every film (step 2)
  <film-name>/
    progress.md            where we are; read this first
    style-clips/           the person puts clips here
    style.md               the look, in numbers (the video calls it estilo.md)
    model.md               the chosen video model's limits and prices, in numbers
    draft/                 3D draft and draft.mp4 (never uploaded)
    sheets/                characters, props, places
    test-images/           checks only (never uploaded)
    prompts/               one file per part
    takes/                 every generated clip
    final/                 the finished film
```

After every step, update `progress.md`: current step, decisions with the date, files made, prices paid, time spent, and what you are waiting for. A new connector sometimes needs a new chat, and people leave for days, so this file must be enough to continue from.

**On every start**, look for `progress.md` files. If one is unfinished, ask: continue "<film>" at step N, or start a new film? Otherwise begin at step 1.

## Step 1: The idea

Show the ten steps in one short list, then ask:

1. **What happens?** One or two sentences: who, where, what they want, how it ends. If they have no idea yet, offer three.
2. **How long, and what shape?** Suggest one 30-second scene, 16:9 for YouTube or 9:16 for Shorts. Longer films are made in parts, as long as the chosen model allows.
3. **Do you already have characters, pictures, clips or a script?** If yes, ask for them in `sheets/` or `style-clips/`.

Wait. Then write a story of 3 to 5 lines with a reason behind the action, such as "it breaks everything in its way because its baby is trapped behind the wall". Intent gives better acting than a list of hits. Ask for changes or an OK.

Characters must be original: video models refuse famous ones, and copies cause rights trouble. For real people's faces or voices, ask whether they have permission.

**Set up the tools** while they think. Say what you will install and get an OK first if it is their own computer. Needed: Node.js, FFmpeg, Three.js (free 3D in the browser) and Chrome for saving frames.

```bash
node -v; ffmpeg -version | head -1
cd "<film>/draft" && npm init -y && npm i three puppeteer-core
```

If FFmpeg is missing: `brew install ffmpeg` on a Mac, `winget install ffmpeg` on Windows, `apt install ffmpeg` on Linux. If Chrome is missing, `npx @puppeteer/browsers install chrome`. Then save the two files from **Appendix A**, make a one-second test MP4 and check that it opens before saying setup works.

## Step 2: The style

Read `reference-bank/` first and ask **"Which style do you want?"**, listing the styles in it plus:

- **Copy the look of clips you like** (recommended the first time)
- **Describe it in words**, for example 90s film, dark Tokyo, anime. Ask two or three narrowing questions: time of day, colours, calm or shaky camera, fast or slow cuts.

**If they choose clips:** create `style-clips/`, give the full path and say: "Put about three short clips (10 to 30 seconds each) of a style you like in this folder. A screen recording is fine. Say done when they are there." **Wait.** The clips stay on their computer and are only measured. Take the look, never the characters, logos or story.

Extract frames and measure, for every clip:

```bash
ffprobe -v error -show_entries stream=width,height,r_frame_rate:format=duration -of default=nw=1 clip.mp4
# cut times: the gaps between them are the shot lengths
ffmpeg -i clip.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep -o 'pts_time:[0-9.]*'
# contact sheets, 2 frames a second
ffmpeg -i clip.mp4 -vf "fps=2,scale=480:-2,tile=4x4" sheet_%02d.jpg
# brightness (YAVG), darkest and brightest 10% (YLOW, YHIGH), colour strength (SATAVG)
ffmpeg -i clip.mp4 -vf "fps=2,signalstats,metadata=print:file=-" -f null - 2>/dev/null | grep -E 'YAVG|YLOW|YHIGH|SATAVG'
# main colours as hex, with their share of the picture
ffmpeg -loglevel error -i clip.mp4 -vf "fps=1,scale=64:-2" -pix_fmt rgb24 -f rawvideo - | python3 -c "
import sys,collections
d=sys.stdin.buffer.read();c=collections.defaultdict(lambda:[0,0,0,0])
for i in range(0,len(d)-2,3):
    p=d[i:i+3];k=c[tuple(v//48 for v in p)];k[0]+=1
    for j in range(3):k[j+1]+=p[j]
for n,*q in sorted(c.values(),reverse=True)[:6]:print('#%02X%02X%02X'%tuple(v//n for v in q),round(300*n/len(d)),'%')"
# loudness (I = average LUFS), if the clip has sound
ffmpeg -i clip.mp4 -af ebur128 -f null - 2>&1 | tail -12
```

Look at the contact sheets, and at frames from the start and end of individual shots to judge movement. If cut detection misses cuts or counts flashes, correct it by eye. Write `style.md`, all in numbers, marking each value **measured** or **estimated**:

| Section | What to record |
|---|---|
| Colours | 5 or 6 main colours as hex with rough share of the frame; shadow and highlight tint; saturation |
| Light | direction and height of the main light, contrast, average brightness, haze or grain |
| Camera | lens in mm, height in metres, movement in metres per second or "subject grows 30% in 3 s", amount of shake |
| Pace | average, shortest and longest shot; cuts per 30 s; where it slows down |
| Framing | subject height as % of frame, position left/centre/right, headroom |
| Sound | which effects, music or none, loud and quiet moments |
| Common patterns | what all the clips share, then 5 rules to follow |

Every row needs numbers, for each clip and then the average of all clips. No row may hold only words like "warm" or "fast". Write it like this (invented example values):

```
Colours    #1B2A38 45%, #C8742E 20%, #8A8F94 25%, #F2D9A6 10% | average saturation 38 of 181   measured
Light      main light from left, 15 degrees high | average brightness 92 of 255, dark 24, bright 188   measured, angle estimated
Camera     24 to 35 mm, 1.2 m high, forward 0.8 m/s, shake about 0.5% of frame width   estimated
Pace       average shot 2.8 s, shortest 1.1 s, longest 5.0 s, 11 cuts in 30 s   measured
Framing    hero 65% of frame height, centre at 35% from the left, 8% space above the head   measured from frames
Movement   subject grows 30% in 3.0 s; impact lasts 0.2 s, then 0.8 s still   measured from frames
Sound      -14 LUFS average, 0.4 s near-silence before each hit, 0 music   measured, or "not measured"
```

Why numbers: "zoom in slowly" means nothing exact; "the character grows 30% in 3 seconds" can be repeated and corrected. Show a five-line summary and ask if it matches what they like. **From now on, read `style.md` before making anything for this film.**

**Save it to the bank** at `reference-bank/<style-name>/`: `rules.md` (the numbers, plus camera angles, types of expression, light, pace, sound), a few small frames, and later the prompts that worked. Add a line to `reference-bank/INDEX.md`. The richer this bank gets, the better every later film starts.

If the bank gets heavy, offer a **private** GitHub repository. Upload rules, prompts and their own material only, not other people's clips. Create or push only after a yes, using their own Git identity and with no AI credit lines.

## Step 3: The video tool

Claude makes the draft but not the film, so a video model is needed. **The choice is the person's.** Ask two things and wait:

**1. Which video model?** Any model works with this method: Muse Video 2, Wan (Alibaba), MiniMax H3, Seedance, Kling, Veo, Gemini Omni, or one they name. If they have no preference, suggest Muse Video 2, the one in the video: up to 30 seconds per clip with sound and speech. First look at which video tools are already connected, and list what those offer.

**2. Where do you want to run it?** Higgsfield, ElevenLabs, vidIQ, the model's own website, or any other service they have. Then one of two ways:

- **A. Connected to Claude (MCP).** You send prompts and get clips back in this chat. Guide them, then **wait for "connected"**. In Claude: Customize (or Settings), then Connectors, find the service or choose Add custom connector and paste the address from the service's own help page, sign in, allow access, and switch it on for this chat. For Higgsfield the address is `https://mcp.higgsfield.ai/mcp`; in Claude Code, `claude mcp add --transport http higgsfield https://mcp.higgsfield.ai/mcp`, then `/mcp` to sign in.
- **B. By hand on the website.** You prepare each prompt and the numbered pictures; they paste, generate and put the clip in `takes/`. Everything else is the same.

For A, check that it works by finding its tools and asking for the credit balance, which costs nothing, and confirm the chosen model is in its list. If the tools don't appear, ask them to start a new chat and type `/action-video`; `progress.md` brings them back here. After two failed tries, offer B.

**Then write `model.md`, in numbers**, from the service's current model list or documentation, never from memory: shortest and longest clip (s), resolution, frames per second, shapes, most reference pictures, whether pictures can be combined with a start frame, prompt length limit, sound and speech yes or no, price per second or clip, date checked. The same model can have different limits on different services.

**Fit the plan to the model:**
- *Shorter clips than 30 s:* split the scene into parts that fit, cutting between shots.
- *Few reference pictures:* keep the face first, then body, then the main object and place.
- *No reference pictures:* make a start picture of each shot from the sheets (step 6) and use it as the first frame. This is the one case where a test image is uploaded.
- *No sound:* plan the sound for step 10.
- *Its own way of naming pictures:* use that instead of `@Image1`.

If they change model later, update `model.md`, re-split the parts and rewrite the prompts. The draft, style and sheets stay valid.

**Before they pay for anything, check today's offer** on the provider's pricing page and tell them: is a paid plan needed, is there a daily limit, does the free offer cover the chosen model, does it work through the MCP or only on the website, is the price billed yearly at once, and does a trial renew by itself. In December 2026 Higgsfield's help page said every MCP generation uses credits and that free generations are not available through MCP, while its pricing page suggested otherwise. So on any service, treat MCP clips as paid until the balance proves they aren't, and suggest B for free days.

They can also decide this later. Steps 4 to 7 need no video tool, except that pictures may cost credits.

## Step 4: The 3D draft

First write the **shot list** and get an OK. Per 30 seconds plan at most 8 shots, normally 3 seconds or longer, because faster cuts may be skipped. For each: start and end in seconds, lens (mm), camera height (m) and movement, who is where in the frame, what happens and when, how it ends. Use a different lens or angle in each shot, hard cuts between them, and lengths that fit `style.md`.

Then build it with the Appendix A template:

- **Keep it simple.** Boxes and balls are enough. One colour per thing (hero orange, villain red, tower blue, city grey), no textures, no text on screen. The draft exists only to fix place, size, movement and camera. Expressions, speech and detail go in the prompt.
- Use real metres and real speeds. Big things start slowly and are hard to stop.
- Keep left and right the same from shot to shot, and match them to the character pictures (which hand holds the weapon).

Render `draft.mp4`, look at frames from every shot yourself (is anything hiding the characters or cut off by mistake?), fix what is wrong, then show it. Ask for changes **in numbers**: "raise the camera to 2 metres" instead of "a bit higher". Offer numbers when they speak loosely ("closer: from 12 m to 7 m?"). Repeat until they say OK. This is the cheapest place to change anything.

## Step 5: The sheets

List **everything** in the draft that needs a reference: characters, props, vehicles, buildings, places. Show the list, the picture tool (their choice: Muse's image model, Nano Banana or any other) and the cost, then wait for a yes. If there is no picture tool, write the prompts and wait for the pictures in `sheets/`.

**Each character: 4 pictures or more**
1. `face-front`: the head alone, looking into the lens.
2. `face-side`: exact profile of the same head.
3. `body-front`: **without the head**, cropped at the base of the neck.
4. `body-side`: **without the head**.
5. If a shot needs it: the back, the hands, a weapon, a second form.

Why no head on the body pictures: if a face appears in several pictures, the model mixes them and the face keeps changing. The face must come from one place only.

**Each object:** three-quarter, front and side, so it doesn't change when it turns. **Each place:** one wide view with the right light, plus one or two other angles.

Make the first picture, get it approved, then **attach it to every later request** for that character. Prompt patterns:

- *Face:* "Reference photograph, straight front view of one head, filling the frame. An original [character]. [Materials, colours, eyes, marks]. [Mood], looking straight into the lens. Even overcast light, plain flat mid-grey background, 100 mm lens, natural colour, one single head, centred. No text, no logo, no collage."
- *Side:* "The same [character] as in the reference image: same [list the features]. Exact left profile of the head…" with the same ending.
- *Body:* "Body reference photograph of the same [character]: same [features]. Straight front view, standing, arms hanging. The frame is cropped at the base of the neck: the head is outside the top edge, and everything from the neck to the feet is visible. [Body details]. Even overcast light, plain flat mid-grey background and floor, 50 mm lens. One figure. No text, no logo, no collage."
- *Head came out anyway:* "Edit this picture. Remove ONLY the head. Keep everything else exactly as it is, same position and size. Where the head was there is only plain grey background. Clean and calm, like a costume standing without its mask. No wound, no blood."
- *Object:* "Prop reference photograph of one [object], isolated. [Size, material, colour, wear]. Three-quarter view, the whole object visible. Soft overcast light, plain flat mid-grey background. No signs, no letters, no people."
- *Place:* "Location photograph of an invented [place]. [Time, weather, light direction, materials]. [Camera height], 35 mm lens, real photograph, natural contrast, fine grain. No famous landmark, no text, no logo."

Look at every picture before showing it: right number of limbs and fingers, no extra head, same features as the first. Show them together and ask which to keep or redo. Existing pictures are fine, but if a body picture shows the head, offer to make a headless copy.

## Step 6: Test images

Make 2 or 3 still pictures of key moments using the sheets and `style.md` (same cost rule). They show cheaply whether the model understands the characters, sizes and light. Ask "Is this the film you have in mind?" If not, fix the sheet or the wording, not the video. These pictures are a check only and are **not uploaded** for the video, unless the model needs a start frame (step 3).

## Step 7: From draft to prompt

**Don't upload `draft.mp4`.** The model tends to copy the block figures and give the same video back. Send its content as text, with the sheets attached.

Run `node capture.mjs --specs` for the real numbers of each shot (camera height, distance, position in frame), add `style.md` and the limits in `model.md`, and write `prompts/part-1.md`. Carry the numbers over; don't turn them back into words. `@Image1` is how Muse names pictures, so use the chosen model's own way:

```
[N] SHOTS, [T] SECONDS, live-action feature film, hard cuts between shots. [Story in 2 sentences, with the reason for the action.]

REFERENCES. @Image1 is the hero's face from the front. @Image2 is the SAME face in profile. @Image3 and @Image4 are the hero's body, without the head. @Image5 is … Use the images only for identity, materials, objects, place and light. Never show a sheet, a split picture or a grey studio background. Light everything again with the light of the place.

PLACE AND SCALE, in metres. [Layout, distances, sizes, speeds, who stands where. How weight behaves.]

Shot 1, 0.0 to 4.0 s. [Lens] mm, [height] m high, [camera start, movement, end]. [Who is LEFT, CENTRE, RIGHT, and how large.] [One clear action; "At 2.5 s …" for exact moments.] [How the shot ends.]
Shot 2, 4.0 to 7.5 s. …

MOVEMENT: [weight, what follows late, how things break, dust].
CAMERA: a different lens in every shot, exactly as described, small human shake, never a digital zoom.
COUNT: ONE hero with two arms and two legs, ONE villain, ONE tower. Nobody else.
LOOK: [colours, contrast, light direction, grain, from style.md].
SOUND: [each sound in order, the silences]. No music, no narration. No text on screen.
```

One finished shot, to show the level of detail:

> Shot 4, 9.8 to 13.3 s. 24 mm, handheld at eye level, moving backwards along a wet avenue while people run past the lens. The giant fills the LEFT half, its head cut off by the top of the frame. At 11.0 s its shoulder hits the red tower on the RIGHT. The tower cracks at one third of its height, leans and collapses in slabs of concrete, brick and glass. At 12.6 s a wall of dust swallows the lens. Street in blue shade, golden sun only on the giant's upper body. Sound: concrete cracking, glass falling, no music.

**Speech.** For every line give: who says it, how, the language, the exact words in quotes, start and end second, and where the breath or pause falls. Example: *At 13.5 s Rin says quietly, to herself, in Japanese, with a clear pause after the first word: "まだ、……間に合う。" She finishes at 15.3 s.* Keep lines short, about 2 words a second, and inside one shot. If nobody speaks, say so.

**Check before showing it**
- No empty words: cinematic, epic, amazing, dynamic, slowly, a bit. Replace each with a number or something visible.
- Every shot has numbers for time, lens, camera height, camera movement, position and size in the frame, and they match the draft and `style.md`.
- Times join up with no gaps and add up to the length. One main action per shot.
- Every attached picture is named once with one job, and the numbers match the upload order.
- Everybody has a position. Left and right match the draft and the sheets.
- Describe what should be seen. Keep "no …" to short limits such as music, text and extra characters.
- Everything written is for the model. Notes to yourself can end up in the picture.
- Under the tool's character and picture limits. If it is too long, cut description, not timings.

For a film over 30 seconds, make one file per part. Repeat the references, place, count and look word for word in each, and note how each part ends and the next begins (position, direction, light).

Show a short plain summary and the file. Ask for an OK.

## Step 8: Generate

Ask this **every time before generating**, and wait:

> **Do you want a test video or the full video?**
> 1. **Test video** (recommended first): one clip, the hardest shot, 5 to 10 seconds. Shows the look for the lowest price. A complete test scene, up to the model's longest clip, is possible too.
> 2. **Full video**: all [N] parts, [T] seconds.

With the choices, show the price for each, a realistic total (plan 2 to 3 takes per part, as some always come out wrong), the balance, and the expected time. Use the times logged in earlier `progress.md` files, or the service's own estimate (Muse usually needs 1 to 4 minutes per clip). For a test, rewrite the shot as its own prompt starting at 0.0 s and attach only the pictures it needs.

**Through the MCP:** after the yes, set the chosen model, exact length, shape, resolution and sound; upload the sheets in the prompt's order; send the prompt. Read the settings back before starting, because a wrong length or model still costs. Never repeat a call that may have started: check its status first. Download each clip at once to `takes/part-1_take-1.mp4`.

**By hand:** make a folder `prompts/part-1-upload/` with the pictures named `1-face-front.png`, `2-face-side.png` and so on, plus `prompt.txt`. Tell them: choose the model, upload the pictures in number order, paste the prompt, set length and shape, check the price shown, generate, download, and put the file in `takes/`. **Wait for "done".**

After a test, review it (step 9) and ask: go on to the full video, change something, or stop? For the full video, generate **one part at a time** and check each before paying for the next, so one mistake isn't paid for several times.

## Step 9: Review, retake, join

Check every take before showing it:

```bash
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration -of default=nw=1 take.mp4
ffmpeg -i take.mp4 -vf "fps=2,scale=480:-2,tile=4x4" take_%02d.jpg
```

Look for: changing faces, wrong count of limbs or characters, swapped sides, missed cuts, block figures or grey sheets showing, text on screen, things breaking like paper. You can see frames but probably not hear sound, so ask the person to listen. Report good seconds and bad seconds: "0 to 11 good; 11 to 14 the tower bends like rubber".

Some shots will be right and others wrong. That is normal: **keep the good parts and remake only the bad shot**, as a short clip with its own prompt. Change one thing at a time. If a shot fails three times, simplify it (one action, fewer characters, longer time) or split it, and say so. Ask before each paid retake.

To make a scene longer, use the tool's continue or extend function if it has one: call the clip "the previous video", describe only what happens next, and add 8 to 10 seconds at a time.

Ask them to confirm the chosen pieces, then cut and join. Re-encode each piece the same way so they fit:

```bash
# one piece: seconds 0 to 11 of a take (use 1080:1920 for vertical)
ffmpeg -ss 0 -to 11 -i takes/part-1_take-2.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1080:-1:-1,setsar=1,fps=24" -af "aresample=48000" -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -ac 2 piece01.mp4
printf "file '%s'\n" piece*.mp4 > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4
```

Cut on movement or impact so joins feel natural. If a piece has no sound, add a silent track before joining. Scaling to 1080p does not add detail; say so if asked.

## Step 10: Sound, finish, deliver

Ask: keep the sound the model made, or improve it? If improving, use real recordings the person has the right to use, and layer each big hit: metal attack, deep explosion body, low boom, falling debris, with a moment of near-silence just before it. Hide sound jumps at the joins with a continuous background such as wind or city.

```bash
ffmpeg -i joined.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1:LRA=11" -ar 48000 -c:a aac -b:a 256k final/<film-name>.mp4
```

Check the finished file: length, sound present, contact sheet, no black frames at the joins. Save it in `final/`, and also in the person's release folder if their rules name one (for example `release/YYYY-MM-DD/`). Confirm the size on their disk before saying it is saved.

Finish with the film, its length, what it cost and how long it took. Mention that many sites ask for a label on realistic AI video. Then update the reference bank with the prompts that worked, those that failed and why, and the working numbers. Ask: make it longer, make a vertical version, or start a new film?

## Appendix A: draft template

Save both files in `draft/`. The example has two shots; replace the actors, `move` and `SHOTS`. Everything depends only on the time `t`, so every render is identical.

`index.html`

```html
<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#000}</style>
<script type="importmap">{"imports":{"three":"./node_modules/three/build/three.module.js"}}</script>
<script type="module">
import * as T from 'three';
const q=new URLSearchParams(location.search), W=+q.get('w')||1280, H=+q.get('h')||720;
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}); r.setSize(W,H); r.shadowMap.enabled=true; document.body.append(r.domElement);
const scene=new T.Scene(); scene.background=new T.Color(0xb9c0c8); scene.fog=new T.Fog(0xb9c0c8,40,160);
scene.add(new T.HemisphereLight(0xffffff,0x667788,1.6));
const sun=new T.DirectionalLight(0xfff0d8,2.5); sun.position.set(-30,40,20); sun.castShadow=true;
Object.assign(sun.shadow.camera,{left:-50,right:50,top:50,bottom:-50,far:150}); sun.shadow.mapSize.set(2048,2048); scene.add(sun);
// sizes in metres; y is the bottom of the box
function box(w,h,d,color,x=0,y=0,z=0){const g=new T.Group(),m=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshStandardMaterial({color}));m.position.y=h/2;m.castShadow=m.receiveShadow=true;g.add(m);g.position.set(x,y,z);g.userData.h=h;scene.add(g);return g}
const ground=new T.Mesh(new T.PlaneGeometry(400,400),new T.MeshStandardMaterial({color:0x777777})); ground.rotation.x=-Math.PI/2; ground.receiveShadow=true; scene.add(ground);
for(let i=0;i<10;i++) for(const z of [-20,-36]) box(9,10+(i*7-z)%13,9,0x999999,-50+i*11,0,z); // city behind the action; keep the camera's side open
// ACTORS: one colour each
const actors={hero:box(2,6,2,0xff8a1f,-12), villain:box(3,9,3,0xd62828,12)};
const lerp=(a,b,u)=>a+(b-a)*u, ease=u=>u*u*(3-2*u), at=(t,a,b)=>ease(Math.min(1,Math.max(0,(t-a)/(b-a))));
// MOVEMENT: where everything is at second t
function move(t){
  actors.hero.position.x=lerp(-12,-2.2,at(t,0.5,3.5));
  actors.villain.position.x=lerp(12,1.2,at(t,1,3.5))+3*at(t,4.2,4.7);
  actors.villain.rotation.z=-0.35*at(t,4.2,4.7);
}
// SHOTS: seconds, lens in mm, camera position and target in metres at start and end
const SHOTS=[
  {from:0,to:3.5,lens:24,pos:[[0,1.2,20],[0,1.6,16]],look:[[0,4,0],[0,4,0]],note:'both charge'},
  {from:3.5,to:6,lens:50,pos:[[-9,3,14],[-8,3,13]],look:[[0,4.5,0],[1.5,4.5,0]],note:'hit at 4.2 s'},
];
const DURATION=SHOTS.at(-1).to, cam=new T.PerspectiveCamera(50,W/H,0.1,500); cam.filmGauge=36;
function pose(t){
  move(t); const s=SHOTS.find(s=>t<s.to)||SHOTS.at(-1), u=ease(Math.min(1,(t-s.from)/(s.to-s.from))), mix=p=>new T.Vector3(...p[0]).lerp(new T.Vector3(...p[1]),u);
  cam.setFocalLength(s.lens); cam.position.copy(mix(s.pos)); cam.lookAt(mix(s.look)); scene.updateMatrixWorld(true); cam.updateMatrixWorld(true);
}
window.frame=t=>{pose(t);r.render(scene,cam);return r.domElement.toDataURL('image/jpeg',0.92)};
// real numbers for the prompt; screen x 0 = left edge, 100 = right edge
window.specs=()=>SHOTS.map((s,i)=>({shot:i+1,from:s.from,to:s.to,lens_mm:s.lens,note:s.note,moments:[s.from,(s.from+s.to)/2,s.to-0.01].map(t=>{pose(t);
  const o={second:+t.toFixed(2),camera_height_m:+cam.position.y.toFixed(1)};
  for(const [n,a] of Object.entries(actors)){const p=k=>a.localToWorld(new T.Vector3(0,a.userData.h*k,0)).project(cam),mid=p(.5),top=p(1),low=p(0),seen=mid.z<1&&Math.abs(mid.x)<1&&Math.abs(mid.y)<1;
    o[n]={centre_in_frame:seen,x_percent:Math.round((mid.x+1)*50),height_percent:Math.round(Math.abs(top.y-low.y)*50),distance_m:+a.position.distanceTo(cam.position).toFixed(1)}}
  return o})}));
window.info={duration:DURATION}; window.ready=true;
if(!q.has('capture')){const t0=performance.now();(function loop(){window.frame(((performance.now()-t0)/1000)%DURATION);requestAnimationFrame(loop)})()}
</script>
```

`capture.mjs`

```js
// node capture.mjs            -> draft.mp4      node capture.mjs --specs -> numbers for the prompt
// node capture.mjs --at 1,4.5 -> still pictures  options: --w 720 --h 1280 --fps 24
import http from 'http'; import fs from 'fs'; import path from 'path'; import {spawn} from 'child_process'; import {once} from 'events'; import {fileURLToPath} from 'url'; import puppeteer from 'puppeteer-core';
const dir=path.dirname(fileURLToPath(import.meta.url)), arg=(n,d)=>{const i=process.argv.indexOf('--'+n);return i<0?d:process.argv[i+1]};
const W=+arg('w',1280), H=+arg('h',720), FPS=+arg('fps',24);
const chrome=[process.env.CHROME,'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/google-chrome','/usr/bin/chromium','C:/Program Files/Google/Chrome/Application/chrome.exe'].find(p=>p&&fs.existsSync(p));
if(!chrome){console.error('Chrome not found. Set CHROME to its full path.');process.exit(1)}
const types={'.html':'text/html','.js':'text/javascript','.png':'image/png','.jpg':'image/jpeg'};
const server=http.createServer((q,s)=>{const f=path.join(dir,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(dir)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){s.writeHead(404);return s.end()}s.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(s)}).listen(0,'127.0.0.1');
await once(server,'listening');
const args=['--ignore-gpu-blocklist']; if(process.platform==='linux')args.push('--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader');
const browser=await puppeteer.launch({executablePath:chrome,args});
try{
  const page=await browser.newPage(); page.on('pageerror',e=>console.error('PAGE ERROR',e.message));
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html?capture=1&w=${W}&h=${H}`); await page.waitForFunction('window.ready',{timeout:30000});
  const shot=async t=>Buffer.from((await page.evaluate(t=>window.frame(t),t)).split(',')[1],'base64');
  if(process.argv.includes('--specs')) console.log(JSON.stringify(await page.evaluate(()=>window.specs()),null,1));
  else if(arg('at')) for(const t of arg('at').split(',')) fs.writeFileSync(path.join(dir,`still_${t}.jpg`),await shot(+t));
  else{
    const n=Math.round((await page.evaluate(()=>window.info.duration))*FPS);
    const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate',FPS,'-i','-','-vf','scale=out_range=tv','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',path.join(dir,'draft.mp4')].map(String),{stdio:['pipe','inherit','inherit']});
    const done=once(ff,'close');
    for(let i=0;i<n;i++) if(!ff.stdin.write(await shot(i/FPS))) await once(ff.stdin,'drain');
    ff.stdin.end(); const [code]=await done; if(code) throw new Error('ffmpeg failed'); console.log(`draft.mp4: ${n} frames, ${n/FPS} s`);
  }
}finally{await browser.close();server.close()}
```

## Appendix B: common problems

| Problem | Fix |
|---|---|
| Result looks like the blocks | The draft MP4 was uploaded. Send only text and sheets |
| Face keeps changing | A head is visible on a body sheet, or too many face pictures. One front, one side |
| Grey background or a sheet appears in the film | Repeat "Never show a sheet or a studio background. Light everything again with the light of the place" |
| Looks generic | Vague words. Replace them with lens, height, seconds, colours from `style.md` |
| Cuts are missed | Shots under 3 seconds, or too many. Lengthen or split into two clips |
| Wrong person speaks | Name the speaker before the quote, one speaker per shot |
| Extra arms or characters | Add an exact COUNT line and remove unneeded characters from the shot |
| Weightless movement | Give height and weight in metres and tonnes, slow start, ground reaction, late-falling dust |
| Prompt refused | Remove famous names, look-alikes, gore; describe the design in your own words |
| Draft is black or won't render | Read the PAGE ERROR line; check `npm i` ran in `draft/`; on Linux use Chrome, not a snap browser |

Method based on the LABS video https://www.youtube.com/watch?v=8DVWyRjdcXA and its published prompts, https://claude.ai/artifact/1TwB231G8pMT2WkLcMUf8A, plus Muse Video 2 guides. Offers, prices and menus change, so check them live.
