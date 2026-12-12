# Reference Video Breakdown (`ref/reference.mp4`)

- **Source**: `ref/reference.mp4` (360×640 vertical 9:16, 30.0 fps, 1,769 frames, 58.97 s)
- **Topic**: "3 animals brought back from extinction" (Diego the Galápagos tortoise, the Lord Howe Island stick insect / tree lobster, and Old Blue the Chatham Island black robin).
- **Core visual thesis**: Still real-world photo backgrounds + cut-out real animal photos (with no outline) + simple drawn cartoon eyes layered onto the animals + flat vector/UI graphics + single-word orange captions. No live-action video footage and no 3D camera pans (only 2D sprite motion and occasional 2D zoom/pan on a static image).

---

## 1. Global Style

- **Caption font & look**:
  - **Typeface**: Bold, condensed, all-caps sans-serif (Impact / Anton / Bebas Neue style).
  - **Color**: Warm yellow-orange to deep orange vertical gradient (`#FFB830` at top to `#FF6A00` at bottom).
  - **Outline & shadow**: Thick solid black stroke (~2–3 px at 360×640) plus a subtle dark drop shadow underneath for legibility over bright grass, sky, or sand.
  - **Size**: ~20–26 px tall at 640 px frame height (**~3.5–4.1% of frame height**).
  - **Position**: Horizontally centered, vertically anchored in the lower third at **~69% from the top** (center `y ≈ 443 px` out of `640 px`).
- **How words appear**:
  - **One word at a time** (occasionally a hyphenated compound like `HAND-SIZED` or a number like `13,000`).
  - **Pop scale**: Each word snaps in with a quick scale pop (~115% → 100% or 85% → 100% over ~0.05–0.10 s), tightly synced to the exact voiceover word onset.
- **Background type**:
  - Predominantly **real photographic stills** (meadows, rocky coasts, rainforest trunks, ocean cliffs, lab/terrarium rooms, NASA-style satellite Earth/maps).
  - A few backgrounds are **darkened (30–50% black overlay)** or **Gaussian-blurred** when white text, charts, or foreground cutouts need contrast (e.g., `5.2–8.4 s`, `41.0–45.1 s`, `51.4–54.8 s`).
  - A couple of backgrounds look **AI-generated or heavily composited** (e.g., the symmetrical endless terrarium corridor at `34.2–36.1 s`, the rusty shipwreck on the beach at `17.7–19.2 s`, and possibly the stylized night cliff/moon at `24.2–26.2 s`).
- **Color grade**:
  - Clean, slightly punchy/contrasty natural grading. High saturation on greens/blues in outdoor shots; cool dark blues for night/space shots; warm natural tones for indoor wood/lab shots.
- **Overall pacing**:
  - **29 shots** across **59.0 s**.
  - **Average shot length**: **2.03 s** (range: `0.6 s` to `3.4 s`).
  - **Cut rate**: **~4.9 cuts per 10 seconds** (very brisk, keeping visual momentum every 1.5–2.5 s).

---

## 2. How to Build a Frame (Layer-by-Layer Recipe)

Every frame is a 2D composite built from **5 distinct layers** (bottom to top):

1. **Layer 1 — Background (Static Photo Still)**
   - Real landscape, enclosure, lab, or satellite globe photo filling 100% of the 9:16 frame.
   - **Treatment**: Kept sharp when the foreground is grounded on it (e.g., Diego on dirt, Old Blue on a mossy branch); **blurred** (`~5–10 px` blur) when isolating a hand/bird/chart in the foreground (`15.8–17.0 s`, `41.0–45.1 s`, `51.4–54.8 s`); **darkened** (`~35–50%` opacity black scrim) behind white silhouettes or counters (`5.2–8.4 s`, `21.2–23.3 s`).
2. **Layer 2 — Grounded / Floating Animal Cutouts**
   - **Source**: Real animal photographs cleanly cut out (alpha-masked).
   - **Outline/stroke**: **None** (no white sticker border).
   - **Drop shadow**: Soft, subtle dark contact shadow underneath grounded animals (tortoises on grass/dirt, robins on branches) so they sit naturally in the photo; minimal/no shadow on floating/flying sprites.
   - **Size**: Hero animals occupy **~20–45% of frame height**; background/crowd animals are **~8–15%**.
   - **Crowds & flipping**: Crowds (e.g., 800 baby tortoises at `12.1–14.2 s`, 20 robins at `51.4–54.8 s`, 350 robins at `54.8–57.4 s`, rats at `17.7–21.2 s`) are built by **repeating 1–3 base cutouts** at varying scales, with **horizontal flips** (`scaleX = -1`) for variety.
