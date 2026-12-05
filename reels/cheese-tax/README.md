# 🎬 Production Kit: "The Cheese Tax Is Costing Your Dog"

Full script, research and DM pack: [`../2026-12-cheese-tax-lick-mat.md`](../2026-12-cheese-tax-lick-mat.md)

| File | What it is |
| :--- | :--- |
| `01_voiceover_elevenlabs.txt` | Voiceover text ready to paste, with pause tags and voice settings |
| `02_scene_prompts.md` | 12 scenes: an image prompt and a motion prompt for each |
| `scene_prompts.csv` | The same prompts as a spreadsheet, for batch tools and tracking |
| `03_music_sfx_list.md` | Music moods and a sound-effect list with timestamps |
| `04_captions_kinetic.srt` | Captions in 2–3 word chunks with timings (import into CapCut / Premiere) |
| `05_animatic_timing_guide.mp4` | 43s 9:16 timing guide with one placeholder card per scene. Use it as the base timeline and swap in clips |

## Production order (about 3–5 hours)

1. **Voiceover (15 min).** Paste `01_voiceover_elevenlabs.txt` into ElevenLabs and export `voiceover.mp3`. Aim for 40–43s.
2. **Character master (30 min).** Generate the Scene 01 image 4–8 times and pick the best Beagle. Save it as `beagle_ref.png`. This image is the reference for every other scene.
3. **Stills (1 hr).** Generate scenes 02–12 using `beagle_ref.png` as the character reference. Scenes 07 and 09 don't show the Beagle. Make them 9:16, at least 1080×1920.
4. **Animate (1–2 hr).** Turn each still into a 5s clip with Kling or Runway (image-to-video), using the scene's motion prompt. Rename the clips `s01.mp4` to `s12.mp4`.
5. **Real product insert.** Film or photograph your own LickiMat Soother (green), about 1s, to place at 28s. Don't use Amazon's images.
6. **Edit in CapCut (1 hr).**
   - New 9:16 project. Import `05_animatic_timing_guide.mp4` as the bottom layer and `voiceover.mp3` on top.
   - Lay each `sNN.mp4` over its matching card and trim it to the card's length.
   - Import `04_captions_kinetic.srt` as captions. Style them bold and white with a black stroke, and colour key words yellow or red.
   - Add music and sound effects from `03_music_sfx_list.md`.
   - Add the disclaimer text at 13–24s: *"General info. Ask your vet about your dog's ideal weight & treat amount."*
   - Delete the animatic layer, then export at 1080×1920, 30fps.
7. **Before posting.** Set up the ManyChat `LICK` flow with your SiteStripe link, add `#ad` to the caption, and choose a cover frame from Scene 01 with the "CHEESE TAX" text.
