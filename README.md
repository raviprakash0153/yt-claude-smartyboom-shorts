# yt-claude-smartyboom-shorts

Code, scripts and notes used to make the animated history/cricket Shorts for the **SmartyBoom** YouTube channel
(https://www.youtube.com/@smartyboom0153).

This repo is the "factory" for one Short at a time: write the script, make the voiceover, draw the scenes,
render an MP4, upload it, and publish the code next to it on GitHub.

Repo naming rule for every channel: `yt-claude-{youtube channel name}-shorts`.
For a second channel, copy this repo, change the channel name, and keep the same structure.

---

## 1. What is in the repo

| Path | What it does |
|---|---|
| `shorts/scenes.py` | All drawing code for one Short: backgrounds, characters, text, timing, captions. Each scene is a function `s1..s9`. `frame(i, t)` returns one 1080×1920 image. |
| `shorts/render.py` | Draws each scene frame by frame (PIL) and pipes raw frames into ffmpeg with the voiceover. Joins scenes into one MP4. |
| `shorts/tts.py` | Makes one ElevenLabs voiceover clip per narration line (via Composio, see section 4). |
| `shorts/youtube_upload.py` | Uploads the finished MP4 to YouTube as Unlisted (or Public, only when the owner asks). |
| `shorts/github_publish.py` | Creates the repo for a channel, pushes the README, the code and the video (re-encoded to fit GitHub's upload limit). |
| `build_episode.py` | One command: episode file → voiceover → measure audio → render → joined MP4. |
| `episodes/durban_1939/episode.json` | Everything episode-specific: narration lines, voice, title, description, tags, privacy, YouTube video id. |
| `episodes/durban_1939/sources.md` | Where each fact came from. |
| `requirements.txt` | Python packages. |

Notes on the code:
- `scenes.py` is the Durban 1939 scene set exactly as it was rendered. The drawing functions (`person`, `txt`, `bg`, `calendar`, `clock`, `ship`) are reusable; the scene functions `s1..s9` are not, so a new episode needs its own scene functions.
- `scenes.D` (clip lengths) and `scenes.LINES` (narration) are set at run time by `build_episode.py`. Scene timing comes from the measured audio, not from guesses.
- `txt()` shrinks any text that is too wide for the frame, so a font swap does not push words off-screen.

---

## 2. Software you need

| Need | Used for | Notes |
|---|---|---|
| Python 3.11+ (tested on 3.13) | Everything | |
| Pillow | Drawing frames | `pip install pillow` |
| imageio-ffmpeg | Bundled ffmpeg binary | `pip install imageio-ffmpeg`. No separate ffmpeg install needed. |
| requests | Downloading voice clips and calling APIs | |
| Poppins Bold (optional) or DejaVu Sans Bold | Title and caption font | Code falls back to DejaVu Sans Bold if Poppins is missing. |
| ElevenLabs (Multilingual v2) | Voiceover | Voice `pNInz6obpgDQGcFmaJgB`. About $0.08 per 1,000 characters. |
| Composio (optional, used here) | Access to ElevenLabs, YouTube and GitHub without storing keys in the code | Replace the three Composio calls with each service's own API if you prefer. |
| YouTube Data API v3 | Uploads | Limited daily quota. A `quotaExceeded` error means try again the next day. |
| GitHub | Code and video backup | Upload limit about 4.7 MB per file through the contents API. |
| A text editor / Jupyter / a cloud sandbox | Running the code | The workbench used here is a persistent Jupyter sandbox. |

Install locally:
```
pip install -r requirements.txt
```

---

## 3. How the Durban 1939 Short was made (process)

1. **Pick a story that is true and checkable.** Here: the 1939 Durban Timeless Test (England vs South Africa), which lasted 12 days and ended in a draw. Check every number against a reliable source before writing (see `episodes/durban_1939/sources.md`).
2. **Write the script in short lines.** One sentence per line, roughly 5 seconds of speech each, ending with a question to drive comments.
3. **Make the voiceover.** One clip per line (ElevenLabs). Measure each clip's length with ffmpeg. These lengths drive everything else.
4. **Design the scenes around the lengths.** Each scene has the length of its clip plus a short tail. Put one big text idea per scene. Keep words in the 3-second window where they are spoken.
5. **Draw the characters with code.** Original cartoon figures (`person()` in `scenes.py`) in our own colours. No copied art, no real player photos, no broadcast clips.
6. **Preview locally.** Render a contact sheet of a few frames per scene and look for overlap, cut-off text and small characters. Fix in `scenes.py`.
7. **Render every scene with its clip** (`render.render_scene`), then join them (`render.concat`). Result: 1080×1920, H.264, AAC audio, 30 fps, about 51 seconds.
8. **Check the file.** Decode it end-to-end with ffmpeg and look for errors. Check the duration is under 60 seconds for a Short.
9. **Upload as Unlisted** (`youtube_upload.upload`). Review in YouTube Studio, then make it public yourself.
10. **Publish the code** (`github_publish`): new repo with the README, the code, and a smaller copy of the video.

Example run (what was actually executed for this Short):
- ElevenLabs: 9 clips, about $0.05 in total (a few cents per run, including one regeneration).
- Render: about 70 seconds of compute for 9 scenes in the workbench.
- YouTube: video ID `7ILAQiUdQfE`, Unlisted.

---

## 4. How to run it

### Option A: Composio workbench (what was used)
1. Open a Composio workbench session and copy the repo folder into `/mnt/files/repo`.
2. Connect ElevenLabs, YouTube and GitHub in Composio.
3. Run `build_episode.py` on `episodes/durban_1939/episode.json`. `tts.py` uses `run_composio_tool`, which exists in that sandbox.
4. Upload the result with `upload_local_file()`, then call `youtube_upload.upload(s3key, ...)`.

### Option B: Your own machine
1. `pip install -r requirements.txt`
2. In `shorts/tts.py`, replace `_tts_call` with a direct ElevenLabs API call (`POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}`, header `xi-api-key`, MP3 output).
3. Run `python build_episode.py episodes/durban_1939/episode.json`. Output goes to `episodes/durban_1939/out/`.
4. Upload with the YouTube Studio website, or use the YouTube Data API with your own OAuth client (not included).

---

## 5. Making the next Short (checklist)

- [ ] Story is true; every number has a source link in `sources.md`.
- [ ] Narration lines are short (one idea per line); last line asks a question.
- [ ] Voice chosen; cost estimated (about $0.08 per 1,000 characters).
- [ ] New `episodes/<name>/episode.json` (copy the Durban one and edit).
- [ ] New scene functions in `scenes.py` (or a new scenes file) that fit the lines.
- [ ] Preview frames checked for text overlap and small characters.
- [ ] Rendered MP4 decodes cleanly and is under 60 seconds.
- [ ] Title, description, tags, sources written. No copied names or photos used without a licence.
- [ ] Uploaded as Unlisted. Owner reviews before making it public.
- [ ] GitHub repo created as `yt-claude-{channel}-shorts`, README updated with the YouTube link.

---

## 6. Rules and things to avoid

- **Original content only.** Characters, art and script are ours. Do not copy another channel's animation, voice, script or thumbnail.
- **Photos and footage.** Only use images with a licence that allows reuse (for example, Wikimedia Commons CC BY / CC BY-SA, with credit in the description). No player photos, no broadcast footage.
- **Facts.** Check every number. A wrong score is the fastest way to lose trust.
- **Reused or mass-produced content** can affect monetisation under YouTube's rules. Make each Short add something new.
- **Quota.** Uploads share a daily YouTube API quota. Plan uploads across days.
- **The voiceover cannot be checked by the code.** Listen to every clip before upload.

---

## 7. Known limitations

- `build_episode.py` combines steps that were run separately. Run it once on a copy first and check the output.
- Scene functions are written per episode; the pipeline is reusable but not yet a generic template.
- Fonts: if Poppins Bold is missing, the render uses DejaVu Sans Bold, which is wider. `txt()` shrinks long text to fit.
- The GitHub copy is re-encoded smaller (about 2.4 MB) because of the API upload limit. The YouTube version is the full-quality file.
- Earlier experiments (cricket highlight clips, the photo-based roast Shorts) are not in this repo. Add them to a separate folder if you want them tracked.

---

## 8. Folder layout

```
yt-claude-smartyboom-shorts/
├── README.md
├── requirements.txt
├── build_episode.py
├── shorts/
│   ├── __init__.py
│   ├── scenes.py
│   ├── render.py
│   ├── tts.py
│   ├── youtube_upload.py
│   └── github_publish.py
├── episodes/
│   └── durban_1939/
│       ├── episode.json
│       └── sources.md
└── videos/
    └── smartyboom_durban_timeless_test.mp4   (repo copy, smaller)
```
