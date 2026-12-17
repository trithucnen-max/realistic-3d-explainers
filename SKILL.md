---
name: realistic-3d-explainers
description: "Make photoreal 3D 'how it works' explainer videos end to end (16:9 1080p, or 9:16). It pitches 10 video ideas, the user picks one, a length (20-60 s), and target audience age group, then it writes a natural, hook-first voiceover script (with built-in Vietnamese natural writing & anti-AI filters), generates voiceover via VieNeu-TTS (default) or user audio, times every word, builds a sunlit realistic Three.js world around the real object, goes inside it to show the hidden mechanism, and renders an MP4 with word-by-word captions, labels, sound effects and music."
version: "1.1.0"
author: "Mr Dương - Basancorp"
license: MIT
metadata:
  version: "1.1.0"
  author: "Mr Dương - Basancorp"
  organization: "Basancorp"
compatibility: "Node 18+, Python 3.9+, ffmpeg, and Edge or Chrome (GPU recommended). scripts/setup.ps1 or setup.sh installs the rest: three.js, puppeteer-core, edge-tts, sherpa-onnx and an offline word-timing model (~460 MB)."
---

# Realistic 3D Explainers

Turns a topic into a finished, narrated, photoreal explainer: **ideas → length → script → (user records or
generates the voice) → upload → video**. A real object in a real sunlit place, then inside it to show how it
works, then back out for the payoff. Everything is built in code: a single Three.js page (`shot.html`) rendered
frame by frame on the GPU by headless Edge/Chrome, with procedural sound and music, mixed to -14 LUFS.

Two finished videos ship as references: `examples/microwave/` (30 s, kitchen + magnetron + water molecules) and
`examples/wifi/` (20 s, living room + router + radio waves).

`<skill>` below means this folder (the one this file is in). Projects live in the user's working folder,
one folder per video (`<workdir>/<slug>/`), never inside the skill.

## Where to start

- No topic yet, or "give me video ideas" → Stage 1.
- A topic → confirm it in one line, then Stage 2.
- A finished script but no voice → save it as `script.txt` in a new project, check it, then the voiceover part of Stage 3.
- A voiceover file (uploaded, attached, or a path), with or without the script → Stage 4. No script: `voice_in.py`
  transcribes the recording and writes `script.txt` from it.
- A project folder with `shot.html` already → read it and the line table, then continue where it stands.

## Setup (once per machine)

Check quickly: `<skill>/engine/node_modules/three` exists, `~/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/`
exists, `python -c "import edge_tts, sherpa_onnx, numpy"` works, `ffmpeg -version` works. If anything is missing run
`powershell -ExecutionPolicy Bypass -File "<skill>\scripts\setup.ps1"` (Windows) or `bash <skill>/scripts/setup.sh`.
It installs the engine packages (~40 MB), the Python packages, and the offline word-timing model (~460 MB).

## Stage 1: Ideas

Read `references/ideas-and-scripts.md`. Reply with **exactly 10 numbered ideas** (title, hook line, the world,
the money shot, best length, fact status), tailored to the user's niche if they named one. Search the web to check
the key facts of anything you present as true. End with: reply with a number, "more ideas", or your own topic.

## Stage 2: Length, format, and audience

Ask with AskUserQuestion in one call:
1. **"How long should the video be?"** with 20 s, 30 s, 45 s and 60 s. Put the idea's best length first, marked "(Recommended)".
2. **Format** (if not obvious): 16:9 (YouTube, website) or 9:16 (Shorts, Reels, TikTok). Default 16:9.
3. **Target audience / age group** (to lock storytelling tone, vocabulary, and pronouns/xưng hô before writing):
   - **Cấp 1 / Trẻ em (6–11 tuổi)**: Vui tươi, ví von gần gũi, câu ngắn, không thuật ngữ khó; xưng hô thân thiện (*các bạn nhỏ / chúng ta*).
   - **Cấp 2 (11–15 tuổi) (Recommended)**: Tò mò, khám phá, giải thích cơ chế trực quan; xưng hô *bạn / chúng ta*.
   - **Cấp 3 / Sinh viên (15–22 tuổi)**: Chặt chẽ, có số liệu và khái niệm khoa học chuẩn xác; xưng hô *bạn / chúng ta*.
   - **Người lớn / Phổ thông – Chuyên sâu**: Súc tích, văn phong phim tài liệu khoa học; xưng hô trung tính hoặc *bạn*.

## Stage 3: Script, then wait for the voiceover

1. Make the project: `python <skill>/scripts/new_project.py <workdir>/<slug> --title "<title>" [--vertical]`.
2. Write `script.txt`: one caption line per line, following `references/ideas-and-scripts.md` (about 2.6 words/s;
   hook first, one mechanism step per line, a payoff that echoes the hook). For Vietnamese scripts, strictly follow
   `references/vietnamese-natural-writing.md` (consistent xưng hô for the chosen age group, zero AI clichés, NFC
   Unicode, kiểu mới tone marks `hoà, thuỷ`). Check the key facts.
