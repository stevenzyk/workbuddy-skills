#!/usr/bin/env python3
"""
Voiceover synthesizer using Microsoft Edge Neural TTS (edge-tts, free, no API key).
Supports multiple warm child-friendly voices, bilingual voice routing,
per-line timeout/retry, and graceful offline fallback.
"""

from __future__ import annotations

import asyncio
import json
import subprocess
import time
from pathlib import Path

VOICE_PROFILES = {
    "child": {
        "voice": "zh-CN-XiaoshuangNeural",
        "rate": "+0%",
        "pitch": "+4Hz",
        "label": "童声小伙伴",
    },
    "warm_mom": {
        "voice": "zh-CN-XiaoxiaoNeural",
        "rate": "-4%",
        "pitch": "+0Hz",
        "label": "温柔妈妈",
    },
    "story_sister": {
        "voice": "zh-CN-XiaoyiNeural",
        "rate": "-2%",
        "pitch": "+2Hz",
        "label": "绘本姐姐",
    },
    "grandpa": {
        "voice": "zh-CN-YunxiNeural",
        "rate": "-8%",
        "pitch": "-4Hz",
        "label": "故事爷爷",
    },
    "bilingual": {
        "voice": "zh-CN-XiaoxiaoMultilingualNeural",
        "voice_en": "en-US-AnaNeural",
        "fallback_voice": "zh-CN-XiaoxiaoNeural",
        "rate": "-4%",
        "pitch": "+0Hz",
        "label": "双语老师",
    },
}


def has_cjk(text: str) -> bool:
    """Return True if text contains any CJK Unified Ideograph."""
    return any("\u4e00" <= ch <= "\u9fff" for ch in text)


def select_voice_id(text: str, profile: dict) -> str:
    """Route ASCII-only lines to voice_en for bilingual mode; otherwise use primary voice."""
    if profile.get("voice_en") and not has_cjk(text):
        return str(profile["voice_en"])
    return str(profile["voice"])


def _probe_audio_duration(audio_path: str, ffmpeg_exe: str) -> float | None:
    """Measure exact duration of an audio file using ffmpeg stderr parsing."""
    try:
        res = subprocess.run(
            [ffmpeg_exe, "-i", str(audio_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=10,
        )
        for line in res.stderr.splitlines():
            if "Duration:" in line:
                part = line.split("Duration:", 1)[1].split(",", 1)[0].strip()
                h, m, s = part.split(":")
                return int(h) * 3600 + int(m) * 60 + float(s)
    except Exception:
        pass
    return None


def _estimate_reading_duration(text: str) -> float:
    """Fallback natural reading duration in seconds when offline."""
    clean = text.strip()
    if not clean:
        return 2.0
    cjk_count = sum(1 for ch in clean if "\u4e00" <= ch <= "\u9fff")
    other_count = len(clean) - cjk_count
    est = cjk_count * 0.28 + other_count * 0.08 + 0.9
    return max(2.2, min(7.5, est))


async def _synth_one_edge_tts(
    text: str,
    out_mp3: Path,
    voice_id: str,
    rate: str,
    pitch: str,
    timeout_sec: float = 25.0,
) -> bool:
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice_id, rate=rate, pitch=pitch)
    await asyncio.wait_for(communicate.save(str(out_mp3)), timeout=timeout_sec)
    return out_mp3.exists() and out_mp3.stat().st_size > 200


def _synth_line_with_retry(
    text: str,
    out_mp3: Path,
    profile: dict,
    timeout_sec: float = 25.0,
) -> tuple[bool, str | None]:
    """Synthesize a single line with timeout and 1 retry (falling back voice if configured)."""
    primary_voice = select_voice_id(text, profile)
    fallback_voice = profile.get("fallback_voice")
    voices_to_try = [primary_voice]
    if fallback_voice and fallback_voice != primary_voice:
        voices_to_try.append(str(fallback_voice))
    else:
        voices_to_try.append(primary_voice)

    last_err: str | None = None
    for attempt, voice_id in enumerate(voices_to_try):
        try:
            ok = asyncio.run(
                _synth_one_edge_tts(
                    text=text,
                    out_mp3=out_mp3,
                    voice_id=voice_id,
                    rate=profile["rate"],
                    pitch=profile["pitch"],
                    timeout_sec=timeout_sec,
                )
            )
            if ok:
                return True, None
            last_err = f"empty audio returned for voice {voice_id}"
        except Exception as exc:
            last_err = f"{type(exc).__name__}: {exc}"
        if attempt == 0:
            time.sleep(0.8)
    return False, last_err


def synthesize_narration_lines(
    lines: list[str],
    voice_style: str,
    temp_dir: Path,
    ffmpeg_exe: str,
    intro_delay: float = 2.2,
    line_gap: float = 0.55,
    enable_tts: bool = True,
) -> dict:
    """
    Synthesize each narration line individually so subtitles align with exact speech timing.
    Tracks partial failures explicitly and falls back to music+subtitle mode if offline.
    """
    profile = VOICE_PROFILES.get(voice_style, VOICE_PROFILES["story_sister"])
    segments = []
    cursor = intro_delay
    tts_used = False
    failed_lines: list[int] = []
    errors: list[str] = []

    for idx, raw_line in enumerate(lines):
        text = raw_line.strip()
        if not text:
            continue
        mp3_path = temp_dir / f"narration_{idx}.mp3"
        dur = None
        audio_path = None

        if enable_tts:
            ok, err = _synth_line_with_retry(text=text, out_mp3=mp3_path, profile=profile)
            if ok:
                dur = _probe_audio_duration(str(mp3_path), ffmpeg_exe)
                if dur is not None and dur > 0.1:
                    audio_path = str(mp3_path)
                    tts_used = True
                else:
                    failed_lines.append(idx)
                    errors.append(f"line {idx}: unable to probe synthesized audio duration")
            else:
                failed_lines.append(idx)
                errors.append(f"line {idx}: {err or 'unknown TTS failure'}")

        if dur is None or dur <= 0.1:
            dur = _estimate_reading_duration(text)

        start_t = cursor
        end_t = start_t + dur
        segments.append(
            {
                "index": idx,
                "text": text,
                "start": round(start_t, 3),
                "end": round(end_t, 3),
                "duration": round(dur, 3),
                "audio_path": audio_path,
            }
        )
        cursor = end_t + line_gap

    tts_partial = tts_used and bool(failed_lines)
    tts_error = "; ".join(errors) if errors else None

    return {
        "voice_style": voice_style,
        "voice_label": profile["label"],
        "tts_used": tts_used,
        "tts_partial": tts_partial,
        "failed_lines": failed_lines,
        "tts_error": tts_error,
        "segments": segments,
        "narration_end": round(cursor, 3),
    }


if __name__ == "__main__":
    print(json.dumps(VOICE_PROFILES, ensure_ascii=False, indent=2))