3. **Layer 3 — Drawn Cartoon Eyes (Selective)**
   - **Look**: Simple 2D drawn **white oval/circle** with a **solid black circular pupil** inside and a **thin dark/black outline (~1–2 px)**.
   - **Size & placement**: Oversized relative to the real animal's eye (~15–25% of head height), placed directly over the animal's natural eye position so it reads clearly at phone size.
   - **Animation**: Eyes pop on, shift pupil direction (looking left/right/up), squint/half-close when weak (`29.2–32.0 s` Eve), or blink.
   - **Who gets them**: Main hero characters and active story subjects get cartoon eyes (hero tortoise, robin, tree lobster in hook; Diego in crate/hard hat; lobsters, rats, Eve, Adam; Old Blue and foster bird). **Background crowd clones** and **small silhouettes** usually do **not** get cartoon eyes.
4. **Layer 4 — Props, Hands & Objects**
   - **Real photo cutouts** (no cartoon outline): Human hand holding stick insect (`15.8–17.0 s`), wooden shipping crate (`8.4–10.5 s`), yellow construction hard hat (`10.5–14.2 s`), red-bulb glass dropper/pipette (`29.2–32.0 s`), scientist's white sleeve + blue nitrile glove (`45.1–47.8 s`), wooden rubber `EXTINCT` stamp (`2.3–2.7 s`).
   - **Drawn/vector props**: Gold monocle/glasses (`43.8–45.1 s`), woven bird nest (photo/composite cutout), speckled eggs (photo/drawn oval), red `DO NOT DISTURB` hanging sign (`11.5–12.1 s`).
5. **Layer 5 — Flat Vector Graphics & Captions**
   - Clean 2D UI badges, year labels, name tags, red `X`s, flags, bar charts, chalkboards, ECG monitors, and single-word orange captions (always on top).

---

## 3. Shot List Table (0.0 – 59.0 s)

