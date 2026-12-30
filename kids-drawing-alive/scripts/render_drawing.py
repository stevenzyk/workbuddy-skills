#!/usr/bin/env python3
"""
Main CLI entrypoint for the kids-drawing-alive WorkBuddy Skill.
Orchestrates:
1. Voiceover synthesis (edge-tts with offline fallback)
2. Unique procedural soundtrack composition derived from the drawing's colors & mood
3. Automatic BGM ducking & stereo audio mixing
4. High-res picture-book cover poster generation (PNG)
5. 30fps animated video rendering (MP4)
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
import tempfile
from pathlib import Path

# Ensure sibling scripts are importable regardless of current working directory
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from env_check import check_dependencies, find_ffmpeg
from music_composer import compose_drawing_soundtrack, mix_bgm_and_voice_segments
from visual_engine import generate_poster, render_animated_video
from voice_synth import synthesize_narration_lines


def _safe_filename(name: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|\r\n]+', "_", name).strip(" ._")
    return cleaned[:40] if cleaned else "kids_drawing"


def _load_config(config_arg: str) -> dict:
    p = Path(config_arg)
    if p.exists() and p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return json.loads(config_arg)


def run_pipeline(image_path: str, config: dict, output_dir: str) -> dict:
    img_p = Path(image_path).resolve()
    if not img_p.exists():
        raise FileNotFoundError(f"找不到画作文件: {img_p}")

    ffmpeg_exe = find_ffmpeg()
    if not ffmpeg_exe:
        dep_status = check_dependencies(auto_install=True)
        ffmpeg_exe = dep_status.get("ffmpeg")
        if not ffmpeg_exe:
            raise RuntimeError("未找到可用的 FFmpeg，请先运行 env_check.py --install 安装依赖。")

    out_dir = Path(output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    title = str(config.get("title") or "宝贝的魔法画作").strip()
    lines = [str(x).strip() for x in config.get("lines", []) if str(x).strip()]
    if not lines:
        lines = ["每一笔色彩里，都藏着一个闪闪发光的童话世界。"]

    tagline = str(config.get("tagline") or lines[0]).strip()
    child_name = str(config.get("child_name") or "").strip()
    child_age = str(config.get("child_age") or "").strip()
    creation_date = str(config.get("creation_date") or datetime.date.today().strftime("%Y.%m.%d")).strip()

    skin = str(config.get("skin") or "watercolor").strip()
    effect = str(config.get("effect") or "stars").strip()
    mood = str(config.get("mood") or "happy").strip()
    motion = str(config.get("motion") or "gentle").strip()
    voice = str(config.get("voice") or "story_sister").strip()
    aspect_ratio = str(config.get("aspect_ratio") or "9:16").strip()
    enable_tts = bool(config.get("enable_tts", True))
    actors_cfg = config.get("actors") if isinstance(config.get("actors"), list) else None

    safe_prefix = _safe_filename(title)
    out_mp4 = out_dir / f"{safe_prefix}_动态绘本.mp4"
    out_poster = out_dir / f"{safe_prefix}_绘本海报.png"

    with tempfile.TemporaryDirectory(prefix="kids_drawing_") as tmp:
        tmp_dir = Path(tmp)

        # 1. Voiceover & subtitle timing
        voice_res = synthesize_narration_lines(
            lines=lines,
            voice_style=voice,
            temp_dir=tmp_dir,
            ffmpeg_exe=ffmpeg_exe,
            intro_delay=2.1,
            line_gap=0.55,
            enable_tts=enable_tts,
        )

        # Total duration = narration end + 3.6s end card (minimum 12s)
        total_duration = max(12.0, voice_res["narration_end"] + 3.6)

        # 2. Compose unique drawing-derived soundtrack
        bgm_wav = tmp_dir / "bgm.wav"
        music_res = compose_drawing_soundtrack(
            image_path=str(img_p),
            duration_sec=total_duration,
            mood=mood,
            output_wav=str(bgm_wav),
        )

        # 3. Mix BGM + voiceover with smooth ducking
        mixed_wav = tmp_dir / "mixed.wav"
        mix_bgm_and_voice_segments(
            bgm_wav=str(bgm_wav),
            voice_segments=voice_res["segments"],
            total_duration=total_duration,
            output_wav=str(mixed_wav),
            ffmpeg_exe=ffmpeg_exe,
            temp_dir=tmp_dir,
        )

        # 4. Generate companion picture-book cover poster
        generate_poster(
            image_path=str(img_p),
            output_png=str(out_poster),
            title=title,
            tagline=tagline,
            child_name=child_name,
            child_age=child_age,
            creation_date=creation_date,
            skin_name=skin,
            aspect_ratio=aspect_ratio,
        )

        # 5. Render 30fps animated MP4
        video_res = render_animated_video(
            image_path=str(img_p),
            mixed_audio_wav=str(mixed_wav),
            segments=voice_res["segments"],
            total_duration=total_duration,
            output_mp4=str(out_mp4),
            ffmpeg_exe=ffmpeg_exe,
            title=title,
            child_name=child_name,
            child_age=child_age,
            creation_date=creation_date,
            skin_name=skin,
            particle_effect=effect,
            motion_style=motion,
            aspect_ratio=aspect_ratio,
            actors_cfg=actors_cfg,
        )

    return {
        "ok": True,
        "video_path": str(out_mp4),
        "poster_path": str(out_poster),
        "duration_sec": round(total_duration, 2),
        "aspect_ratio": aspect_ratio,
        "skin": skin,
        "effect": effect,
        "animated_actors": video_res.get("animated_actors", []),
        "voice": {
            "style": voice_res["voice_style"],
            "label": voice_res["voice_label"],
            "tts_used": voice_res["tts_used"],
            "tts_partial": voice_res.get("tts_partial", False),
            "failed_lines": voice_res.get("failed_lines", []),
            "fallback_reason": voice_res["tts_error"] or None,
        },
        "music": {
            "mood": music_res["mood"],
            "key": music_res["key"],
            "bpm": music_res["bpm"],
            "timbre": music_res["timbre"],
        },
        "subtitle_count": len(voice_res["segments"]),
    }


def main():
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            try:
                _stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(description="让小朋友的画作动起来 — 本地动态绘本渲染引擎")
    parser.add_argument("--image", required=True, help="儿童画作图片路径（JPG/PNG/WEBP）")
    parser.add_argument("--config", required=True, help="JSON 配置文件路径或 JSON 字符串")
    parser.add_argument("--output-dir", default="./output", help="输出目录（默认 ./output）")
    args = parser.parse_args()

    try:
        cfg = _load_config(args.config)
        result = run_pipeline(args.image, cfg, args.output_dir)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
