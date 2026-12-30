#!/usr/bin/env python3
"""
Procedural Music Composer for Children's Drawings.
Generates a unique, copyright-free polyphonic stereo soundtrack derived from
the drawing's color palette, brightness, saturation, and AI-analyzed mood.
Also provides smooth voiceover-ducking audio mixing.
"""

from __future__ import annotations

import hashlib
import math
import subprocess
import wave
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image

SAMPLE_RATE = 44100

# Mood presets: (scale_intervals, chord_progression_degrees, bpm_range, timbre)
MOOD_PRESETS = {
    "happy": {
        "scale": [0, 2, 4, 7, 9, 12, 14, 16, 19],  # Major pentatonic
        "chords": [(0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)],  # I - V - vi - IV
        "bpm": (106, 118),
        "timbre": "marimba",
    },
    "dreamy": {
        "scale": [0, 2, 4, 6, 7, 9, 11, 12, 14],  # Lydian dreamy
        "chords": [(0, 4, 7), (2, 6, 9), (4, 7, 11), (0, 4, 7)],  # I - II - iii - I
        "bpm": (82, 92),
        "timbre": "musicbox",
    },
    "warm": {
        "scale": [0, 2, 4, 5, 7, 9, 11, 12, 14],  # Warm major
        "chords": [(0, 4, 7), (5, 9, 12), (9, 12, 16), (7, 11, 14)],  # I - IV - vi - V
        "bpm": (88, 98),
        "timbre": "epiano",
    },
    "adventure": {
        "scale": [0, 2, 4, 7, 9, 12, 14, 16, 19],  # Bright adventurous pentatonic
        "chords": [(0, 4, 7), (5, 9, 12), (7, 11, 14), (0, 4, 7)],  # I - IV - V - I
        "bpm": (112, 124),
        "timbre": "marimba",
    },
    "ocean": {
        "scale": [0, 2, 4, 7, 9, 11, 12, 14, 16],  # Flowing major 7th feel
        "chords": [(0, 4, 7), (4, 7, 11), (5, 9, 12), (7, 11, 14)],  # I - iii - IV - V
        "bpm": (86, 96),
        "timbre": "musicbox",
    },
    "magic": {
        "scale": [0, 2, 4, 6, 7, 9, 12, 14, 18],  # Sparkly Lydian pentatonic
        "chords": [(0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14)],  # I - vi - IV - V
        "bpm": (94, 104),
        "timbre": "musicbox",
    },
}


def midi_to_freq(midi_note: float) -> float:
    return 440.0 * (2.0 ** ((midi_note - 69.0) / 12.0))


def analyze_drawing_music_dna(image_path: str) -> dict:
    """Extract deterministic musical DNA from the drawing's image data."""
    path = Path(image_path)
    raw_bytes = path.read_bytes()
    seed_int = int(hashlib.sha256(raw_bytes).hexdigest()[:8], 16)

    with Image.open(path) as img:
        small = img.convert("RGB").resize((96, 96), Image.Resampling.BILINEAR)
        arr = np.asarray(small, dtype=np.float32) / 255.0

    # Ignore near-white paper pixels when computing color character
    max_c = arr.max(axis=2)
    min_c = arr.min(axis=2)
    sat = np.where(max_c > 1e-5, (max_c - min_c) / np.maximum(max_c, 1e-5), 0.0)
    vivid_mask = (sat > 0.15) & (max_c > 0.12)

    if vivid_mask.sum() > 20:
        avg_brightness = float(max_c[vivid_mask].mean())
        avg_saturation = float(sat[vivid_mask].mean())
        r_mean = float(arr[:, :, 0][vivid_mask].mean())
        b_mean = float(arr[:, :, 2][vivid_mask].mean())
    else:
        avg_brightness = float(max_c.mean())
        avg_saturation = float(sat.mean())
        r_mean = float(arr[:, :, 0].mean())
        b_mean = float(arr[:, :, 2].mean())

    warmth = r_mean - b_mean  # > 0 warm, < 0 cool
    # Choose pleasant root MIDI note between C4 (60) and A4 (69)
    root_choices = [60, 62, 64, 65, 67, 69]
    root_midi = root_choices[seed_int % len(root_choices)]

    return {
        "seed": seed_int,
        "root_midi": root_midi,
        "brightness": avg_brightness,
        "saturation": avg_saturation,
        "warmth": warmth,
    }