| # | Start–End (s) | Voice Line Said in This Shot | Background | Layers (BG, Cutouts, Eyes, Props, AI-Gen Notes) | Animated Elements & Exact Motion (Enter, Idle, Exit) | Graphics / Overlays & How They Appear | Transition Into Next Shot |
|---|---|---|---|---|---|---|---|
| 1 | `0.0–2.6` | "These three animals saved their entire species from extinction." | Real photo: bright green grassy meadow with yellow dandelions, distant hills, blue sky + clouds. | **BG**: Sharp meadow photo. **Cutouts**: Giant tortoise (center, ~40% H, grounded shadow), black robin perched on shell (~12% H), tree lobster on rock right (~15% W), no outlines; crowd clones of robins/tortoises/lobsters pop in behind (some flipped). **Eyes**: Drawn white+black eyes pop onto the 3 hero animals at ~1.8 s. **Prop**: 3D/photo wooden `EXTINCT` stamp. | Hero trio static (`0.0–1.0 s`), then crowd clones pop in (`1.0–2.0 s`) with ~0.15 s overshoot bounce; cartoon eyes pop onto heroes (`~1.8 s`); wooden stamp drops from top-left (`2.3–2.6 s`) and slams down. | Red/white `EXTINCT` ink stamp mark left on upper-left/center on impact (`2.6 s`). | Fast zoom/slide cut right after stamp impact (`2.6 s`). |
| 2 | `2.6–4.2` | "First up, Diego, a giant tortoise..." | Real photo: rocky Galápagos coastline, dark volcanic rocks, dry grass, turquoise ocean, blue sky. | **BG**: Sharp coast photo. **Cutouts**: Diego tortoise photo cutout (~45% H, no outline, ground shadow), no cartoon eyes yet. **Graphics**: `#1` badge, `DIEGO` name tag. | Diego slides in from left edge (`2.6–3.2 s`) with slight step/bob, settles center-right. | `#1` orange circle badge pops in top-left (`~2.8 s`); pink `DIEGO` rounded pill tag pops above Diego's head (`~3.3 s`). | Hard cut (`4.2 s`). |
| 3 | `4.2–5.2` | "...from the Galápagos." | Satellite map photo: Central/South America & eastern Pacific Ocean. | **BG**: Satellite Earth/map still. **Cutouts**: None. **Graphics**: Red `X`, Ecuador flag badge. | Static map; red `X` pops/stamps onto Galápagos (`~4.4 s`), flag pops above it (`~4.8 s`). | Thick red `X` with black outline (center); rectangular Ecuador flag icon with white border above `X`. | Hard cut (`5.2 s`). |
| 4 | `5.2–8.4` | "By the 1960s, his kind was down to 14, and only two were males." | Real photo: Galápagos rocky coast (same as Shot 2) darkened with ~45% black scrim. | **BG**: Darkened coast photo. **Cutouts**: Flat white tortoise silhouettes (grid of 36+), later recolored to 12 pink + 2 blue. **Eyes**: None. | Grid of white silhouettes pops in (`5.4–6.2 s`), shrinks/vanishes down to 14 scattered silhouettes (`6.5–7.0 s`); silhouettes recolor to pink & 2 blue (`7.3–7.6 s`); red circles draw/pop around the 2 blue males (`7.8–8.2 s`). | `1960s` white bold header (`5.4–6.7 s`), replaced by dark rounded `14 LEFT ON THE ISLAND` badge (`6.8–8.4 s`); 2 red highlight circles. | Hard cut (`8.4 s`). |
| 5 | `8.4–10.5` | "So scientists brought Diego home from a California zoo..." | Satellite/space photo: Earth globe showing North & Central America against starry black space. | **BG**: Earth-in-space still. **Cutouts**: Wooden shipping crate photo cutout with Diego's head/neck + drawn cartoon eyes sticking out. **Graphics**: Dashed arc, California flag, red `X`, pink hearts. | Crate pops in over California (`8.4–8.8 s`), flies/arcs down-right along a drawing white dashed curve to Galápagos (`9.0–10.0 s`), bounces slightly on arrival; small pink hearts float upward from crate (`10.0–10.5 s`). | California flag + red `X` pop over origin (`9.8–10.5 s`); white dashed arc draws progressively behind crate. | Hard cut (`10.5 s`). |
| 6 | `10.5–11.5` | "...and he got to work." | Real photo: Tortoise enclosure with sandy ground, stone wall, cacti, wooden gate on right. | **BG**: Sharp enclosure photo. **Cutouts**: Diego tortoise (~40% H, ground shadow) facing right toward gate. **Eyes**: Drawn cartoon eyes on Diego. **Prop**: Yellow construction hard hat photo cutout on Diego's head. | Diego rocks/lunges forward repeatedly toward the wooden fence gate in a comedic "working hard" motion (`10.5–11.5 s`). | None (just Diego + hard hat). | Hard cut/zoom-in (`11.5 s`). |
| 7 | `11.5–12.1` | "Very hard." | Tighter crop of the same stone wall & wooden gate enclosure photo. | **BG**: Cropped enclosure photo. **Cutouts**: None visible behind sign. **Prop/Graphic**: Red hanging `DO NOT DISTURB` door-hanger sign with white heart; pink hearts. | Sign swings/drops into center (`11.5–11.7 s`) with slight pendulum sway; pink hearts float up behind/beside sign (`11.6–12.1 s`). | Red `DO NOT DISTURB` sign (white text + white heart, black string). | Hard cut back to wide (`12.1 s`). |
| 8 | `12.1–14.2` | "Over 40 years he fathered around 800 babies." | Real photo: Wide tortoise enclosure (same as Shot 6). | **BG**: Sharp enclosure photo. **Cutouts**: Diego + yellow hard hat + cartoon eyes; ~25+ small baby tortoise photo cutouts (repeated/flipped, ground shadows, no cartoon eyes) arranged around his feet. | Year label rolls `2013`→`2015` (`12.1–12.6 s`); baby tortoises pop in rapidly in waves (`12.8–14.0 s`) with ~0.1 s bounce; Diego bobs/nods happily. | White `2013`→`2015` year text (`12.1–12.6 s`), replaced by dark `798 BABIES` (`441`→`798`→`800`) counter badge at top-center (`12.8–14.2 s`). | Hard cut (`14.2 s`). |
| 9 | `14.2–15.8` | "But the tree lobster had it even worse." | Real photo: Horizontal mossy/rough tree branch against a clear bright blue sky. | **BG**: Sharp branch & sky photo. **Cutouts**: Red lobster photo cutout (~22% W) on left of branch; real tree lobster (stick insect) cutout (~18% W) on right. **Eyes**: Drawn cartoon eyes on both. | Red lobster sits with red `?` (`14.2–14.9 s`), gets knocked/tilts and falls off bottom edge (`15.0–15.6 s`); tree lobster sits/scuttles slightly on branch (`14.8–15.8 s`). | Red `?` pops above red lobster (`14.3–14.8 s`). | Slide-in overlay (`15.8 s`). |
| 10 | `15.8–17.0` | "This hand-sized stick insect..." | Same branch & blue sky photo, now Gaussian-blurred in background. | **BG**: Blurred branch/sky. **Prop**: Real human hand/forearm photo cutout (sleeve at right edge). **Cutouts**: Tree lobster cutout (~25% W) standing on palm with drawn cartoon eyes. | Hand + insect slide in smoothly from right edge (`15.8–16.2 s`) and hold steady center-screen (`16.2–17.0 s`); insect's legs/antennae subtly bob. | None. | Hard cut (`17.0 s`). |
| 11 | `17.0–17.7` | "...lived on one island..." | Real aerial photo: Lord Howe Island (lush green peaks, turquoise lagoon, white beach, blue sky). | **BG**: Sharp island photo. **Cutouts**: None. | Subtle slow zoom-in on the island (~2–3% scale). | None. | Hard cut (`17.7 s`). |
| 12 | `17.7–19.2` | "...until a shipwreck brought rats ashore." | Photo/AI-composite: Rusty wrecked steamship on sandy beach with black smoke, mooring rope to foreground sand. | **BG**: Shipwreck photo (smoke/ship look slightly AI-enhanced/composited). **Cutouts**: 3–4 rat photo cutouts (~10% H, flipped/varied) with drawn cartoon eyes. | `1918` pops in (`18.1 s`); rats pop onto the rope and scurry/slide down the rope onto the foreground beach (`18.3–19.2 s`). | White `1918` year label at top-center (`18.1–19.2 s`). | Hard cut (`19.2 s`). |
| 13 | `19.2–21.2` | "Within two years, rats had wiped them off the island." | Real photo: Dense rainforest with one thick vertical tree trunk in center. | **BG**: Sharp rainforest trunk photo. **Cutouts**: 3 tree lobster cutouts clinging vertically to trunk + 3–4 rat cutouts climbing up trunk. **Eyes**: Drawn cartoon eyes on both lobsters and rats. | Year rolls `1919`→`1920`; rats climb up the trunk (`19.5–21.0 s`) and each tree lobster pops/vanishes as a rat reaches it. | White `1919`→`1920` year label at top-right (`19.2–20.4 s`). | Hard cut (`21.2 s`). |
| 14 | `21.2–23.3` | "For 80 years, nobody saw one alive." | Same rainforest tree trunk photo (slightly darkened/shaded). | **BG**: Tree trunk photo. **Graphic/Prop**: Weathered tan `MISSING: TREE LOBSTER / LAST SEEN: 1920` paper poster with photo of insect & red header, pinned to trunk. | Poster pops/slaps onto trunk (`21.3 s`) with slight curl/shake; year label at top rolls rapidly from `1926`→`1995`→`2000` (`21.3–22.8 s`). | `MISSING` poster (center); white year counter `1926`→`2000` at top-center. | Hard cut (`23.3 s`). |
| 15 | `23.3–24.2` | "Then scientists..." | Real/darkened photo: Steep black coastal cliff above churning white ocean waves. | **BG**: Dark cliff photo. **Cutouts**: 2 rock-climber cutouts with backpacks, climbing rope, and glowing white headlamp cones. | Climbers inch upward along the diagonal rope (`23.3–24.2 s`), headlamp beams subtly flicker/sweep. | None. | Hard cut (`24.2 s`). |
| 16 | `24.2–26.2` | "...climbed a giant rock spike in the ocean, at night." | Night photo/composite: Ball's Pyramid (towering black sea stack in dark ocean, full moon top-left, starry sky). | **BG**: Night sea-stack photo (stars/moon composited). **Graphics**: Tiny glowing yellow headlamp dots climbing base; yellow vertical elevation ruler (`550 M`) on right. | Glowing dots slowly ascend the lower cliff (`24.5–26.2 s`); yellow ruler bar grows upward from red base square (`24.8–25.6 s`) with `550 M` popping at top. | Yellow/orange segmented vertical ruler (`550 M` bold yellow text at top-right, red square at base). | Hard cut (`26.2 s`). |
| 17 | `26.2–27.7` | "Under one bush, they found three." | Dark misty cliff-ledge photo with a single gnarled bush/tree in center. | **BG**: Dark misty cliff photo. **Cutouts**: 3 tree lobster cutouts (~15% W each) with drawn cartoon eyes. **Graphics**: 2 wide white translucent flashlight beam cones from top-left & top-right. | Flashlight beams sweep/converge onto the base of the bush (`26.2–26.7 s`), illuminating 3 tree lobsters that pop in one by one (`26.8–27.5 s`). | Semi-transparent white beam triangles. | Hard cut (`27.7 s`). |
| 18 | `27.7–29.2` | "A pair went to a zoo, Adam and Eve." | Real photo: Glass terrarium full of green leafy twigs & leaf litter on a wooden table in a cluttered lab. | **BG**: Sharp terrarium/lab photo. **Cutouts**: 2 tree lobster cutouts (~22% W each) inside terrarium facing each other, with drawn cartoon eyes. | Both insects subtly bob/shift (`27.7–29.2 s`); `ADAM` name tag pops in (`28.8 s`). | Pink `ADAM` rounded pill tag above left insect (`28.8–29.2 s`). | Hard cut/zoom-in (`29.2 s`). |
| 19 | `29.2–32.0` | "Eve nearly died, so her keeper fed her calcium drop by drop." | Tighter crop/zoom on the terrarium (same photo). | **BG**: Cropped terrarium photo. **Cutouts**: Adam (left) & Eve (right) with drawn cartoon eyes. **Prop**: Real photo cutout of a glass pipette/dropper with red rubber bulb entering from top-right. **Graphic**: Dark green ECG heart-rate monitor card at top. | ECG monitor pops in (`29.4 s`), green waveform pulses then flattens/slows; Eve's cartoon eye droops/half-closes; pipette slides down from top-right (`30.3–31.8 s`) and releases white/clear drops onto Eve's mouth. | Dark rounded-rect ECG monitor with glowing green heartbeat line & tiny heart icon (top-center). | Smooth zoom-out (`32.0–32.2 s`). |
| 20 | `32.0–34.2` | "She survived, and laid 248 eggs." | Wide terrarium/lab photo (same as Shot 18). | **BG**: Sharp terrarium photo. **Cutouts**: Adam & Eve inside terrarium with bright open cartoon eyes. **Graphics**: ECG monitor (fades out), `248 EGGS` counter badge. | Camera zooms back out (`32.0–32.2 s`); ECG monitor pulses steady then disappears (`32.6 s`); `248 EGGS` badge pops in and rolls `166`→`248` (`32.8–33.6 s`). | Dark rounded `248 EGGS` counter badge at top-center. | Slide/cut (`34.2–34.5 s`). |
| 21 | `34.2–36.1` | "Since then, over 13,000 have hatched." | Symmetrical lab corridor photo lined with glowing racks of green terrariums (likely AI-generated or stock composite). | **BG**: Sharp corridor photo (slight forward zoom). **Cutouts**: None. **Graphic**: `13,000 HATCHED` counter badge. | Counter badge pops in at top-center (`34.3 s`) and rolls rapidly (`5,946`→`6,568`→`12,036`→`12,995`→`13,000`, settling at `35.6 s`). | Dark rounded `13,000 HATCHED` counter badge with white border at top-center. | Hard cut (`36.1 s`). |
| 22 | `36.1–37.6` | "But the most incredible one is Old Blue," | Real photo: Sunlit forest with a thick mossy horizontal branch in foreground. | **BG**: Sharp sunlit forest photo. **Cutouts**: Black robin photo cutout (~18% H, blue leg band visible, ground shadow on branch). **Eyes**: None yet. **Graphic**: `OLD BLUE` pink name tag. | Bird sits perched on mossy branch (`36.1–37.6 s`) with tiny idle head/body bob; `OLD BLUE` tag pops above her (`37.3 s`). | Pink `OLD BLUE` rounded pill tag with white border (`37.3–37.6 s`). | Hard cut (`37.6 s`). |
| 23 | `37.6–39.0` | "...a black robin from New Zealand." | Satellite/space photo: Earth globe centered on New Zealand against black space. | **BG**: Earth globe still. **Cutouts**: None. **Graphics**: New Zealand flag badge, red `X`. | Globe zooms in smoothly toward New Zealand (`38.0–38.4 s`); NZ flag + red `X` pop onto the islands (`38.7–39.0 s`). | Rectangular New Zealand flag + thick red `X` with black outline. | Smooth zoom-out (`39.0 s`). |
| 24 | `39.0–41.0` | "In 1980, only five were left on Earth," | Space/Earth photo: Earth globe pulled slightly lower, starry space at top. | **BG**: Earth globe still. **Cutouts**: Thin horizontal branch cutout across top of globe + 5 black robin cutouts perched in a row (some flipped, no cartoon eyes). | Branch pops/slides onto top of Earth (`39.3 s`); 5 robins pop onto the branch one by one (`39.6–40.3 s`); `1980` text pops in at center (`39.4 s`). | White `1980` label over globe (`39.4–41.0 s`). | Hard cut (`41.0 s`). |
| 25 | `41.0–42.8` | "...and she was the only female whose eggs could hatch." | Real photo: Forest path/foliage, Gaussian-blurred. | **BG**: Blurred forest photo. **Cutouts**: 2 black robin cutouts facing each other (~22% H each); 2 speckled egg cutouts floating above. **Eyes**: Drawn cartoon eyes on both robins. | Both robins sit facing (`41.0 s`); `OLD BLUE` tag pops on right bird (`41.4 s`); 2 speckled eggs pop above (`41.3–41.6 s`); left egg dims + gets a red `X` (`42.3 s`). | Pink `OLD BLUE` tag (right); 2 speckled eggs; red `X` over left egg. | Hard cut (`42.8 s`). |
| 26 | `42.8–45.1` | "And she was already twice as old as most robins get." | Same blurred forest photo. | **BG**: Blurred forest photo. **Cutouts**: Old Blue cutout centered lower-middle with drawn cartoon eye. **Prop**: Drawn gold-rimmed monocle/glasses + eyebrow (`44.2 s`). **Graphic**: Dark slate bar-chart card at top. | Bar-chart card pops in at top (`42.9 s`); `MOST ROBINS` grey bar fills to `~4 YRS`, then `OLD BLUE` bright blue bar stretches twice as wide (`×2`) (`43.4–44.2 s`); gold monocle pops onto Old Blue's eye (`44.3 s`). | Rounded dark-blue/slate card (`MOST ROBINS` grey bar `~4 YRS`, `OLD BLUE` blue bar + yellow `×2` badge). | Hard cut (`45.1 s`). |
| 27 | `45.1–47.8` | "So scientists kept stealing her eggs and hiding them in other birds' nests." | Real photo: Sunlit forest with wide mossy horizontal branch. | **BG**: Sharp forest branch photo (pans horizontally right at `46.1–46.4 s`). **Cutouts**: Old Blue in woven nest on left (cartoon eye); yellow-breasted foster bird in woven nest on right (cartoon eye); speckled egg. **Prop**: Real photo cutout of scientist's white sleeve + blue nitrile-gloved hand reaching from top. | Blue-gloved hand reaches down (`45.2–45.8 s`), pinches egg from Old Blue's nest; background & hand pan right (`46.1–46.4 s`) to foster bird's nest; hand drops egg in (`46.5–47.0 s`) and retracts up; foster bird pops up with red `?` (`47.2–47.8 s`). | Red `?` pops above foster bird (`47.3–47.8 s`). | Hard cut (`47.8 s`). |
| 28 | `47.8–49.1` | "That tricked her into laying again." | Close-up crop of Old Blue in her woven nest on the mossy branch. | **BG**: Sharp forest photo. **Cutouts**: Old Blue in nest (~30% H) with drawn cartoon eye; speckled egg. | Red `?` pops above Old Blue's head (`48.3 s`), then a new speckled egg pops/drops out from under her into the nest (`48.8–49.1 s`). | Red `?` (`48.3–48.7 s`). | Hard cut (`49.1 s`). |
| 29 | `49.1–51.4` | "In one season, she laid eggs three times." | Same forest branch photo, framed slightly wider with Old Blue in nest at bottom-left. | **BG**: Sharp forest photo. **Cutouts**: Old Blue in nest (bottom-left, cartoon eye); 3 speckled eggs. **Graphic**: Brown-framed dark green chalkboard (`ONE SEASON`) at top-right. | Chalkboard pops in (`49.3 s`); 3 white chalk tally marks (`|`, `||`, `|||`) draw on one by one (`49.8–50.6 s`), synced with 3 speckled eggs popping into a row below the chalkboard (`50.0–50.7 s`). | Chalkboard (`ONE SEASON` header + 3 white tally marks). | Hard cut (`51.4 s`). |
| 30 | `51.4–54.8` | "Four years later, 17 of the 20 black robins were her kids or grandkids." | Blurred forest branch photo. | **BG**: Blurred forest photo. **Cutouts**: Old Blue near top-center (cartoon eye); 19 smaller black robin cutouts in 3 rows below (flipped/varied, no cartoon eyes). **Graphics**: `1980`→`1984` label, cyan family-tree lines, pink hearts. | `1980` rolls to `1984` (`51.5–52.1 s`); row of 4 robins pops in (`52.3 s`), expands to 19/20 robins (`52.8–53.5 s`); cyan lines shoot from Old Blue's feet to 17 robins while tiny pink hearts pop beside each (`53.8–54.6 s`). | White `1980`→`1984` year text (`51.5–52.6 s`); glowing cyan tree lines + pink hearts. | Pan/slide cut (`54.8–55.3 s`). |
| 31 | `54.8–57.4` | "Today, from just five birds, there are over 350." | Real photo: Sunlit forest with mossy branch (same as Shot 22). | **BG**: Sharp forest photo. **Cutouts**: 5 black robins on branch (`54.8 s`), then ~40+ black robin cutouts (varied sizes, flipped, no cartoon eyes) crowding branch, path, and background. **Graphic**: `350 BLACK ROBINS` counter badge. | 5 robins sit on branch (`54.8–55.3 s`), then crowd clones pop in rapidly across the whole frame (`55.4–57.2 s`); counter badge rolls `123`→`136`→`278`→`335`→`337`→`350` (`55.4–57.0 s`). | Dark rounded `350 BLACK ROBINS` counter badge at top-center (`55.4–57.4 s`). | Smooth zoom-in (`57.4–57.7 s`). |
| 32 | `57.4–59.0` | "And every single one is her family." | Same sunlit forest mossy branch photo (zoomed in on center). | **BG**: Sharp forest photo. **Cutouts**: Large Old Blue cutout centered on branch (~30% H, blue leg band, drawn cartoon eye) + crowd of smaller robins all around her. | Smooth zoom-in (`57.4–57.7 s`) onto Old Blue; she blinks/holds steady with subtle idle bob while surrounding robins hold through `59.0 s`. | None (captions only). | End of video (`59.0 s`). |

