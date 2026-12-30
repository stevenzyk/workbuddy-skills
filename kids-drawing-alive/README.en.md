# kids-drawing-alive

[← Back to workbuddy-skills](../README.md) · [中文](README.md) | English

**Kids Drawing Alive / 童画魔法师：让宝贝画作动起来** — A WorkBuddy skill package (compatible with Agent Skill conventions) that brings children's drawings to life locally with zero paid API keys.

Upload a child's drawing to generate a **15–30s HD animated storybook video (MP4)** featuring multi-actor motion, a unique procedural soundtrack derived from the drawing's colors, 5 narration voices with synced subtitles, a **companion cover poster (PNG)**, and **2 ready-to-share social captions**.

---

## Key Features (v1.1.0)

- **100% Local Visuals & Music (Zero Paid API Keys)**: Image processing, 2D character animation, procedural music synthesis, and video encoding run locally. Kids' drawings stay on-device.
- **Multi-Actor Independent Animation**: Supports `walk_right` / `walk_left`, `hop`, `fly`, `spin_glow`, `drift`, `sway`, and `wave` with automatic background inpainting.
- **Unique Color-Derived Soundtrack**: Pure-NumPy procedural composer generates copyright-free music-box / marimba / electric-piano tracks with automatic voiceover ducking.
- **5 Voices + True Bilingual Routing + Offline Fallback**: Includes Story Sister, Child, Warm Mom, Grandpa, and Bilingual Teacher (`zh-CN-XiaoxiaoMultilingualNeural` + `en-US-AnaNeural` for ASCII-only English lines) with `edge-tts>=7.0.0`, per-line timeout/retry, transparent partial-failure reporting, and graceful offline music+subtitle fallback.
- **Cross-Platform Hardening & Clean Packager**:
  - `env_check.py` reuses system `ffmpeg` (skips forcing `imageio-ffmpeg`), treats `edge-tts` as optional, and adds Tsinghua mirror fallback + PEP 668 guidance;
  - `visual_engine.py` adds modern macOS (`AssetsV2` PingFang) and Linux `fc-match` CJK font probing with explicit missing-font warnings;
  - `tools/package_and_verify.py` validates encoding, frontmatter, syntax, and outputs a clean `dist/kids-drawing-alive-v1.1.0.zip`.

---

## Preview

![Demo Picture-Book Poster](docs/images/demo_poster.png)

---

## Repository Structure

```text
kids-drawing-alive/
├── SKILL.md                           # Core skill entry (WorkBuddy spec, v1.1.0)
├── requirements.txt                   # Core + optional edge-tts>=7.0.0 dependencies
├── docs/
│   └── images/
│       └── demo_poster.png            # Companion cover poster preview
├── scripts/
│   ├── env_check.py                   # Dependency checker (system ffmpeg reuse & mirror fallback)
│   ├── music_composer.py              # Procedural color-derived soundtrack & ducking mixer
│   ├── render_drawing.py              # Main CLI pipeline entrypoint
│   ├── visual_engine.py               # Multi-actor animation, poster & CJK font renderer
│   └── voice_synth.py                 # 5 voices, bilingual routing, timeout/retry & fallback
├── tools/
│   └── package_and_verify.py          # Stdlib integrity validator & clean marketplace ZIP builder
├── LICENSE                            # Apache License 2.0
├── README.md                          # Chinese README
└── README.en.md                       # English README
```

---

## Installation & Usage

1. **Validate and package into a clean marketplace `.zip`**:
   ```bash
   python3 kids-drawing-alive/tools/package_and_verify.py
   ```
   Upload `kids-drawing-alive/dist/kids-drawing-alive-v1.1.0.zip` via WorkBuddy **Add Skill → Upload Skill**.
2. **Example prompts**:
   - *"Bring my kid's crayon drawing to life as a 9:16 animated storybook video with music and poster"*
   - *"Turn this 5-year-old's drawing into a short animated video with warm narration and social captions"*
   - *"Animate this children's painting with bilingual Chinese-English narration and picture-book subtitles"*

### Companion Family Skill

- **[fairy-tale-picture-book](../fairy-tale-picture-book/README.en.md)** *(free, Apache-2.0)*: Also by **Steven的能量场** — turn portraits, family photos, or pet photos into consistent multi-page fairy tale storybooks with shareable audio HTML, 3:4 social poster, and printable PDF.

---

## Privacy & License

- **Privacy**: Uploaded drawings are processed locally for video/poster generation only; optional child name/age profiles are stored at `~/.workbuddy/data/kids-drawing-alive/profile.json`.
- **Author**: Steven的能量场 (Skill `v1.1.0`)
- **License**: Licensed under the [Apache License 2.0](LICENSE).
