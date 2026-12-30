# fairy-tale-picture-book

[← Back to workbuddy-skills](../README.md) · [中文](README.md) | English

**Fairy Tale Picture Book (Photo-Customized) / 童话故事绘本（照片定制）** — A WorkBuddy skill package (compatible with Agent Skill conventions) for creating personalized fairy tale picture books from uploaded photos.

Turn an uploaded portrait or group photo into the protagonist(s) of an original fairy tale, craft a complete page-by-page script, generate style-consistent illustrations across every spread, and deliver both an **interactive HTML e-book** and a **print-ready PDF**.

---

## Key Features (v2.7.0)

- **Zero-Friction Start: Text-Only Trial, Pet Protagonists & Photo Customization**
  - Supports single protagonists, multi-character families (1–4 characters), and **pet protagonists** (`species: "pet"`).
  - Start in **no-photo text-only trial mode** if no photo is ready; explicit local-only privacy promise for uploaded photos.
- **Low-Credit 6-Page Trial & Series Character Persistence**
  - Adds **4- and 6-page trial sizes** (~5–6 images total) across 23 supported page counts (`4–72` pages).
  - Saves approved character cards and `ref_look_*.png` sheets under `~/.workbuddy/data/fairy-tale-picture-book/characters/` so sequels skip photo upload and reference regeneration.
- **End-to-End Cross-Page Consistency System**
  - Story Bible first, multi-tier reference reuse, positive whitelist prompting, indoor/outdoor physics validation, monotonic timeline checks, and 6-question fact-answer QA.
- **Shareable Audio HTML, 3:4 Social Poster & Print-Ready PDF**
  - **Audio HTML E-Book**: Mobile touch-swipe navigation plus pure-JS **Web Speech API read-along / bedtime autoplay** (zero credits, zero dependencies). Add `--embed-images` to output a single-file Base64 HTML safe for WeChat sharing.
  - **3:4 Social Poster**: Add `--export-poster` to render a `1080×1440` Xiaohongshu / Moments showcase card.
  - **Print-Ready PDF with CJK Font Probing & No-Pillow Fallback**: `scripts/build_pdf.py` adds macOS Supplemental, Hiragino, and Linux `fc-match :lang=zh` fallback with explicit missing-font warnings; without `Pillow`, `build_book.py` gracefully outputs the audio HTML (with CSS watermark crop).

---

## Showcase