*(Note: Shot 6 & 7 and Shot 23 & 24 are split at their exact visual cuts (`11.5 s`, `39.0 s`), yielding **32 shots** total with zero gaps from `0.0` to `59.0 s`.)*

---

## 4. Animation Vocabulary

Every motion in the video comes from a small, repeatable set of 2D animations:

1. **Pop-in with overshoot** (`~0.12–0.20 s`): Scale `0% → 115% → 100%`. Used for name tags, badges, question marks, red `X`s, flags, eggs, and crowd animals (Shots 1–4, 8–9, 14, 17–18, 20–22, 24–31).
2. **Word caption pop** (`~0.05–0.08 s`): Scale `85% → 105% → 100%` (or `115% → 100%`), instant swap per spoken word (All shots `0.0–59.0 s`).
3. **Slide-in from offscreen** (`~0.35–0.50 s`): Ease-out translation from left/right/top edge (Diego at `2.6–3.2 s`, hand+insect at `15.8–16.2 s`, pipette at `30.3–30.8 s`, gloved hand at `45.2–45.8 s`).
4. **Arc path + dashed trail draw** (`~1.0 s`): Sprite moves along a curved Bezier path while a white dashed stroke reveals behind it (`8.8–10.0 s` crate from California to Galápagos).
5. **Counter roll-up** (`~0.8–1.5 s`): Integer rapidly increments inside a dark pill badge (`12.8–14.0 s` babies, `21.3–22.8 s` years, `32.8–33.6 s` eggs, `34.3–35.6 s` hatched, `55.4–57.0 s` black robins).
6. **Crowd cascade pop** (`~0.8–1.8 s`): Multiple copies of 1–3 cutouts pop in staggered by `0.03–0.08 s` each (Shots 1, 8, 24, 30, 31).
7. **2D Sprite rock / lunge / scurry** (`~0.3–0.5 s` loop): Small rotation (`±5–10°`) + X/Y hop to simulate walking, lunging at a fence (`10.5–11.5 s`), or rats scurrying (`18.3–21.0 s`).
8. **Drop / fall with gravity** (`~0.5–0.6 s`): Accelerating downward Y translation + rotation (`15.0–15.6 s` red lobster falling off branch; `2.3–2.6 s` stamp slam).
9. **Floating hearts** (`~0.6–0.9 s`): Small pink hearts drift upward with slight horizontal sine wave and fade out (`10.0–10.5 s`, `11.6–12.1 s`).
10. **Bar-chart grow** (`~0.6–0.8 s`): Horizontal bar width animates from `0% → 100%` (`43.4–44.2 s`).
11. **Chalk tally / line draw** (`~0.25 s` per stroke): White stroke reveals top-to-bottom (`49.8–50.6 s` tally marks; `53.8–54.6 s` cyan family-tree lines; `24.8–25.6 s` elevation ruler).
12. **2D Background pan / zoom** (`~0.3–0.5 s`): Smooth 2D scale or horizontal pan on a static background (`32.0–32.2 s`, `38.0–38.4 s`, `46.1–46.4 s`, `57.4–57.7 s`).
13. **Eye blink / droop**: Cartoon eye squashes vertically or swaps to half-closed lid (`29.8–31.8 s`, `58.0 s`).

