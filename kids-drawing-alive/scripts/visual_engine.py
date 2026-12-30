#!/usr/bin/env python3
"""
Visual Animation & Picture-Book Poster Engine for Children's Drawings.
Turns a static child's drawing into a 30fps animated video with:
- Multi-Actor independent character/object animation (walking with leg-stride mesh warp,
  hopping with squash-and-stretch, flying with wing flap, spinning sun, drifting clouds,
  swaying flowers/trees) + automatic background inpainting
- Fallback automatic foreground subject extraction when actors are not specified
- Magic reveal intro & gentle Ken Burns camera drift
- 4 curated picture-book skins (watercolor, starry, forest, gallery)
- 6 scene particle effects (stars, petals, bubbles, snow, sunbeams, notes)
- Synchronized frosted-glass subtitles + Little Artist signature end card
- Companion high-res PNG picture-book cover poster
"""

from __future__ import annotations

import datetime
import glob
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS = 30

ASPECT_SIZES = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
}

SKINS = {
    "watercolor": {
        "label": "温馨水彩",
        "bg_top": (255, 246, 236),
        "bg_bottom": (248, 226, 214),
        "blobs": [(255, 212, 196, 75), (255, 236, 179, 70), (212, 234, 247, 65)],
        "frame_bg": (255, 253, 249),
        "frame_border": (235, 212, 192),
        "title_color": (92, 61, 46),
        "accent_color": (232, 138, 106),
        "sub_bg": (255, 252, 247, 225),
        "sub_text": (74, 49, 38),
        "sub_border": (238, 206, 184, 210),
        "dark": False,
    },
    "starry": {
        "label": "梦幻星空",
        "bg_top": (18, 24, 58),
        "bg_bottom": (42, 34, 88),
        "blobs": [(102, 82, 196, 65), (56, 132, 198, 55), (235, 180, 110, 42)],
        "frame_bg": (252, 249, 242),
        "frame_border": (238, 206, 132),
        "title_color": (255, 246, 214),
        "accent_color": (255, 214, 112),
        "sub_bg": (22, 26, 62, 215),
        "sub_text": (255, 250, 236),
        "sub_border": (238, 206, 132, 180),
        "dark": True,
    },
    "forest": {
        "label": "自然森林",
        "bg_top": (234, 246, 232),
        "bg_bottom": (208, 232, 212),
        "blobs": [(178, 222, 176, 75), (242, 234, 176, 70), (168, 216, 208, 60)],
        "frame_bg": (253, 252, 246),
        "frame_border": (176, 202, 166),
        "title_color": (46, 82, 56),
        "accent_color": (106, 168, 98),
        "sub_bg": (250, 253, 248, 225),
        "sub_text": (42, 72, 50),
        "sub_border": (168, 204, 162, 200),
        "dark": False,
    },
    "gallery": {
        "label": "美术馆画框",
        "bg_top": (244, 242, 237),
        "bg_bottom": (228, 224, 216),
        "blobs": [(255, 252, 244, 90), (218, 212, 202, 60)],
        "frame_bg": (255, 255, 255),
        "frame_border": (196, 178, 148),
        "title_color": (48, 44, 40),
        "accent_color": (184, 148, 94),
        "sub_bg": (255, 255, 255, 232),
        "sub_text": (44, 40, 36),
        "sub_border": (208, 194, 170, 210),
        "dark": False,
    },
}


_FC_MATCH_CACHE: dict[str, str | None] = {}
_WARNED_MISSING_CJK_FONT = False


def _find_fc_match_font(bold: bool = False) -> str | None:
    """Linux fallback: probe installed CJK font dynamically via fontconfig fc-match."""
    cache_key = "bold" if bold else "regular"
    if cache_key in _FC_MATCH_CACHE:
        return _FC_MATCH_CACHE[cache_key]
    fc_bin = shutil.which("fc-match")
    found: str | None = None
    if fc_bin:
        patterns = [":lang=zh:bold", ":lang=zh"] if bold else [":lang=zh"]
        for pat in patterns:
            try:
                res = subprocess.run(
                    [fc_bin, "-f", "%{file}", pat],
                    capture_output=True,
                    text=True,
                    timeout=3,
                )
                candidate = (res.stdout or "").strip()
                if res.returncode == 0 and candidate and os.path.isfile(candidate):
                    found = candidate
                    break
            except (OSError, subprocess.SubprocessError):
                continue
    _FC_MATCH_CACHE[cache_key] = found
    return found