def _synth_note(
    freq: float,
    duration: float,
    timbre: str,
    velocity: float = 0.7,
) -> np.ndarray:
    """Synthesize a single warm musical note."""
    n_samples = max(1, int(duration * SAMPLE_RATE))
    t = np.linspace(0.0, duration, n_samples, endpoint=False, dtype=np.float32)

    if timbre == "musicbox":
        # Bell-like celesta / music box with crystalline shimmer
        wave_sig = (
            1.00 * np.sin(2 * np.pi * freq * t)
            + 0.35 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 4.5)
            + 0.16 * np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-t * 7.0)
            + 0.08 * np.sin(2 * np.pi * freq * 5.0 * t) * np.exp(-t * 11.0)
        )
        attack = np.minimum(1.0, t / 0.008)
        decay = np.exp(-t * (2.6 / max(0.35, duration)))
        env = attack * decay
    elif timbre == "marimba":
        # Warm wooden marimba
        wave_sig = (
            1.00 * np.sin(2 * np.pi * freq * t)
            + 0.22 * np.sin(2 * np.pi * freq * 4.0 * t) * np.exp(-t * 14.0)
            + 0.08 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 6.0)
        )
        attack = np.minimum(1.0, t / 0.005)
        decay = np.exp(-t * (4.2 / max(0.3, duration)))
        env = attack * decay
    elif timbre == "epiano":
        # Cozy Rhodes-like electric piano
        tremolo = 1.0 + 0.04 * np.sin(2 * np.pi * 4.2 * t)
        wave_sig = (
            1.00 * np.sin(2 * np.pi * freq * t)
            + 0.28 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.8)
            + 0.10 * np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-t * 5.0)
        ) * tremolo
        attack = np.minimum(1.0, t / 0.015)
        decay = np.exp(-t * (1.7 / max(0.4, duration)))
        env = attack * decay
    elif timbre == "bass":
        # Soft warm plucked bass
        wave_sig = (
            1.00 * np.sin(2 * np.pi * freq * t)
            + 0.30 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 5.0)
        )
        attack = np.minimum(1.0, t / 0.012)
        decay = np.exp(-t * 3.2)
        env = attack * decay
    else:  # warm pad
        wave_sig = (
            0.70 * np.sin(2 * np.pi * freq * t)
            + 0.30 * np.sin(2 * np.pi * (freq * 1.003) * t)
            + 0.18 * np.sin(2 * np.pi * (freq * 2.0) * t)
        )
        attack = np.minimum(1.0, t / 0.35)
        release = np.minimum(1.0, np.maximum(0.0, (duration - t) / 0.4))
        env = attack * release

    # Gentle tail fade to avoid clicks
    fade_len = min(220, n_samples // 4)
    if fade_len > 1:
        env[-fade_len:] *= np.linspace(1.0, 0.0, fade_len, dtype=np.float32)

    return (wave_sig * env * velocity).astype(np.float32)


def _add_stereo(
    buf_l: np.ndarray,
    buf_r: np.ndarray,
    mono_sig: np.ndarray,
    start_sample: int,
    pan: float = 0.0,
) -> None:
    """Mix a mono signal into stereo buffers with pan (-1 left to +1 right)."""
    if start_sample >= len(buf_l):
        return
    end_sample = min(len(buf_l), start_sample + len(mono_sig))
    seg = mono_sig[: end_sample - start_sample]
    gain_l = math.sqrt(0.5 * (1.0 - max(-1.0, min(1.0, pan))))
    gain_r = math.sqrt(0.5 * (1.0 + max(-1.0, min(1.0, pan))))
    buf_l[start_sample:end_sample] += seg * gain_l
    buf_r[start_sample:end_sample] += seg * gain_r


def _apply_stereo_reverb(buf_l: np.ndarray, buf_r: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Lightweight warm multi-tap stereo reverb."""
    out_l = buf_l.copy()
    out_r = buf_r.copy()
    taps = [
        (int(0.031 * SAMPLE_RATE), 0.22, 0.14),
        (int(0.059 * SAMPLE_RATE), 0.14, 0.20),
        (int(0.097 * SAMPLE_RATE), 0.13, 0.11),
        (int(0.143 * SAMPLE_RATE), 0.09, 0.12),
    ]
    for delay, gl, gr in taps:
        if delay < len(buf_l):
            out_l[delay:] += buf_l[:-delay] * gl + buf_r[:-delay] * (gr * 0.4)
            out_r[delay:] += buf_r[:-delay] * gr + buf_l[:-delay] * (gl * 0.4)
    return out_l, out_r


def compose_drawing_soundtrack(
    image_path: str,
    duration_sec: float,
    mood: str,
    output_wav: str,
) -> dict:
    """
    Compose a unique stereo WAV soundtrack tailored to the drawing and mood.
    Returns metadata describing the generated music.
    """
    dna = analyze_drawing_music_dna(image_path)
    preset = MOOD_PRESETS.get(mood, MOOD_PRESETS["warm"])
    rng = np.random.default_rng(dna["seed"])

    bpm_low, bpm_high = preset["bpm"]
    bpm = bpm_low + (bpm_high - bpm_low) * min(1.0, max(0.0, dna["saturation"]))
    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4.0

    total_samples = int((duration_sec + 0.5) * SAMPLE_RATE)
    buf_l = np.zeros(total_samples, dtype=np.float32)
    buf_r = np.zeros(total_samples, dtype=np.float32)

    root = dna["root_midi"]
    scale = preset["scale"]
    chords = preset["chords"]
    lead_timbre = preset["timbre"]

    # Build a memorable 4-bar melodic motif (repeating with gentle variation)
    motif_steps = []
    cur_idx = int(rng.integers(0, 4))
    for step in range(16):  # 16 eighth-notes across 2 bars
        if step % 4 == 0:
            # Strong beat: favor chord/pentatonic anchor
            cur_idx = int(rng.choice([0, 2, 3, 4]))
            motif_steps.append((cur_idx, 1.0))
        else:
            r = float(rng.random())
            if r < 0.28:
                motif_steps.append((None, 0.0))  # musical breath/rest
            else:
                delta = int(rng.choice([-2, -1, 0, 1, 2]))
                cur_idx = max(0, min(len(scale) - 1, cur_idx + delta))
                motif_steps.append((cur_idx, 0.78))

    num_bars = int(math.ceil(duration_sec / bar_sec)) + 1
    for bar in range(num_bars):
        bar_start = bar * bar_sec
        if bar_start >= duration_sec:
            break
        chord = chords[bar % len(chords)]

        # 1. Warm pad chord bed
        for idx, semitone in enumerate(chord):
            freq = midi_to_freq(root - 12 + semitone)
            pad_sig = _synth_note(freq, bar_sec * 1.05, "pad", velocity=0.11)
            pan = -0.35 + idx * 0.35
            _add_stereo(buf_l, buf_r, pad_sig, int(bar_start * SAMPLE_RATE), pan=pan)

        # 2. Gentle bass on beats 1 and 3
        for beat_idx, semi in [(0, chord[0]), (2, chord[2] - 12 if chord[2] >= 7 else chord[0])]:
            t_pos = bar_start + beat_idx * beat_sec
            if t_pos < duration_sec:
                bass_sig = _synth_note(midi_to_freq(root - 24 + semi), beat_sec * 1.6, "bass", velocity=0.22)
                _add_stereo(buf_l, buf_r, bass_sig, int(t_pos * SAMPLE_RATE), pan=0.0)

        # 3. Delicate arpeggio accompaniment on eighth notes
        arp_pattern = [chord[0], chord[1], chord[2], chord[1], chord[0] + 12, chord[2], chord[1], chord[2]]
        for eighth in range(8):
            t_pos = bar_start + eighth * (beat_sec * 0.5)
            if t_pos >= duration_sec:
                break
            arp_freq = midi_to_freq(root + arp_pattern[eighth])
            arp_sig = _synth_note(arp_freq, beat_sec * 0.9, "epiano", velocity=0.12)
            pan = -0.45 if eighth % 2 == 0 else 0.45
            _add_stereo(buf_l, buf_r, arp_sig, int(t_pos * SAMPLE_RATE), pan=pan)

        # 4. Lead melody (starts right away; gentle variation on even 2-bar phrases)
        for eighth in range(8):
            step_idx = ((bar % 2) * 8 + eighth) % len(motif_steps)
            note_idx, vel = motif_steps[step_idx]
            if note_idx is None:
                continue
            t_pos = bar_start + eighth * (beat_sec * 0.5)
            if t_pos >= duration_sec - 0.6:
                break
            # Slight uplifting variation every 4th bar
            shift = 1 if (bar % 4 == 3 and eighth >= 4) else 0
            sc_idx = min(len(scale) - 1, note_idx + shift)
            melody_midi = root + 12 + scale[sc_idx]
            note_dur = beat_sec * (1.15 if eighth % 2 == 0 else 0.75)
            mel_sig = _synth_note(midi_to_freq(melody_midi), note_dur, lead_timbre, velocity=0.28 * vel)
            pan = 0.15 * math.sin(bar + eighth * 0.5)
            _add_stereo(buf_l, buf_r, mel_sig, int(t_pos * SAMPLE_RATE), pan=pan)

        # 5. Sparkle chime on downbeat of every 2 bars
        if bar % 2 == 0 and bar_start < duration_sec - 1.0:
            chime_midi = root + 24 + chord[2]
            chime_sig = _synth_note(midi_to_freq(chime_midi), beat_sec * 2.2, "musicbox", velocity=0.14)
            _add_stereo(buf_l, buf_r, chime_sig, int(bar_start * SAMPLE_RATE), pan=-0.25 if bar % 4 == 0 else 0.25)

    # Apply stereo reverb
    buf_l, buf_r = _apply_stereo_reverb(buf_l, buf_r)

    # Trim to exact duration
    exact_len = int(duration_sec * SAMPLE_RATE)
    buf_l = buf_l[:exact_len]
    buf_r = buf_r[:exact_len]

    # Smooth fade-in (1.0s) and fade-out (2.0s)
    fade_in = min(int(1.0 * SAMPLE_RATE), exact_len // 4)
    fade_out = min(int(2.0 * SAMPLE_RATE), exact_len // 3)
    if fade_in > 0:
        curve = np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
        buf_l[:fade_in] *= curve
        buf_r[:fade_in] *= curve
    if fade_out > 0:
        curve = np.linspace(1.0, 0.0, fade_out, dtype=np.float32)
        buf_l[-fade_out:] *= curve
        buf_r[-fade_out:] *= curve

    # Soft normalize to -3 dB peak
    peak = max(float(np.max(np.abs(buf_l))), float(np.max(np.abs(buf_r))), 1e-6)
    target = 0.72
    buf_l = np.tanh((buf_l / peak) * target * 1.15) * 0.85
    buf_r = np.tanh((buf_r / peak) * target * 1.15) * 0.85

    _write_stereo_wav(output_wav, buf_l, buf_r)

    key_names = {60: "C", 62: "D", 64: "E", 65: "F", 67: "G", 69: "A"}
    return {
        "wav_path": str(output_wav),
        "mood": mood,
        "key": key_names.get(root, "C"),
        "bpm": round(bpm, 1),
        "timbre": lead_timbre,
        "duration": round(duration_sec, 2),
    }


def _write_stereo_wav(path: str, left: np.ndarray, right: np.ndarray) -> None:
    stereo = np.stack([left, right], axis=1)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def _read_wav_float32(path: str) -> Tuple[np.ndarray, np.ndarray]:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        frames = wf.readframes(wf.getnframes())
    data = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    if ch == 1:
        return data, data.copy()
    stereo = data.reshape(-1, ch)
    return stereo[:, 0], stereo[:, 1]


def decode_audio_to_wav(input_audio: str, output_wav: str, ffmpeg_exe: str) -> bool:
    """Use FFmpeg to decode any audio (mp3/m4a/wav) to 44.1kHz stereo 16-bit WAV."""
    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(input_audio),
        "-ar",
        str(SAMPLE_RATE),
        "-ac",
        "2",
        "-c:a",
        "pcm_s16le",
        str(output_wav),
    ]
    res = subprocess.run(cmd, capture_output=True)
    return res.returncode == 0 and Path(output_wav).exists()


def mix_bgm_and_voice_segments(
    bgm_wav: str,
    voice_segments: list[dict],
    total_duration: float,
    output_wav: str,
    ffmpeg_exe: str,
    temp_dir: Path,
) -> str:
    """
    Mix BGM with timed voiceover segments using smooth automatic BGM ducking.
    Each segment in voice_segments may have: {"audio_path": str|None, "start": float, "end": float}.
    """
    bgm_l, bgm_r = _read_wav_float32(bgm_wav)
    n_samples = int(total_duration * SAMPLE_RATE)

    if len(bgm_l) < n_samples:
        pad = n_samples - len(bgm_l)
        bgm_l = np.pad(bgm_l, (0, pad))
        bgm_r = np.pad(bgm_r, (0, pad))
    else:
        bgm_l = bgm_l[:n_samples]
        bgm_r = bgm_r[:n_samples]

    voice_l = np.zeros(n_samples, dtype=np.float32)
    voice_r = np.zeros(n_samples, dtype=np.float32)
    duck_mask = np.ones(n_samples, dtype=np.float32)

    ramp = int(0.28 * SAMPLE_RATE)
    for idx, seg in enumerate(voice_segments):
        apath = seg.get("audio_path")
        if not apath or not Path(apath).exists():
            continue
        decoded_wav = temp_dir / f"voice_seg_{idx}.wav"
        if not decode_audio_to_wav(apath, str(decoded_wav), ffmpeg_exe):
            continue
        vl, vr = _read_wav_float32(str(decoded_wav))
        # Normalize voice segment gently so narrator is crisp and clear
        v_peak = max(float(np.max(np.abs(vl))), float(np.max(np.abs(vr))), 1e-5)
        if v_peak > 0.01:
            gain = min(1.3, 0.88 / v_peak)
            vl *= gain
            vr *= gain

        s_idx = max(0, int(seg["start"] * SAMPLE_RATE))
        e_idx = min(n_samples, s_idx + len(vl))
        seg_len = e_idx - s_idx
        if seg_len <= 0:
            continue

        voice_l[s_idx:e_idx] += vl[:seg_len]
        voice_r[s_idx:e_idx] += vr[:seg_len]

        # Duck BGM smoothly to 0.26 during speech
        d_start = max(0, s_idx - ramp // 2)
        d_end = min(n_samples, e_idx + ramp // 2)
        duck_mask[d_start:d_end] = np.minimum(duck_mask[d_start:d_end], 0.26)

    # Smooth the duck_mask with a simple moving average window
    win = int(0.18 * SAMPLE_RATE)
    if win > 1 and n_samples > win:
        kernel = np.ones(win, dtype=np.float32) / win
        duck_mask = np.convolve(duck_mask, kernel, mode="same")

    mix_l = bgm_l * duck_mask * 0.68 + voice_l * 0.95
    mix_r = bgm_r * duck_mask * 0.68 + voice_r * 0.95

    # Soft limiter to prevent clipping
    peak = max(float(np.max(np.abs(mix_l))), float(np.max(np.abs(mix_r))), 1e-6)
    if peak > 0.95:
        mix_l = mix_l / peak * 0.95
        mix_r = mix_r / peak * 0.95

    _write_stereo_wav(output_wav, mix_l, mix_r)
    return str(output_wav)