---

## 5. Graphics Kit

| Graphic | Visual Look (Colors, Corners, Font, Shadow) | Typical Position |
|---|---|---|
| **Story Number Badge** (`#1`) | Bright orange circle, thick black outline + subtle drop shadow, bold white/yellow text. | Top-left (`~x=10%, y=8%`). |
| **Counter / Stat Badge** (`14 LEFT ON THE ISLAND`, `798 BABIES`, `248 EGGS`, `13,000 HATCHED`, `350 BLACK ROBINS`) | Dark charcoal/black rounded rectangle (`border-radius ~10 px`), thin light-grey/white border (`1–2 px`), drop shadow. Large bold white/yellow number on top, small uppercase white subtitle below. | Top-center (`~x=50%, y=10–14%`). |
| **Name Tag** (`DIEGO`, `ADAM`, `OLD BLUE`) | Bright pink/magenta rounded pill (`#FF5C8A`), thin white inner/outer border, slight tilt (`~-3° to +3°`), bold white all-caps sans-serif, drop shadow. | Floating directly above the animal's head. |
| **Year Label** (`1960s`, `1918`, `1919`, `1920`, `1926–2000`, `2013–2015`, `1980`, `1984`) | Bold white condensed all-caps sans-serif, thick black outline/shadow, no box behind it. | Top-center (`y ≈ 10–14%`) or over globe center (`39.4 s`). |
| **Red `X`** | Thick bright red `X` with rounded ends, black outline, drop shadow. | Over map location (`4.4 s`, `9.8 s`, `38.7 s`) or failed egg (`42.3 s`). |
| **Country / State Flag Pin** | Rectangular flag icon (Ecuador, California, New Zealand) with thin white border + drop shadow. | Anchored just above/beside the Red `X` on maps. |
| **Globe + Dashed Arc** | Satellite Earth-in-space photo, white dashed Bezier curve (`~3 px` wide), crate cutout with cartoon eyes, floating pink hearts. | Full frame (`8.4–10.5 s`, `37.6–41.0 s`). |
| **MISSING Poster** | Weathered tan/parchment rectangle, red bold `MISSING` header, black `TREE LOBSTER` + `LAST SEEN: 1920`, animal cutout in center, pinned to tree trunk. | Center (`21.2–23.3 s`). |
| **Elevation Ruler** | Vertical yellow segmented bar with tick marks, red square marker at bottom, bold yellow `550 M` label at top. | Right edge (`24.8–26.2 s`). |
| **ECG / Heart Monitor** | Dark green/black rounded rectangle with glowing lime-green ECG waveform + tiny green heart icon in top-right corner. | Top-center (`29.4–32.6 s`). |
| **Bar Chart Card** | Dark blue/slate rounded rectangle (`border-radius ~10 px`), thin white border; `MOST ROBINS` grey bar (`~4 YRS`), `OLD BLUE` bright blue bar (`×2` yellow badge). | Top-center (`42.9–45.1 s`). |
| **Chalkboard** | Dark forest-green rectangle with thick brown wooden frame, slightly tilted (`~-3°`), white `ONE SEASON` header + white chalk tally marks. | Top-right (`49.3–51.4 s`). |
| **Question Mark (`?`)** | Bold bright red `?` with black outline and drop shadow. | Above animal's head (`14.3 s`, `47.3 s`, `48.3 s`). |
| **Do Not Disturb Sign** | Red vertical door-hanger sign with black string, white `DO NOT DISTURB` text, small white heart. | Center (`11.5–12.1 s`). |