def find_cjk_font(bold: bool = False) -> str | None:
    """Locate a clean Chinese font across Windows, macOS (including AssetsV2), and Linux."""
    mac_pingfang_glob = sorted(
        glob.glob("/System/Library/AssetsV2/com_apple_MobileAsset_Font*/**/PingFang*.ttc", recursive=True)
    )
    candidates = (
        [
            "C:/Windows/Fonts/msyhbd.ttc",
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/STXINGKA.TTF",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/System/Library/Fonts/Supplemental/Songti.ttc",
            "/System/Library/Fonts/Supplemental/STHeiti Medium.ttc",
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "/System/Library/Fonts/PingFang.ttc",
            *mac_pingfang_glob,
            "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        ]
        if bold
        else [
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simkai.ttf",
            "C:/Windows/Fonts/simhei.ttf",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/System/Library/Fonts/Supplemental/Songti.ttc",
            "/System/Library/Fonts/Supplemental/STHeiti Light.ttc",
            "/System/Library/Fonts/STHeiti Light.ttc",
            "/System/Library/Fonts/PingFang.ttc",
            *mac_pingfang_glob,
            "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        ]
    )
    for path in candidates:
        if os.path.isfile(path):
            return path
    return _find_fc_match_font(bold=bold)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    global _WARNED_MISSING_CJK_FONT
    font_path = find_cjk_font(bold=bold)
    if font_path:
        try:
            return ImageFont.truetype(font_path, size=size)
        except Exception:
            pass
    if not _WARNED_MISSING_CJK_FONT:
        _WARNED_MISSING_CJK_FONT = True
        print(
            "⚠️ 警告：未检测到系统中文字体，视频与海报中的中文可能显示为方框。"
            "请安装 fonts-noto-cjk（Linux）或确认系统包含中文字体。",
            file=sys.stderr,
        )
    return ImageFont.load_default()


def wrap_text(text: str, font: ImageFont.ImageFont, max_width: int, draw: ImageDraw.ImageDraw) -> list[str]:
    """Wrap CJK and Latin text cleanly to fit within max_width pixels."""
    lines: list[str] = []
    for paragraph in text.splitlines():
        if not paragraph.strip():
            continue
        cur = ""
        for ch in paragraph:
            test = cur + ch
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] <= max_width or not cur:
                cur = test
            else:
                lines.append(cur)
                cur = ch
        if cur:
            lines.append(cur)
    return lines


def _create_skin_background(width: int, height: int, skin_name: str, seed: int = 42) -> Image.Image:
    """Pre-render a rich, soft skin backdrop."""
    skin = SKINS.get(skin_name, SKINS["watercolor"])
    top = np.array(skin["bg_top"], dtype=np.float32)
    bot = np.array(skin["bg_bottom"], dtype=np.float32)

    y_grad = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None, None]
    grad_col = top[None, None, :] * (1.0 - y_grad) + bot[None, None, :] * y_grad
    grad = np.broadcast_to(grad_col, (height, width, 3))
    bg = Image.fromarray(np.clip(grad, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    rng = np.random.default_rng(seed)
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for blob_color in skin["blobs"]:
        for _ in range(3):
            cx = int(rng.integers(0, width))
            cy = int(rng.integers(0, height))
            rx = int(rng.integers(width // 4, width // 2))
            ry = int(rng.integers(height // 6, height // 3))
            draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=blob_color)

    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=min(width, height) // 10))
    bg = Image.alpha_composite(bg, overlay)

    if skin_name == "starry":
        star_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(star_layer)
        for _ in range(90):
            sx = int(rng.integers(20, width - 20))
            sy = int(rng.integers(20, height - 20))
            sr = int(rng.integers(1, 4))
            alpha = int(rng.integers(80, 210))
            sdraw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 248, 214, alpha))
        bg = Image.alpha_composite(bg, star_layer)

    return bg.convert("RGB")


# ---------------------------------------------------------------------------
# Multi-Actor Character Extraction & Skeletal-Style 2D Mesh Animation Engine
# ---------------------------------------------------------------------------

def _segment_actor_in_bbox(art_rgb: np.ndarray, bbox_norm: list[float]) -> Tuple[np.ndarray, Tuple[int, int, int, int]]:
    """
    Segment a single character/object inside normalized bbox [x1, y1, x2, y2].
    Uses GrabCut initialized with padded context + border-color fallback.
    Returns (full_canvas_uint8_mask, (px1, py1, px2, py2)).
    """
    h, w = art_rgb.shape[:2]
    x1 = max(0, min(w - 2, int(round(bbox_norm[0] * w))))
    y1 = max(0, min(h - 2, int(round(bbox_norm[1] * h))))
    x2 = max(x1 + 8, min(w, int(round(bbox_norm[2] * w))))
    y2 = max(y1 + 8, min(h, int(round(bbox_norm[3] * h))))
    bw, bh = x2 - x1, y2 - y1

    pad = max(14, int(min(bw, bh) * 0.22))
    cx1 = max(0, x1 - pad)
    cy1 = max(0, y1 - pad)
    cx2 = min(w, x2 + pad)
    cy2 = min(h, y2 + pad)

    crop = art_rgb[cy1:cy2, cx1:cx2]
    ch, cw = crop.shape[:2]
    rect = (x1 - cx1, y1 - cy1, bw, bh)

    local_mask = np.zeros((ch, cw), dtype=np.uint8)
    grabcut_ok = False
    try:
        gc_mask = np.zeros((ch, cw), dtype=np.uint8)
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        cv2.grabCut(crop, gc_mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
        fg = np.where((gc_mask == cv2.GC_FGD) | (gc_mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
        ratio = float((fg[y1 - cy1 : y2 - cy1, x1 - cx1 : x2 - cx1] > 0).mean())
        if 0.06 <= ratio <= 0.94:
            local_mask = fg
            grabcut_ok = True
    except Exception:
        grabcut_ok = False

    if not grabcut_ok:
        # Fallback: color distance from outer border of the padded crop
        roi = crop[y1 - cy1 : y2 - cy1, x1 - cx1 : x2 - cx1]
        border_px = np.concatenate(
            [
                roi[0:4, :, :].reshape(-1, 3),
                roi[-4:, :, :].reshape(-1, 3),
                roi[:, 0:4, :].reshape(-1, 3),
                roi[:, -4:, :].reshape(-1, 3),
            ],
            axis=0,
        )
        bg_med = np.median(border_px, axis=0).astype(np.float32)
        dist = np.linalg.norm(roi.astype(np.float32) - bg_med[None, None, :], axis=2)
        fg_roi = (dist > 26.0).astype(np.uint8) * 255
        if float((fg_roi > 0).mean()) < 0.05:
            # Soft elliptical fallback if colors are very close
            yy, xx = np.ogrid[:bh, :bw]
            fg_roi = ((((xx - bw * 0.5) / max(1.0, bw * 0.45)) ** 2 + ((yy - bh * 0.5) / max(1.0, bh * 0.45)) ** 2) <= 1.0).astype(np.uint8) * 255
        local_mask[y1 - cy1 : y2 - cy1, x1 - cx1 : x2 - cx1] = fg_roi

    # Restrict strictly to bbox + recover small colorful details (e.g. spikes, hats, eyes)
    # that GrabCut might drop if they differ in color from the character's main body
    roi = crop[y1 - cy1 : y2 - cy1, x1 - cx1 : x2 - cx1]
    fg_roi = local_mask[y1 - cy1 : y2 - cy1, x1 - cx1 : x2 - cx1].copy()

    # Estimate paper/sky color from top border of padded crop
    top_strip = crop[0 : max(3, pad // 2), :, :].reshape(-1, 3)
    paper_med = np.median(top_strip, axis=0).astype(np.float32)
    roi_hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV)
    roi_sat = roi_hsv[:, :, 1].astype(np.float32)
    not_paper = np.linalg.norm(roi.astype(np.float32) - paper_med[None, None, :], axis=2) > 36.0

    # Dilate main GrabCut body slightly and include adjacent vivid/non-paper details
    near_body = cv2.dilate(fg_roi, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    detail_recover = ((near_body > 0) & not_paper & (roi_sat > 65.0)).astype(np.uint8) * 255
    # Avoid pulling in lower ground/grass by restricting detail recovery to upper 75% of bbox
    detail_recover[int(bh * 0.72) :, :] = 0
    fg_roi = cv2.bitwise_or(fg_roi, detail_recover)

    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    fg_roi = cv2.morphologyEx(fg_roi, cv2.MORPH_CLOSE, k_close)
    fg_roi = cv2.morphologyEx(fg_roi, cv2.MORPH_OPEN, k_open)

    # Remove only tiny single-pixel dust specks while preserving sun rays, spikes, etc.
    n_lbl, lbls, stats, _ = cv2.connectedComponentsWithStats(fg_roi, connectivity=8)
    if n_lbl > 2:
        cleaned = np.zeros_like(fg_roi)
        for i in range(1, n_lbl):
            if stats[i, cv2.CC_STAT_AREA] >= 18:
                cleaned[lbls == i] = 255
        fg_roi = cleaned

    full_mask = np.zeros((h, w), dtype=np.uint8)
    full_mask[y1:y2, x1:x2] = fg_roi
    return full_mask, (x1, y1, x2, y2)


class AnimatedActor:
    """Represents a single independently animated character/object extracted from the drawing."""

    def __init__(
        self,
        name: str,
        action: str,
        rgba_padded: np.ndarray,
        origin_xy: Tuple[int, int],
        core_size: Tuple[int, int],
        pad: int,
        canvas_size: Tuple[int, int],
        phase: float = 0.0,
    ):
        self.name = name
        self.action = action
        self.rgba = rgba_padded  # (ph, pw, 4) uint8
        self.ox, self.oy = origin_xy  # top-left of core bbox in canvas coords
        self.cw, self.ch = core_size
        self.pad = pad
        self.canvas_w, self.canvas_h = canvas_size
        self.phase = phase

        ph, pw = rgba_padded.shape[:2]
        # Precompute meshgrid for fast per-frame cv2.remap
        yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
        self.grid_x = xx
        self.grid_y = yy
        # Normalized [0..1] coordinates inside the core actor bbox
        self.u = np.clip((xx - pad) / max(1.0, float(self.cw)), 0.0, 1.0)
        self.v = np.clip((yy - pad) / max(1.0, float(self.ch)), 0.0, 1.0)

    def render_onto(self, canvas_rgb: np.ndarray, t: float) -> None:
        """Deform and composite this actor onto canvas_rgb in-place at timestamp t."""
        ph, pw = self.rgba.shape[:2]
        src_rgba = self.rgba
        map_x = self.grid_x.copy()
        map_y = self.grid_y.copy()

        dx_world = 0.0
        dy_world = 0.0
        draw_shadow = False
        shadow_scale = 1.0
        flip_h = False

        act = self.action

        if act in ("walk_right", "walk_left", "walk"):
            draw_shadow = True
            # Smooth patrolling walk cycle so character walks across the scene and turns around
            walk_range = max(35.0, min(self.canvas_w * 0.24, 150.0))
            cycle_sec = 9.0
            raw_phase = ((t + self.phase) / cycle_sec) % 2.0
            if raw_phase <= 1.0:
                # Moving in primary direction
                prog = 0.5 - 0.5 * math.cos(raw_phase * math.pi)
                moving_dir = 1.0 if act != "walk_left" else -1.0
            else:
                # Smoothly returning back
                prog = 0.5 - 0.5 * math.cos((2.0 - raw_phase) * math.pi)
                moving_dir = -1.0 if act != "walk_left" else 1.0
                flip_h = True

            base_dir = 1.0 if act != "walk_left" else -1.0
            dx_world = base_dir * (prog * walk_range - walk_range * 0.25)

            # Walking gait: step frequency ~2.2 steps/sec
            step_freq = 7.0
            stride = math.sin(t * step_freq + self.phase)
            bounce = abs(math.sin(t * step_freq + self.phase))

            # Vertical rhythmic walking bounce
            dy_world = -bounce * max(5.0, self.ch * 0.045)
            shadow_scale = 1.0 - 0.14 * bounce

            # Lower-body leg scissoring warp (v > 0.60)
            leg_weight = np.clip((self.v - 0.58) / 0.42, 0.0, 1.0) ** 1.2
            leg_amp_x = max(5.0, self.cw * 0.065)
            leg_amp_y = max(3.0, self.ch * 0.032)

            # Left half and right half of legs swing in opposite phases!
            side_sign = np.where(self.u < 0.5, 1.0, -1.0).astype(np.float32)
            # Smooth transition across center u=0.5 so belly doesn't tear
            center_blend = np.clip(np.abs(self.u - 0.5) * 4.0, 0.0, 1.0)
            leg_dx = stride * leg_amp_x * leg_weight * side_sign * center_blend
            leg_dy = np.maximum(0.0, stride * side_sign) * leg_amp_y * leg_weight * center_blend

            # Gentle happy head/torso nod (v < 0.55)
            head_weight = np.clip((0.55 - self.v) / 0.55, 0.0, 1.0)
            head_dx = math.sin(t * step_freq * 0.5) * max(2.5, self.cw * 0.02) * head_weight
            head_dy = math.cos(t * step_freq) * max(2.0, self.ch * 0.015) * head_weight

            map_x -= (leg_dx + head_dx)
            map_y += (leg_dy - head_dy)

        elif act == "hop":
            draw_shadow = True
            hop_freq = 4.2
            s = abs(math.sin(t * hop_freq + self.phase))
            hop_h = max(14.0, self.ch * 0.16)
            dy_world = -s * hop_h
            dx_world = math.sin(t * 1.1 + self.phase) * max(16.0, self.canvas_w * 0.06)
            shadow_scale = 1.0 - 0.28 * s

            # Cartoon squash & stretch
            cx_p, cy_p = pw * 0.5, self.pad + self.ch * 0.85
            if s < 0.25:
                sx, sy = 1.07, 0.92
            else:
                sx, sy = 0.96, 1.05
            map_x = cx_p + (self.grid_x - cx_p) / sx
            map_y = cy_p + (self.grid_y - cy_p) / sy

        elif act == "fly":
            # Wave flight trajectory + wing-flap deformation on left/right edges
            dx_world = math.sin(t * 0.9 + self.phase) * max(24.0, self.canvas_w * 0.09)
            dy_world = math.sin(t * 2.2 + self.phase) * max(12.0, self.canvas_h * 0.035)
            wing_dist = np.clip((np.abs(self.u - 0.5) - 0.18) / 0.32, 0.0, 1.0)
            flap = math.sin(t * 11.0 + self.phase) * max(7.0, self.ch * 0.09)
            map_y -= flap * wing_dist

        elif act == "spin_glow":
            # Gentle sun/pinwheel spin + breathing pulse
            angle = (t * 16.0 + self.phase * 30.0) % 360.0
            scale = 1.0 + 0.055 * math.sin(t * 2.8 + self.phase)
            M = cv2.getRotationMatrix2D((pw * 0.5, ph * 0.5), angle, scale)
            warped = cv2.warpAffine(src_rgba, M, (pw, ph), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            _alpha_blit(canvas_rgb, warped, int(round(self.ox - self.pad)), int(round(self.oy - self.pad)))
            return

        elif act == "drift":
            # Clouds / balloons gently floating horizontally & bobbing
            dx_world = math.sin(t * 0.6 + self.phase) * max(22.0, self.canvas_w * 0.07)
            dy_world = math.cos(t * 1.1 + self.phase) * max(5.0, self.ch * 0.04)

        elif act == "sway":
            # Flowers / trees anchored at bottom, swaying gracefully in breeze
            bend = ((1.0 - self.v) ** 1.6) * math.sin(t * 2.4 + self.phase) * max(7.0, self.cw * 0.12)
            map_x -= bend

        else:  # "wave" / default lively bounce
            angle = 3.2 * math.sin(t * 2.2 + self.phase)
            scale = 1.0 + 0.035 * math.sin(t * 2.6 + self.phase)
            M = cv2.getRotationMatrix2D((pw * 0.5, ph * 0.5), angle, scale)
            warped = cv2.warpAffine(src_rgba, M, (pw, ph), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            _alpha_blit(canvas_rgb, warped, int(round(self.ox - self.pad)), int(round(self.oy - self.pad)))
            return

        warped = cv2.remap(
            src_rgba,
            map_x,
            map_y,
            interpolation=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0, 0, 0, 0),
        )
        if flip_h:
            warped = cv2.flip(warped, 1)

        # Keep actor comfortably inside artwork canvas
        dest_x = int(round(self.ox - self.pad + dx_world))
        dest_y = int(round(self.oy - self.pad + dy_world))

        # Draw soft elliptical ground shadow under walking/hopping characters
        if draw_shadow:
            foot_cx = int(round(self.ox + self.cw * 0.5 + dx_world))
            foot_cy = int(round(self.oy + self.ch * 0.96))
            rx = max(8, int(self.cw * 0.34 * shadow_scale))
            ry = max(3, int(self.ch * 0.055 * shadow_scale))
            _draw_soft_shadow(canvas_rgb, foot_cx, foot_cy, rx, ry, opacity=0.22)

        _alpha_blit(canvas_rgb, warped, dest_x, dest_y)


def _draw_soft_shadow(canvas_rgb: np.ndarray, cx: int, cy: int, rx: int, ry: int, opacity: float = 0.22) -> None:
    h, w = canvas_rgb.shape[:2]
    x1, y1 = max(0, cx - rx - 4), max(0, cy - ry - 4)
    x2, y2 = min(w, cx + rx + 4), min(h, cy + ry + 4)
    if x2 <= x1 or y2 <= y1:
        return
    yy, xx = np.ogrid[y1:y2, x1:x2]
    dist2 = ((xx - cx) / max(1.0, float(rx))) ** 2 + ((yy - cy) / max(1.0, float(ry))) ** 2
    mask = np.clip(1.0 - dist2, 0.0, 1.0).astype(np.float32) * opacity
    roi = canvas_rgb[y1:y2, x1:x2].astype(np.float32)
    canvas_rgb[y1:y2, x1:x2] = np.clip(roi * (1.0 - mask[:, :, None]), 0, 255).astype(np.uint8)


def _alpha_blit(dst_rgb: np.ndarray, src_rgba: np.ndarray, x: int, y: int) -> None:
    """Alpha-composite an RGBA sprite onto dst_rgb in-place with bounds clipping."""
    dh, dw = dst_rgb.shape[:2]
    sh, sw = src_rgba.shape[:2]

    x1_d = max(0, x)
    y1_d = max(0, y)
    x2_d = min(dw, x + sw)
    y2_d = min(dh, y + sh)
    if x2_d <= x1_d or y2_d <= y1_d:
        return

    x1_s = x1_d - x
    y1_s = y1_d - y
    x2_s = x1_s + (x2_d - x1_d)
    y2_s = y1_s + (y2_d - y1_d)

    sprite = src_rgba[y1_s:y2_s, x1_s:x2_s]
    alpha = sprite[:, :, 3:4].astype(np.float32) / 255.0
    dst_roi = dst_rgb[y1_d:y2_d, x1_d:x2_d].astype(np.float32)
    src_roi = sprite[:, :, :3].astype(np.float32)
    dst_rgb[y1_d:y2_d, x1_d:x2_d] = np.clip(src_roi * alpha + dst_roi * (1.0 - alpha), 0, 255).astype(np.uint8)


def _build_multi_actor_scene(
    art_rgb: np.ndarray,
    actors_cfg: list[dict] | None,
) -> Tuple[np.ndarray, list[AnimatedActor]]:
    """
    Extract all requested actors, inpaint the clean background behind them,
    and return (clean_bg_rgb, list_of_AnimatedActor).
    """
    h, w = art_rgb.shape[:2]
    actors: list[AnimatedActor] = []
    if not actors_cfg:
        return art_rgb.copy(), actors

    combined_inpaint_mask = np.zeros((h, w), dtype=np.uint8)

    for idx, item in enumerate(actors_cfg):
        bbox = item.get("bbox")
        if not isinstance(bbox, (list, tuple)) or len(bbox) != 4:
            continue
        action = str(item.get("action") or "wave").strip().lower()
        name = str(item.get("name") or f"actor_{idx}")

        full_mask, (px1, py1, px2, py2) = _segment_actor_in_bbox(art_rgb, [float(v) for v in bbox])
        bw, bh = px2 - px1, py2 - py1
        if bw < 8 or bh < 8 or (full_mask > 0).sum() < 40:
            continue

        combined_inpaint_mask = cv2.bitwise_or(combined_inpaint_mask, full_mask)

        # Build padded RGBA sprite for clean deformation
        pad = max(24, int(max(bw, bh) * 0.25))
        ph, pw = bh + pad * 2, bw + pad * 2
        rgba = np.zeros((ph, pw, 4), dtype=np.uint8)
        rgba[pad : pad + bh, pad : pad + bw, :3] = art_rgb[py1:py2, px1:px2]

        # Slightly feather mask edges for anti-aliased blending
        soft_m = cv2.GaussianBlur(full_mask[py1:py2, px1:px2].astype(np.float32), (0, 0), sigmaX=1.4)
        rgba[pad : pad + bh, pad : pad + bw, 3] = np.clip(soft_m, 0, 255).astype(np.uint8)

        actors.append(
            AnimatedActor(
                name=name,
                action=action,
                rgba_padded=rgba,
                origin_xy=(px1, py1),
                core_size=(bw, bh),
                pad=pad,
                canvas_size=(w, h),
                phase=idx * 1.15,
            )
        )

    if actors:
        dilated = cv2.dilate(combined_inpaint_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
        clean_bg = cv2.inpaint(art_rgb, dilated, inpaintRadius=9, flags=cv2.INPAINT_TELEA)
    else:
        clean_bg = art_rgb.copy()

    return clean_bg, actors


def _extract_fallback_layers(art_rgb: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Fallback single-foreground extraction when no explicit actors list is provided."""
    h, w = art_rgb.shape[:2]
    border = np.concatenate(
        [
            art_rgb[0:8, :, :].reshape(-1, 3),
            art_rgb[-8:, :, :].reshape(-1, 3),
            art_rgb[:, 0:8, :].reshape(-1, 3),
            art_rgb[:, -8:, :].reshape(-1, 3),
        ],
        axis=0,
    )
    paper_rgb = np.median(border, axis=0).astype(np.float32)
    diff = np.linalg.norm(art_rgb.astype(np.float32) - paper_rgb[None, None, :], axis=2)
    hsv = cv2.cvtColor(art_rgb, cv2.COLOR_RGB2HSV)
    sat = hsv[:, :, 1].astype(np.float32)
    raw_mask = ((diff > 32.0) | (sat > 55.0)).astype(np.uint8) * 255

    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(raw_mask, cv2.MORPH_CLOSE, k_close)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k_open)

    fg_ratio = float((mask > 0).mean())
    if fg_ratio > 0.72 or fg_ratio < 0.02:
        yy, xx = np.ogrid[:h, :w]
        ell = (((xx - w * 0.5) / max(1.0, w * 0.36)) ** 2 + ((yy - h * 0.5) / max(1.0, h * 0.36)) ** 2) <= 1.0
        soft = cv2.GaussianBlur(ell.astype(np.float32), (0, 0), sigmaX=max(12, w // 18))
        return art_rgb.copy(), art_rgb.copy(), soft

    inpaint_mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    clean_bg = cv2.inpaint(art_rgb, inpaint_mask, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
    fg_alpha = np.clip(cv2.GaussianBlur(mask.astype(np.float32) / 255.0, (0, 0), sigmaX=3.0), 0.0, 1.0)
    return clean_bg, art_rgb.copy(), fg_alpha


def _compose_animated_artwork(
    clean_bg: np.ndarray,
    actors: list[AnimatedActor],
    fallback_fg: Tuple[np.ndarray, np.ndarray] | None,
    t: float,
    total_dur: float,
    motion_style: str = "gentle",
) -> np.ndarray:
    """
    Animate the artwork at timestamp t:
    - If multi-actor scene is present: render each character/object with its own
      independent walking/hopping/flying/spinning/drifting/swaying animation!
    - Otherwise: fallback gentle foreground breathing/sway.
    - Plus subtle Ken Burns camera drift and opening magic reveal.
    """
    h, w = clean_bg.shape[:2]
    cx, cy = w * 0.5, h * 0.5

    if actors:
        frame = clean_bg.copy()
        for actor in actors:
            actor.render_onto(frame, t)
    elif fallback_fg is not None:
        fg_rgb, fg_alpha = fallback_fg
        if motion_style == "bouncy":
            angle = 2.6 * math.sin(t * 2.1)
            dy = -9.0 * abs(math.sin(t * 2.4))
            dx = 5.0 * math.sin(t * 1.4)
            scale = 1.0 + 0.026 * math.sin(t * 2.4)
        elif motion_style == "float":
            angle = 1.8 * math.sin(t * 1.2)
            dy = 10.0 * math.sin(t * 1.5)
            dx = 7.0 * math.cos(t * 1.1)
            scale = 1.0 + 0.020 * math.sin(t * 1.3)
        else:
            angle = 1.9 * math.sin(t * 1.5)
            dy = 7.5 * math.sin(t * 1.8)
            dx = 4.5 * math.cos(t * 1.2)
            scale = 1.0 + 0.022 * math.sin(t * 1.6)

        M = cv2.getRotationMatrix2D((cx, cy), angle, scale)
        M[0, 2] += dx
        M[1, 2] += dy
        warped_fg = cv2.warpAffine(fg_rgb, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        warped_alpha = cv2.warpAffine(fg_alpha, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        a3 = warped_alpha[:, :, None]
        frame = (warped_fg.astype(np.float32) * a3 + clean_bg.astype(np.float32) * (1.0 - a3)).astype(np.uint8)
    else:
        frame = clean_bg.copy()

    # Gentle Ken Burns camera drift
    prog = min(1.0, max(0.0, t / max(1.0, total_dur)))
    kb_scale = 1.0 + 0.035 * (0.5 - 0.5 * math.cos(prog * math.pi))
    kb_dx = 6.0 * math.sin(prog * math.pi * 1.5)
    kb_dy = -4.0 * math.sin(prog * math.pi)
    M_kb = cv2.getRotationMatrix2D((cx, cy), 0.0, kb_scale)
    M_kb[0, 2] += kb_dx
    M_kb[1, 2] += kb_dy
    frame = cv2.warpAffine(frame, M_kb, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

    # Opening magic reveal (0 -> 2.1s)
    reveal_dur = 2.1
    if t < reveal_dur:
        p = t / reveal_dur
        ease = 1.0 - (1.0 - p) ** 3
        yy, xx = np.ogrid[:h, :w]
        dist = np.sqrt(((xx - cx) / max(1.0, w * 0.65)) ** 2 + ((yy - cy) / max(1.0, h * 0.65)) ** 2)
        radius = ease * 1.35
        rmask = np.clip((radius - dist) / 0.25 + 0.5, 0.0, 1.0).astype(np.float32)
        soft_paper = cv2.GaussianBlur(frame, (0, 0), sigmaX=12)
        soft_paper = np.clip(soft_paper.astype(np.float32) * 0.35 + 248.0 * 0.65, 0, 255)
        ring = np.exp(-((dist - radius) ** 2) / 0.008) * (1.0 - p) * 0.55
        blended = frame.astype(np.float32) * rmask[:, :, None] + soft_paper * (1.0 - rmask[:, :, None])
        blended[:, :, 0] = np.clip(blended[:, :, 0] + ring * 255.0, 0, 255)
        blended[:, :, 1] = np.clip(blended[:, :, 1] + ring * 235.0, 0, 255)
        blended[:, :, 2] = np.clip(blended[:, :, 2] + ring * 165.0, 0, 255)
        frame = blended.astype(np.uint8)

    return frame


class ParticleSystem:
    """Deterministic smooth particle overlay for 6 child-friendly visual effects."""

    def __init__(self, width: int, height: int, effect: str, seed: int = 123):
        self.width = width
        self.height = height
        self.effect = effect
        rng = np.random.default_rng(seed)
        count = 36 if effect != "sunbeams" else 14
        self.particles = []
        for _ in range(count):
            self.particles.append(
                {
                    "x": float(rng.uniform(0, width)),
                    "y": float(rng.uniform(0, height)),
                    "vx": float(rng.uniform(-22, 22)),
                    "vy": float(rng.uniform(18, 52)),
                    "size": float(rng.uniform(6, 18)),
                    "phase": float(rng.uniform(0, math.pi * 2)),
                    "speed": float(rng.uniform(0.8, 2.2)),
                    "hue_idx": int(rng.integers(0, 4)),
                }
            )

    def draw(self, canvas: Image.Image, t: float) -> Image.Image:
        layer = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)

        if self.effect == "stars":
            colors = [(255, 240, 160), (255, 250, 215), (255, 212, 140), (210, 236, 255)]
            for p in self.particles:
                x = (p["x"] + p["vx"] * 0.4 * t) % self.width
                y = (p["y"] - p["vy"] * 0.35 * t) % self.height
                twinkle = 0.45 + 0.55 * math.sin(t * p["speed"] * 2.5 + p["phase"])
                r = p["size"] * (0.65 + 0.45 * twinkle)
                alpha = int(190 * twinkle)
                c = colors[p["hue_idx"]] + (alpha,)
                pts = [
                    (x, y - r),
                    (x + r * 0.28, y - r * 0.28),
                    (x + r, y),
                    (x + r * 0.28, y + r * 0.28),
                    (x, y + r),
                    (x - r * 0.28, y + r * 0.28),
                    (x - r, y),
                    (x - r * 0.28, y - r * 0.28),
                ]
                draw.polygon(pts, fill=c)

        elif self.effect == "petals":
            colors = [(255, 182, 193), (255, 206, 214), (255, 224, 182), (244, 172, 204)]
            for p in self.particles:
                x = (p["x"] + math.sin(t * p["speed"] + p["phase"]) * 45 + 16 * t) % self.width
                y = (p["y"] + p["vy"] * 0.9 * t) % self.height
                r = p["size"] * 0.85
                c = colors[p["hue_idx"]] + (165,)
                draw.ellipse((x - r, y - r * 0.55, x + r, y + r * 0.55), fill=c)

        elif self.effect == "bubbles":
            for p in self.particles:
                x = (p["x"] + math.sin(t * p["speed"] + p["phase"]) * 28) % self.width
                y = (p["y"] - p["vy"] * 0.85 * t) % self.height
                r = p["size"] * 1.15
                draw.ellipse((x - r, y - r, x + r, y + r), outline=(220, 245, 255, 175), width=2)
                draw.ellipse((x - r, y - r, x + r, y + r), fill=(210, 240, 255, 42))
                hr = r * 0.28
                draw.ellipse((x - r * 0.45 - hr, y - r * 0.45 - hr, x - r * 0.45 + hr, y - r * 0.45 + hr), fill=(255, 255, 255, 165))

        elif self.effect == "snow":
            for p in self.particles:
                x = (p["x"] + math.sin(t * p["speed"] + p["phase"]) * 32) % self.width
                y = (p["y"] + p["vy"] * 0.75 * t) % self.height
                r = p["size"] * 0.52
                draw.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 195))

        elif self.effect == "notes":
            colors = [(255, 158, 130), (120, 188, 232), (245, 196, 98), (154, 206, 148)]
            for p in self.particles:
                x = (p["x"] + math.sin(t * p["speed"] + p["phase"]) * 25) % self.width
                y = (p["y"] - p["vy"] * 0.65 * t) % self.height
                r = p["size"] * 0.55
                alpha = int(140 + 60 * math.sin(t * 2.0 + p["phase"]))
                c = colors[p["hue_idx"]] + (alpha,)
                draw.ellipse((x - r, y - r * 0.75, x + r, y + r * 0.75), fill=c)
                draw.line((x + r * 0.85, y, x + r * 0.85, y - r * 2.8), fill=c, width=3)
                draw.line((x + r * 0.85, y - r * 2.8, x + r * 2.0, y - r * 2.1), fill=c, width=3)

        else:  # sunbeams
            colors = [(255, 238, 178), (255, 224, 156), (255, 248, 214), (255, 212, 168)]
            for p in self.particles:
                x = (p["x"] + math.sin(t * 0.5 + p["phase"]) * 40) % self.width
                y = (p["y"] + math.cos(t * 0.4 + p["phase"]) * 30) % self.height
                pulse = 0.65 + 0.35 * math.sin(t * p["speed"] + p["phase"])
                r = p["size"] * 2.6 * pulse
                alpha = int(58 * pulse)
                c = colors[p["hue_idx"]] + (alpha,)
                draw.ellipse((x - r, y - r, x + r, y + r), fill=c)

        return Image.alpha_composite(canvas.convert("RGBA"), layer).convert("RGB")


def _fit_artwork_box(img_w: int, img_h: int, max_w: int, max_h: int) -> Tuple[int, int]:
    ratio = min(max_w / img_w, max_h / img_h)
    return max(16, int(img_w * ratio)), max(16, int(img_h * ratio))


def _draw_rounded_frame(
    canvas: Image.Image,
    art_pil: Image.Image,
    box_x: int,
    box_y: int,
    skin: dict,
    pad: int = 24,
) -> None:
    aw, ah = art_pil.size
    fw, fh = aw + pad * 2, ah + pad * 2
    fx, fy = box_x - pad, box_y - pad

    shadow = Image.new("RGBA", (fw + 48, fh + 48), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle((24, 30, fw + 24, fh + 30), radius=24, fill=(40, 32, 28, 72))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=14))
    canvas.paste(shadow, (fx - 24, fy - 24), shadow)

    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(
        (fx, fy, fx + fw, fy + fh),
        radius=22,
        fill=skin["frame_bg"],
        outline=skin["frame_border"],
        width=4,
    )
    canvas.paste(art_pil, (box_x, box_y))


def _draw_subtitle_card(
    canvas: Image.Image,
    text: str,
    alpha_factor: float,
    skin: dict,
    width: int,
    height: int,
    sub_font: ImageFont.ImageFont,
) -> Image.Image:
    if not text.strip() or alpha_factor <= 0.02:
        return canvas

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    max_text_w = int(width * 0.80)
    lines = wrap_text(text, sub_font, max_text_w, draw)[:3]

    line_heights = []
    line_widths = []
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=sub_font)
        line_widths.append(bb[2] - bb[0])
        line_heights.append(bb[3] - bb[1])

    line_gap = 14
    total_th = sum(line_heights) + line_gap * max(0, len(lines) - 1)
    pad_x, pad_y = 44, 28
    card_w = min(int(width * 0.88), max(line_widths, default=200) + pad_x * 2)
    card_h = total_th + pad_y * 2

    cx = (width - card_w) // 2
    cy = height - card_h - int(height * 0.065)

    bg_c = skin["sub_bg"]
    bd_c = skin["sub_border"]
    tx_c = skin["sub_text"]

    draw.rounded_rectangle(
        (cx, cy, cx + card_w, cy + card_h),
        radius=26,
        fill=(bg_c[0], bg_c[1], bg_c[2], int(bg_c[3] * alpha_factor)),
        outline=(bd_c[0], bd_c[1], bd_c[2], int(bd_c[3] * alpha_factor)),
        width=2,
    )

    y_cur = cy + pad_y
    for ln, lw, lh in zip(lines, line_widths, line_heights):
        tx = (width - lw) // 2
        draw.text((tx, y_cur), ln, font=sub_font, fill=(tx_c[0], tx_c[1], tx_c[2], int(255 * alpha_factor)))
        y_cur += lh + line_gap

    return Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")


def _draw_end_card(
    base_bg: Image.Image,
    thumb_pil: Image.Image,
    title: str,
    child_name: str,
    child_age: str,
    creation_date: str,
    skin: dict,
) -> Image.Image:
    width, height = base_bg.size
    card = base_bg.copy()
    draw = ImageDraw.Draw(card)

    title_font = load_font(int(min(width, height) * 0.052), bold=True)
    meta_font = load_font(int(min(width, height) * 0.036), bold=False)
    badge_font = load_font(int(min(width, height) * 0.025), bold=False)

    tw, th = _fit_artwork_box(thumb_pil.width, thumb_pil.height, int(width * 0.56), int(height * 0.36))
    t_img = thumb_pil.resize((tw, th), Image.Resampling.LANCZOS)
    tx = (width - tw) // 2
    ty = int(height * 0.18)
    _draw_rounded_frame(card, t_img, tx, ty, skin, pad=18)

    y_cursor = ty + th + 68
    t_str = f"《{title}》"
    bb = draw.textbbox((0, 0), t_str, font=title_font)
    draw.text(((width - (bb[2] - bb[0])) // 2, y_cursor), t_str, font=title_font, fill=skin["title_color"])
    y_cursor += (bb[3] - bb[1]) + 34

    if child_name and child_age:
        artist_line = f"小画家：{child_name}（{child_age}）"
    elif child_name:
        artist_line = f"小画家：{child_name}"
    else:
        artist_line = "小画家专属典藏"

    bb2 = draw.textbbox((0, 0), artist_line, font=meta_font)
    draw.text(((width - (bb2[2] - bb2[0])) // 2, y_cursor), artist_line, font=meta_font, fill=skin["accent_color"])
    y_cursor += (bb2[3] - bb2[1]) + 22

    bb3 = draw.textbbox((0, 0), creation_date, font=badge_font)
    draw.text(((width - (bb3[2] - bb3[0])) // 2, y_cursor), creation_date, font=badge_font, fill=skin["title_color"])
    y_cursor += (bb3[3] - bb3[1]) + 42

    badge_text = "♪ 本视频配乐由画作色彩实时谱写 ♪"
    bb4 = draw.textbbox((0, 0), badge_text, font=badge_font)
    draw.text(((width - (bb4[2] - bb4[0])) // 2, y_cursor), badge_text, font=badge_font, fill=skin["accent_color"])
    return card


def generate_poster(
    image_path: str,
    output_png: str,
    title: str,
    tagline: str,
    child_name: str,
    child_age: str,
    creation_date: str,
    skin_name: str = "watercolor",
    aspect_ratio: str = "9:16",
) -> str:
    """Generate a high-res picture-book cover poster PNG."""
    width, height = ASPECT_SIZES.get(aspect_ratio, ASPECT_SIZES["9:16"])
    skin = SKINS.get(skin_name, SKINS["watercolor"])
    canvas = _create_skin_background(width, height, skin_name, seed=77)
    draw = ImageDraw.Draw(canvas)

    with Image.open(image_path) as raw:
        art = raw.convert("RGB")

    title_font = load_font(int(min(width, height) * 0.056), bold=True)
    sub_font = load_font(int(min(width, height) * 0.032), bold=False)
    meta_font = load_font(int(min(width, height) * 0.028), bold=False)

    t_str = f"《{title}》"
    bb = draw.textbbox((0, 0), t_str, font=title_font)

    max_aw = int(width * 0.80)
    max_ah = int(height * 0.54)
    aw, ah = _fit_artwork_box(art.width, art.height, max_aw, max_ah)
    art_resized = art.resize((aw, ah), Image.Resampling.LANCZOS)
    ax = (width - aw) // 2
    ay = max(int(height * 0.16), (height - ah) // 2 - int(height * 0.05))
    title_y = max(int(height * 0.055), ay - 135)
    draw.text(((width - (bb[2] - bb[0])) // 2, title_y), t_str, font=title_font, fill=skin["title_color"])
    _draw_rounded_frame(canvas, art_resized, ax, ay, skin, pad=26)

    y_quote = ay + ah + 76
    if tagline:
        quote_lines = wrap_text(f"“{tagline}”", sub_font, int(width * 0.80), draw)[:2]
        for ln in quote_lines:
            qbb = draw.textbbox((0, 0), ln, font=sub_font)
            draw.text(((width - (qbb[2] - qbb[0])) // 2, y_quote), ln, font=sub_font, fill=skin["title_color"])
            y_quote += (qbb[3] - qbb[1]) + 14

    artist_parts = []
    if child_name:
        artist_parts.append(f"小画家：{child_name}" + (f"（{child_age}）" if child_age else ""))
    artist_parts.append(creation_date)
    footer = "  ·  ".join(artist_parts)
    fbb = draw.textbbox((0, 0), footer, font=meta_font)
    draw.text(((width - (fbb[2] - fbb[0])) // 2, height - int(height * 0.085)), footer, font=meta_font, fill=skin["accent_color"])

    canvas.save(output_png, format="PNG")
    return str(output_png)


def render_animated_video(
    image_path: str,
    mixed_audio_wav: str,
    segments: list[dict],
    total_duration: float,
    output_mp4: str,
    ffmpeg_exe: str,
    title: str,
    child_name: str = "",
    child_age: str = "",
    creation_date: str = "",
    skin_name: str = "watercolor",
    particle_effect: str = "stars",
    motion_style: str = "gentle",
    aspect_ratio: str = "9:16",
    actors_cfg: list[dict] | None = None,
) -> dict:
    """Render the full animated MP4 video by streaming RGB frames into FFmpeg."""
    width, height = ASPECT_SIZES.get(aspect_ratio, ASPECT_SIZES["9:16"])
    skin = SKINS.get(skin_name, SKINS["watercolor"])
    if not creation_date:
        creation_date = datetime.date.today().strftime("%Y.%m.%d")

    with Image.open(image_path) as raw:
        art_orig = raw.convert("RGB")

    if aspect_ratio == "16:9":
        max_aw, max_ah = int(width * 0.64), int(height * 0.62)
        art_top_ratio = 0.14
        title_size = 46
        sub_size = 38
    elif aspect_ratio == "1:1":
        max_aw, max_ah = int(width * 0.74), int(height * 0.56)
        art_top_ratio = 0.14
        title_size = 48
        sub_size = 36
    else:
        max_aw, max_ah = int(width * 0.80), int(height * 0.52)
        art_top_ratio = 0.155
        title_size = 54
        sub_size = 42

    aw, ah = _fit_artwork_box(art_orig.width, art_orig.height, max_aw, max_ah)
    art_resized = art_orig.resize((aw, ah), Image.Resampling.LANCZOS)
    art_np = np.asarray(art_resized, dtype=np.uint8)

    # Build multi-actor scene if actors are provided, else fallback to whole-foreground layer
    clean_bg, actors = _build_multi_actor_scene(art_np, actors_cfg)
    fallback_fg = None
    if not actors:
        clean_bg, fg_rgb, fg_alpha = _extract_fallback_layers(art_np)
        fallback_fg = (fg_rgb, fg_alpha)

    base_bg = _create_skin_background(width, height, skin_name, seed=42)
    title_font = load_font(title_size, bold=True)
    sub_font = load_font(sub_size, bold=False)

    bg_with_header = base_bg.copy()
    hdraw = ImageDraw.Draw(bg_with_header)
    t_str = f"《{title}》"
    tbb = hdraw.textbbox((0, 0), t_str, font=title_font)
    hdraw.text(((width - (tbb[2] - tbb[0])) // 2, int(height * 0.055)), t_str, font=title_font, fill=skin["title_color"])

    ax = (width - aw) // 2
    ay = int(height * art_top_ratio)

    particles = ParticleSystem(width, height, particle_effect, seed=2026)

    end_card_dur = 3.2
    end_card_start = max(2.5, total_duration - end_card_dur)
    end_card_img = _draw_end_card(
        base_bg=base_bg,
        thumb_pil=art_orig,
        title=title,
        child_name=child_name,
        child_age=child_age,
        creation_date=creation_date,
        skin=skin,
    )

    total_frames = max(1, int(math.ceil(total_duration * FPS)))

    cmd = [
        ffmpeg_exe,
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(mixed_audio_wav),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(output_mp4),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    try:
        for f_idx in range(total_frames):
            t = f_idx / FPS

            active_text = ""
            sub_alpha = 0.0
            for seg in segments:
                if seg["start"] - 0.15 <= t <= seg["end"] + 0.25:
                    active_text = seg["text"]
                    fade_in = min(1.0, max(0.0, (t - (seg["start"] - 0.15)) / 0.25))
                    fade_out = min(1.0, max(0.0, ((seg["end"] + 0.25) - t) / 0.25))
                    sub_alpha = min(fade_in, fade_out)
                    break

            if t >= end_card_start + 0.8:
                frame_img = particles.draw(end_card_img, t)
            else:
                frame_img = bg_with_header.copy()
                anim_np = _compose_animated_artwork(clean_bg, actors, fallback_fg, t, end_card_start, motion_style)
                anim_pil = Image.fromarray(anim_np, mode="RGB")
                _draw_rounded_frame(frame_img, anim_pil, ax, ay, skin, pad=24)
                frame_img = particles.draw(frame_img, t)
                if active_text:
                    frame_img = _draw_subtitle_card(frame_img, active_text, sub_alpha, skin, width, height, sub_font)

                if t >= end_card_start:
                    blend = min(1.0, max(0.0, (t - end_card_start) / 0.8))
                    ec_with_p = particles.draw(end_card_img, t)
                    frame_img = Image.blend(frame_img, ec_with_p, blend)

            if total_duration - t < 0.6:
                fade = max(0.0, (total_duration - t) / 0.6)
                arr = (np.asarray(frame_img, dtype=np.float32) * fade).astype(np.uint8)
                proc.stdin.write(arr.tobytes())
            else:
                proc.stdin.write(frame_img.tobytes())
    finally:
        proc.stdin.close()

    stderr_out = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed (code {ret}): {stderr_out[-600:]}")

    return {
        "video_path": str(output_mp4),
        "animated_actors": [{"name": a.name, "action": a.action} for a in actors],
    }