Examples below are generated from a real 20-page family storybook (*Starlight Rescue Team*, Landscape 12", multi-character family cast) — all visuals are AI-painted illustrations:

### HTML E-Book Layout Preview

![HTML E-Book Layout Preview](docs/images/demo_html_preview.jpg)

### Reference Sheet Reuse & Cross-Page Consistency

![Reference Sheet Reuse and Cross-Page Consistency](docs/images/demo_consistency.jpg)

---

## Repository Structure

```text
fairy-tale-picture-book/
├── SKILL.md                           # Core skill entry (WorkBuddy spec, v2.7.0): 4-step workflow & CLI triggers
├── assets/
│   └── picture_book_template.html     # Audio read-along, touch-swipe, CSS watermark crop & print HTML template
├── docs/
│   └── images/                        # Showcase images for README
│       ├── demo_html_preview.jpg
│       └── demo_consistency.jpg
├── references/
│   ├── story_prompts.md               # Literary standards, 3 tones, 6 Story Blueprints & story_plan.json schema
│   ├── consistency_rules.md           # Identity + Look decoupling, location anchors, physics & anti-lineup rules
│   └── qa_checklist.md                # Literary anti-alt-text check & 6-question fact-answer QA checklist
├── scripts/
│   ├── compile_prompts.py             # story_plan.json validator + zero-loss compiler (no-photo/pet/reuse support)
│   ├── build_book.py                  # Validator + audio HTML, single-file share HTML, poster & PDF builder
│   └── build_pdf.py                   # Pillow printable PDF (cross-platform CJK probing + kinsoku) & poster export
├── tools/
│   └── package_and_verify.py          # Stdlib integrity validator & clean marketplace ZIP packager
├── LICENSE                            # Apache License 2.0
├── README.md                          # Chinese README
└── README.en.md                       # English README
```

---

## Book Specifications

### 1. Illustration Styles

| Style | Characteristics |
|-------|----------------|
| **Soft Watercolor** *(default)* | Gentle pastel palette, hand-painted texture, dreamy and warm classic storybook feel |
| **Bright Cartoon** | Clean bold outlines, vibrant saturated colors, cute rounded shapes for younger kids |
| **Realistic Illustration** | Soft natural lighting, rich textures, higher portrait likeness fidelity |
| **Beautiful Storybook** | Delicate painterly strokes, soft dreamy lighting, warm emotional mood |

### 2. Print Sizes & Frame-Matched Aspect Ratios

| Size Name | `size` Arg | Print Dimensions | Cover / Back Aspect Ratio | Body Art Aspect Ratio (78% Frame) |
|-----------|------------|------------------|---------------------------|-----------------------------------|
| **Square 8"** *(default)* | `square8` | ~203mm × 203mm | `1:1` | `4:3` *(prevents foot clipping)* |
| **Square 10"** | `square10` | ~254mm × 254mm | `1:1` | `4:3` *(prevents foot clipping)* |
| **Landscape 12"** | `landscape12` | ~305mm × 229mm | `4:3` or `3:2` | `16:9` or `3:2` |
| **Portrait 12"** | `portrait12` | ~229mm × 305mm | `3:4` or `2:3` | `1:1` or `4:3` |

### 3. Page Counts (Sides)

- **Supported values**: `4 / 6 / 8 / 10 / 12 / 14 / 16 / 18 / 20 / 22 / 24 / 28 / 32 / 36 / 40 / 44 / 48 / 52 / 56 / 60 / 64 / 68 / 72` pages (**6** recommended for first trial, **12** default for full book).
- **Page breakdown**: Total pages = Front Cover (`1`) + Story Body (`Total - 2`) + Back Cover (`1`).
- **File naming**: `page_01_cover.png` for the front cover, followed by `page_02.png`, `page_03.png`, ... for body pages (the back cover can use the warm gradient template or a dedicated image).

---

## Workflow

The skill follows a strict four-step closed loop balancing literary warmth and cross-model determinism:

1. **Quick Presets & Photo Pre-Check (No-Photo Trial, Pets & Character Reuse)**
   - Offers **6-page trial / 12-page full / 16-page keepsake print** presets with transparent image-count estimates; accepts text-only starts without photos and checks `~/.workbuddy/data/fairy-tale-picture-book/characters/` for reusable series characters.
2. **[Checkpoint 1] Combined Profile, Look & Literary Script Confirmation → `compile_prompts.py`**
   - Writes `story_plan.json` (with optional `no_photo_mode`, `species: "pet"`, and `reuse_existing_ref`) and runs `scripts/compile_prompts.py` to output `prompts_manifest.md` + `book.json`.
3. **[Checkpoint 2] Approve Standing Look Sheets + Sample Pages → Batch Generation**
   - Reuses saved references or generates new Look sheets + cover & Page 1 samples for user sign-off, then generates remaining pages with 6-question fact-answer QA.
4. **Automated Validation, Full-Format Export & Character Archiving**
   - Runs `scripts/build_book.py` to validate and export the audio HTML e-book, single-file WeChat HTML, 3:4 social poster, and printable PDF (gracefully falling back to stdlib HTML if Pillow is missing), then archives character sheets for sequels.

---

## Installation & Usage

### Use as a WorkBuddy Skill

1. **Option A: Build clean marketplace `.zip` and upload**:
   ```bash
   python3 fairy-tale-picture-book/tools/package_and_verify.py
   ```
   Upload `fairy-tale-picture-book/dist/fairy-tale-picture-book-v2.7.0.zip` via WorkBuddy **Add Skill → Upload Skill**.
2. **Option B: Copy into WorkBuddy skills directory**:
   ```bash
   git clone https://github.com/stevenzyk/workbuddy-skills.git
   cp -r workbuddy-skills/fairy-tale-picture-book ~/.workbuddy/skills/fairy-tale-picture-book
   ```
3. **Trigger in conversation**:
   - *"Make a quick 6-page trial bedtime book about a brave 3-year-old boy—no photo yet, start from text"*
   - *"Turn this family photo into a 12-page watercolor family beach storybook with shareable audio HTML and PDF"*
   - *"Create a bedtime tooth-brushing picture book from this toddler photo in playful rhyming tone"*

### Run the Compiler, Builder & PDF Scripts Standalone

**Optional Prerequisite** (required for direct PDF & 3:4 poster output; audio HTML works with stdlib only):
```bash
pip install Pillow
```

**Full Deterministic Pipeline (`story_plan.json` → `prompts_manifest.md` + `book.json` → HTML + Share HTML + Poster + PDF)**:
```bash
# 1. Validate story_plan.json, compile zero-loss ImageGen prompts, and auto-generate book.json
python scripts/compile_prompts.py --plan ./book/story_plan.json

# 2. Validate page count & disk images after image generation
python scripts/build_book.py --book ./book/book.json --check-only

# 3. Generate audio HTML + WeChat single-file HTML + 3:4 poster + printable PDF (use --dpi 300 --bleed 3 for printing)
python scripts/build_book.py --book ./book/book.json --out-dir ./book --dpi 150 --crop-watermark --embed-images --export-poster
```

**Legacy Mode: Stitch an image directory directly into a PDF (automatically excludes `ref_*` sheets)**:
```bash
# Square 8" (203mm × 203mm, 150dpi)
python scripts/build_pdf.py ./book ./book_8inch.pdf --size square8

# Landscape 12" (305mm × 229mm, 150dpi) with watermark crop & auto warm-gradient back cover
python scripts/build_pdf.py ./book ./book_12inch.pdf 305 229 150 --crop-watermark --blank-back
```

---

## Maintenance Guidelines

When iterating on or extending this skill, follow the **"Separate Rules from Story Content"** and **Deterministic Code Guardrails** principles:

- **`SKILL.md`**: Keep lean with the 4-step workflow, 2 user checkpoints, and CLI commands.
- **`scripts/compile_prompts.py` & `scripts/build_book.py`**: Handle prompt assembly, barefoot shoe stripping, monotonic timeline checks, aspect-ratio matching, embedded audio HTML export, and graceful no-Pillow fallback deterministically in Python.
- **`references/`**: Maintain literary gold standards, story blueprints, Identity + `Look` rules, and fact-answer QA checklists.

---

## Privacy & License

- **Companion Family Skill**: Want to animate your child's everyday crayon or watercolor drawings into short MP4 videos with unique procedural music and narration? Pair this with **[kids-drawing-alive](../kids-drawing-alive/README.en.md)** by the same author.
- **Privacy & Portraits**: User-uploaded personal photos must be used strictly for creating the requested picture book and never shared externally; saved character profiles stay strictly local under `~/.workbuddy/data/fairy-tale-picture-book/characters/`.
- **Author**: Steven的能量场 (Skill `v2.7.0`)
- **License**: Licensed under the [Apache License 2.0](LICENSE).