---

## 6. Story Structure

- **Hook (`0.0–2.6 s`)**:
  - **Exact words**: *"These three animals saved their entire species from extinction."*
  - **Visual**: All 3 hero cutouts together on a bright meadow, crowds popping in behind them, cartoon eyes popping on, ending with a giant `EXTINCT` stamp slamming down.
- **3-Story Arc (`setup → problem → rescue → number payoff`)**:
  1. **Story 1 — Diego the Galápagos Tortoise (`2.6–14.2 s`, 11.6 s)**:
     - *Setup*: `#1` Diego from Galápagos (`2.6–5.2 s`).
     - *Problem*: Down to 14 in the 1960s, only 2 males (`5.2–8.4 s`).
     - *Rescue*: Brought home from California zoo (`8.4–10.5 s`), "got to work, very hard" (`10.5–12.1 s`).
     - *Number payoff*: Fathered ~800 babies over 40 years (`12.1–14.2 s`).
  2. **Story 2 — Lord Howe Island Tree Lobster (`14.2–36.1 s`, 21.9 s)**:
     - *Setup*: Hand-sized stick insect on one island (`14.2–17.7 s`).
     - *Problem*: 1918 shipwreck brought rats; wiped out in 2 years; missing for 80 years (`17.7–23.3 s`).
     - *Rescue*: Scientists climb 550 m rock spike at night, find 3 under a bush; pair Adam & Eve go to zoo; Eve nearly dies, fed calcium drop by drop (`23.3–32.0 s`).
     - *Number payoff*: Laid 248 eggs; over 13,000 hatched (`32.0–36.1 s`).
  3. **Story 3 — Old Blue the Black Robin (`36.1–59.0 s`, 22.9 s)**:
     - *Setup*: Old Blue from New Zealand (`36.1–39.0 s`).
     - *Problem*: Only 5 left in 1980; she was the only fertile female and already twice as old as most robins (`39.0–45.1 s`).
     - *Rescue*: Scientists steal her eggs and hide them in other birds' nests, tricking her into laying 3 times in one season (`45.1–51.4 s`).
     - *Number payoff*: 4 years later, 17 of 20 were her kids/grandkids (`51.4–54.8 s`); today over 350, all her family (`54.8–59.0 s`).