3. Run `python <skill>/scripts/check_script.py <project> --target <seconds>` and (for Vietnamese)
   `python <skill>/scripts/check_ai_tells.py <project>/script.txt --fix-nfc`, fixing every note until clean.
4. **Default voiceover (VieNeu-TTS)**: Unless the user specifies another voice or wants to upload/record their own, generate the voiceover immediately using **VieNeu-TTS** (when installed at `~/VieNeu-TTS-3.8.3`) with default `--voice "Hải Đăng"` and `--speed 1.2`:
   ```bash
   "$HOME/VieNeu-TTS-3.8.3/.venv/bin/python" "$HOME/VieNeu-TTS-3.8.3/scripts/vieneu_cli.py" \
     --text-file <project>/script.txt \
     --out <project>/build/vieneu_voice.wav \
     --voice "Hải Đăng" \
     --speed 1.2
   ```
   Then go straight to Stage 4.1 (`voice_in.py "<project>/build/vieneu_voice.wav" <project> --target <seconds>`) and build the video.
   *(Cross-machine fallback: if VieNeu-TTS is not installed on the current machine, use `free_voice.py` with `vi-VN-NamMinhNeural` or ask the user for an ElevenLabs/recorded audio file per `references/voiceover.md`.)*

## Stage 4: Build the video (after the voiceover arrives)

Work through to the end without stopping unless something needs the user (wrong file, a fact you can't settle).
Tell them roughly how long it will take: about 20-40 minutes of building and checking, plus 4-5 minutes of
rendering per 30 s.

### 4.1 Voiceover → word timing
Find the file (a path in the message, the project folder, or the newest audio in Downloads; see
`references/voiceover.md`; ask if unsure). Then:
`python <skill>/scripts/voice_in.py "<file>" [more files] <project> --target <seconds>`
It trims the silence at the ends, writes `build/voice.mp3` and `build/words.json`, and prints a line table with
start/end times and the video length. Handle its notes as `references/voiceover.md` describes. Below 60 % match
(exit code 3) means the wrong file or different words, so ask before continuing.

### 4.2 Plan the shots
Read `references/scene-building.md` (all of it, the first time in a session) and open the example closest to the
topic. From the line table, write the shot list in `shot.html`: `LIB` (named camera setups) and `PLAN`
(`{ at: WF('word') or [line, word], ...LIB.name }`), one shot per line as the base, 1.8-4.5 s each. Tie every
event to a word: `const T_X = WT(line, word)`.

### 4.3 Build the world
Replace the starter's ROOM, HERO and INSIDE sections with the video's own: real dimensions, bevelled edges,
procedural materials with roughness and bump variation, one motivated key light, practical lights inside
objects, effects that obey the geometry, and corner labels (TAGS) for names and for honest scale and speed. Write
the SFX events and the music cue. Build in passes and check stills after each (sets → light → effects → camera).
Keep `references/lessons.md` in mind; it lists every trap already hit (NaN black frames, glows blurred by depth of field, etc.).

### 4.4 Look before rendering
You can't watch playback or hear audio, so verify with stills, contact sheets and numbers:
- Stills of every shot: `node <skill>/engine/render.mjs <project> --scale 0.5 --stills <t1,t2,...> --tag a_`, then
  `python <skill>/scripts/sheet.py <project> --tag a_`, and open the sheet. List everything fake, empty, dark,
  blown out, clipped, off-cue or confusing. Fix it, then repeat with the next tag. Also take stills at the exact time
  of each key word to confirm the event is on screen while it is said.
- Draft render (`--scale 0.5`, about 4x faster) plus `sheet.py --video build/video_draft.mp4 --every 1` to check
  motion and timing.
- Send the user one contact sheet with a one-line summary midway, then keep going without waiting.

### 4.5 Render, sound, deliver
- `node <skill>/engine/render.mjs <project>` in the background (full 1080p → `build/video.mp4`).
- `node <skill>/engine/audio.mjs <project>` → `<project>/final.mp4` (SFX + music + voice, ducking, -14 LUFS).
- `python <skill>/scripts/deliver.py <project>` checks size, length, loudness, writes `build/sheet_final.jpg`, and
  makes `final_small.mp4` if the file is over 30 MB. Look at the final sheet.
- Send the video (`final_small.mp4` if it exists, else `final.mp4`) after completing Stage 4.6.

### 4.6 Post-render QA review (Hậu kiểm chất lượng video)
Before delivering, run `python <skill>/scripts/qa_review.py <project>` to inspect the actual final MP4 (`final_small.mp4` or `final.mp4`), verify zero mid-video black frames, check video/audio streams and dB levels, and generate `build/sheet_qa.jpg`. Open `build/sheet_qa.jpg` and score the **6-point QA Checklist**:
1. **Hình ảnh & Ánh sáng:** Không có khung hình đen (`blackdetect = 0`), không cháy sáng hay nhấp nháy.
2. **Bố cục & Vật thể:** Không bị che khuất bởi cây/tường/mây, camera không xuyên vật thể.
3. **Chữ & Phụ đề:** Phụ đề tiếng Việt (Unicode NFC, dấu thanh kiểu mới) rõ nét, không đè lên nhãn góc (`TAGS`).
4. **Chuyển động & Nhịp cắt:** Cảnh chuyển khớp nhịp nghỉ lời thoại, đúng trọng tâm vật thể đang nói.
5. **Nén & Kỹ thuật:** Đủ 1080p, 30 fps, có cả video + audio stream, bản chia sẻ ≤ 30 MB.
6. **Âm thanh (báo cáo trung thực):** Vì agent không nghe trực tiếp được âm thanh, luôn báo cáo thông số `mean`/`max` dB và mời người dùng nghe kiểm tra giọng đọc (không nuốt từ, nhạc nền không lấn giọng).

Reply with a table of time → line → what's on screen, what was simplified or exaggerated (and how the labels say so), QA checklist results, honest weak spots, and how to change things (a shot, the voice, a label). Offer tweaks or the next idea from the list.

## Rules

- **The picture follows the voice.** Never speed up, pitch-shift or edit the recording; only the silence at the ends
  is trimmed. A new recording re-times everything automatically (the starter derives all times from words.json).
- **Real and honest.** Real sizes and real behaviour; simplify numbers, never the physics. Say in a corner label
  when something is enlarged or slowed down. Check facts before scripting; never repeat a myth as fact.
- **Original objects.** Generic, unbranded products: no logos, trademarks or a specific company's design. No
  realistic human characters (this look has none). Don't copy another channel's video.
- **Look before every long render**, and report what you checked; say plainly what you couldn't check (you can't
  hear the mix).