- **Transitions between stories**:
  - Story 1 → 2 (`14.2 s`): Contrast pivot *"But the tree lobster had it even worse."* + comedic red-lobster visual gag.
  - Story 2 → 3 (`36.1 s`): Superlative pivot *"But the most incredible one is Old Blue,"* + hard cut to sunlit forest.
- **Ending (`57.4–59.0 s`)**:
  - **Last line**: *"And every single one is her family."*
  - **CTA**: **None** (no "subscribe", "like", or "follow" — ends cleanly on the emotional payoff).

---

## 7. Sound

- **Music**: Upbeat, driving quirky-indie/corporate-pop electronic bed (plucked synth/marimba arpeggio + light muted kick/snap beat at ~118–122 BPM). Mixed low (~15–20% relative to voice) so it maintains energy without ever masking the narration.
- **Voiceover**:
  - **Tone**: Energetic, clear, conversational young-adult male narrator (North American English), punchy storytelling inflection with slight emphasis on numbers and surprises.
  - **Speed**: ~166 words in ~58.5 s ≈ **~170 WPM** (fast, zero dead air).
- **Sound Effects (SFX) with timestamps**:
  - `~1.0–2.0 s`: Rapid soft pops as crowd animals & cartoon eyes appear.
  - `~2.6 s`: Heavy rubber-stamp thud on `EXTINCT`.
  - `~2.8 s`, `~8.4 s`, `~10.5 s`, `~15.8 s`, `~37.6 s`, `~46.1 s`, `~54.8 s`: Crisp short whooshes/swishes on slide-ins and scene transitions.
  - `~3.3 s`, `~4.4 s`, `~5.4–8.0 s`, `~14.3 s`, `~26.8–27.5 s`, `~37.3 s`, `~38.7 s`, `~41.3–42.4 s`, `~47.3 s`, `~48.3–49.0 s`: Crisp UI pops/bloops on name tags, red `X`s, flags, eggs, and `?` icons.
  - `~12.8–14.0 s`, `~21.3–22.8 s`, `~32.8–33.6 s`, `~34.3–35.6 s`, `~55.4–57.0 s`: Rapid digital/mechanical ticker clicks during rolling number counters.
  - `~15.0–15.6 s`: Comedic cartoon drop/whistle as the red lobster falls off the branch.
  - `~29.4–32.0 s`: Electronic ECG heart-monitor beeps.
  - `~49.8–50.6 s`: Subtle chalk-scratch/tap sounds on the 3 tally marks.