- Keep everything for a video in its project folder: `script.txt`, `shot.html`, `build/` (voice, words, stills,
  renders), `final.mp4`.

## Commands

| step | command (run from anywhere) |
|---|---|
| new project | `python <skill>/scripts/new_project.py <P> --title "..." [--from starter\|microwave\|wifi] [--vertical]` |
| check script | `python <skill>/scripts/check_script.py <P> --target 30` |
| uploaded voice | `python <skill>/scripts/voice_in.py <audio> [audio2 ...] <P> --target 30 [--use-transcript]` |
| free voice | `python <skill>/scripts/free_voice.py <P> [--voice en-US-AndrewNeural] [--rate +5%]` |
| stills | `node <skill>/engine/render.mjs <P> --scale 0.5 --stills 1,4.5,9 --tag a_` |
| contact sheet | `python <skill>/scripts/sheet.py <P> --tag a_` or `--video build/video_draft.mp4 --every 1` |
| draft / full render | `node <skill>/engine/render.mjs <P> --scale 0.5` / `node <skill>/engine/render.mjs <P>` |
| debug camera | `node <skill>/engine/render.mjs <P> --scale 0.5 --stills 5 --query "cam=x,y,z,lx,ly,lz"` |
| sound + mux | `node <skill>/engine/audio.mjs <P>` |
| check + small copy | `python <skill>/scripts/deliver.py <P>` |
| post-render QA | `python <skill>/scripts/qa_review.py <P>` |

## Files in this skill

| path | what it is |
|---|---|
| `templates/starter.html` | the skeleton every video starts from: voice timing, sunlit room with window light, placeholder hero, inside world, shot system, post chain, captions, labels, SFX/music hooks |
| `examples/microwave/`, `examples/wifi/` | two finished scenes (`shot.html`) with their `words.json`; copy parts freely |
| `engine/render.mjs`, `engine/audio.mjs` | frame-exact renderer (Edge/Chrome + GPU → MP4) and procedural SFX/music/voice mixer |
| `scripts/voice_in.py` | uploaded voiceover → trimmed `voice.mp3` + per-word `words.json` (offline Parakeet timing) |
| `scripts/free_voice.py` | free Edge neural TTS voice with exact word timing |
| `scripts/check_script.py`, `check_ai_tells.py`, `new_project.py`, `sheet.py`, `deliver.py`, `qa_review.py`, `setup.ps1`, `setup.sh` | helpers above |
| `references/ideas-and-scripts.md` | what makes a good topic, the 10-idea format, audience age groups, script length and structure |
| `references/vietnamese-natural-writing.md` | embedded `viet-tu-nhien` rules: natural Vietnamese tone, anti-AI filters, NFC Unicode, kiểu mới tone marks |
| `references/voiceover.md` | VieNeu-TTS default, ElevenLabs settings, recording tips, finding the upload, reading voice_in's output |
| `references/scene-building.md` | building sets, light, effects, camera, labels, sound; the check loop; render speed |
| `references/lessons.md` | traps already hit and their fixes |

---
**Author:** Mr Dương - Basancorp · **Version:** 1.1.0 · **License:** MIT
