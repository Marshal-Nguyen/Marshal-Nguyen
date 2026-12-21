#!/usr/bin/env python3
"""
Cinema Motion VFX & Compositing Pipeline for Marshal-Nguyen GitHub Profile Outro Banner.

Transforms assets/raw/footer-outro-bg.jpg into a seamless looping 1200x440 Animated WebP
with crisp 2x-supersampled Playwright HTML/CSS typography & cosmic glass overlay,
physically calibrated atmospheric VFX, and rounded 20px glowing glass framing.
"""

from __future__ import annotations

import math
import os
import tempfile
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

# ---------------------------------------------------------------------------
# Paths & Output Specs
# ---------------------------------------------------------------------------
REPO_ROOT = Path("/Users/teamscs/.gemini/antigravity/scratch/Marshal-Nguyen")
RAW_BG_PATH = REPO_ROOT / "assets" / "raw" / "footer-outro-bg.jpg"
OUTPUT_WEBP = REPO_ROOT / "assets" / "footer-outro.webp"

OUT_W = 1200
OUT_H = 440
N_FRAMES = 28
FRAME_DURATION_MS = 80
CORNER_RADIUS = 20

# Source vertical crop band on 1344x756 raw artwork:
# Preserves waving 3D GitHub robot + neon glass balcony (left),
# clean starry midnight sky (center), and luminous planet + shuttles + skyline (right).
CROP_Y0 = 188
CROP_H = 493  # 1344 / 493 = 2.7262 vs 1200 / 440 = 2.7273


# ---------------------------------------------------------------------------
# Geometric Helpers
# ---------------------------------------------------------------------------
def fit_circle(points: list[Tuple[float, float]]) -> Tuple[float, float, float]:
    """Least-squares circle fit (cx, cy, r) for planet limb alignment."""
    xs = np.array([p[0] for p in points], dtype=np.float64)
    ys = np.array([p[1] for p in points], dtype=np.float64)
    A = np.column_stack([2 * xs, 2 * ys, np.ones_like(xs)])
    b = xs**2 + ys**2
    sol, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
    cx, cy, c = sol
    r = math.sqrt(c + cx**2 + cy**2)
    return float(cx), float(cy), float(r)


def make_rounded_mask(width: int, height: int, radius: int, scale: int = 4) -> np.ndarray:
    """Supersampled antialiased rounded-rectangle alpha mask in [0.0, 1.0]."""
    hi_w, hi_h, hi_r = width * scale, height * scale, radius * scale
    mask = Image.new("L", (hi_w, hi_h), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([(0, 0), (hi_w - 1, hi_h - 1)], radius=hi_r, fill=255)
    mask = mask.resize((width, height), Image.Resampling.LANCZOS)
    return np.asarray(mask, dtype=np.float32) / 255.0


def build_base_background() -> np.ndarray:
    """Load raw 3D key art, apply exact panoramic vertical crop, return float32 RGB [0, 1]."""
    im = Image.open(RAW_BG_PATH).convert("RGB")
    src_w, src_h = im.size
    assert src_w == 1344 and src_h == 756, f"Unexpected raw size: {im.size}"
    cropped = im.crop((0, CROP_Y0, src_w, CROP_Y0 + CROP_H))
    resized = cropped.resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)
    return np.asarray(resized, dtype=np.float32) / 255.0


# ---------------------------------------------------------------------------
# Playwright 2x Supersampled Typography, Glass Pill & Hairline Frame Renderer
# ---------------------------------------------------------------------------
def render_typography_and_frame() -> Tuple[np.ndarray, np.ndarray, Tuple[float, float]]:
    """
    Render:
      1) Transparent RGBA typography + cosmic glass status pill overlay (1200x440)
      2) Transparent RGBA rounded 20px glowing violet-cyan hairline glass border (1200x440)
      3) Exact pixel center (dot_x, dot_y) of the emerald availability dot for live pulse VFX
    """
    typo_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {OUT_W}px;
    height: {OUT_H}px;
    background: transparent;
    overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
  }}

  /* Soft atmospheric cosmic backdrop scrim behind center text only */
  .scrim {{
    position: absolute;
    left: 29%;
    top: 10%;
    width: 45%;
    height: 80%;
    background: radial-gradient(
      ellipse 54% 50% at 50% 50%,
      rgba(4, 7, 20, 0.56) 0%,
      rgba(4, 7, 20, 0.30) 52%,
      rgba(4, 7, 20, 0.0) 100%
    );
    pointer-events: none;
  }}

  /* Centered cleanly in open starry center-mid zone */
  .hero-copy {{
    position: absolute;
    left: 33%;
    width: 38%;
    top: 52%;
    transform: translateY(-50%);
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }}

  .eyebrow {{
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.28em;
    color: #94A3B8;
    text-transform: uppercase;
    margin-bottom: 14px;
    padding-left: 0.28em; /* visually center tracked text */
    text-shadow: 0 1px 10px rgba(2, 6, 23, 0.9);
    white-space: nowrap;
  }}

  .headline-wrap {{
    filter: drop-shadow(0 6px 22px rgba(2, 6, 23, 0.85))
            drop-shadow(0 0 18px rgba(139, 92, 246, 0.22));
    margin-bottom: 20px;
  }}

  .headline {{
    font-size: 34px;
    font-weight: 700;
    line-height: 1.16;
    letter-spacing: -0.02em;
    background: linear-gradient(
      118deg,
      #FFFFFF 8%,
      #F1E8FF 34%,
      #A855F7 64%,
      #38BDF8 96%
    );
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    white-space: nowrap;
  }}

  .status-pill {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 7px 15px;
    border-radius: 999px;
    border: 1px solid rgba(139, 92, 246, 0.38);
    background: linear-gradient(
      180deg,
      rgba(15, 23, 52, 0.78) 0%,
      rgba(8, 14, 34, 0.72) 100%
    );
    box-shadow:
      inset 0 1px 0 rgba(255, 255, 255, 0.12),
      0 8px 24px rgba(2, 6, 23, 0.55),
      0 0 16px rgba(139, 92, 246, 0.14);
    margin-bottom: 15px;
    white-space: nowrap;
  }}

  .emerald-dot {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #A7F3D0 0%, #34D399 45%, #10B981 100%);
    box-shadow: 0 0 6px rgba(52, 211, 153, 0.9), 0 0 12px rgba(16, 185, 129, 0.55);
    flex-shrink: 0;
  }}

  .pill-text {{
    font-size: 11.5px;
    font-weight: 500;
    letter-spacing: 0.015em;
    color: #E2E8F0;
    white-space: nowrap;
  }}

  .pill-sep {{
    color: rgba(148, 163, 184, 0.72);
    margin: 0 2px;
  }}

  .caption {{
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.04em;
    color: #94A3B8;
    text-shadow: 0 1px 10px rgba(2, 6, 23, 0.95);
    white-space: nowrap;
  }}

  .caption .handle {{
    color: #CBD5E1;
    font-weight: 600;
  }}
</style>
</head>
<body>
  <div class="scrim"></div>
  <div class="hero-copy">
    <div class="eyebrow">BUILD &nbsp;•&nbsp; AUTOMATE &nbsp;•&nbsp; INNOVATE</div>
    <div class="headline-wrap">
      <div class="headline">Let's Build Something<br/>Amazing Together.</div>
    </div>
    <div class="status-pill">
      <span class="emerald-dot" id="statusDot"></span>
      <span class="pill-text">Available<span class="pill-sep"> · </span>Ho Chi Minh City (GMT+7)<span class="pill-sep"> · </span>Reply &lt; 2h</span>
    </div>
    <div class="caption">Nguyễn Văn Trường Giang &nbsp;·&nbsp; <span class="handle">@Marshal-Nguyen</span></div>
  </div>
</body>
</html>
"""

    frame_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {OUT_W}px;
    height: {OUT_H}px;
    background: transparent;
    overflow: hidden;
  }}
  svg {{
    display: block;
    width: {OUT_W}px;
    height: {OUT_H}px;
  }}
</style>
</head>
<body>
  <svg width="{OUT_W}" height="{OUT_H}" viewBox="0 0 {OUT_W} {OUT_H}" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="glassBorderGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.78" />
        <stop offset="32%" stop-color="#8B5CF6" stop-opacity="0.62" />
        <stop offset="68%" stop-color="#A855F7" stop-opacity="0.66" />
        <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.82" />
      </linearGradient>
      <linearGradient id="topSheenGrad" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.06" />
        <stop offset="35%" stop-color="#E0F2FE" stop-opacity="0.26" />
        <stop offset="65%" stop-color="#DDD6FE" stop-opacity="0.22" />
        <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.06" />
      </linearGradient>
      <filter id="rimGlow" x="-4%" y="-4%" width="108%" height="108%">
        <feGaussianBlur stdDeviation="2.2" result="blur" />
        <feMerge>
          <feMergeNode in="blur" />
          <feMergeNode in="SourceGraphic" />
        </feMerge>
      </filter>
    </defs>

    <!-- Soft inner subtle glow -->
    <rect x="1.25" y="1.25" width="{OUT_W - 2.5}" height="{OUT_H - 2.5}"
          rx="{CORNER_RADIUS - 1}" ry="{CORNER_RADIUS - 1}"
          fill="none" stroke="url(#glassBorderGrad)" stroke-width="2.0"
          opacity="0.45" filter="url(#rimGlow)" />

    <!-- Crisp 1.5px glowing violet-cyan hairline glass frame -->
    <rect x="0.75" y="0.75" width="{OUT_W - 1.5}" height="{OUT_H - 1.5}"
          rx="{CORNER_RADIUS - 0.75}" ry="{CORNER_RADIUS - 0.75}"
          fill="none" stroke="url(#glassBorderGrad)" stroke-width="1.5" />

    <!-- Ultra-delicate inner specular glass edge -->
    <rect x="2.25" y="2.25" width="{OUT_W - 4.5}" height="{OUT_H - 4.5}"
          rx="{CORNER_RADIUS - 2.25}" ry="{CORNER_RADIUS - 2.25}"
          fill="none" stroke="url(#topSheenGrad)" stroke-width="0.9" />
  </svg>
</body>
</html>
"""

    with tempfile.TemporaryDirectory() as tmpdir:
        typo_png = os.path.join(tmpdir, "typo_2x.png")
        frame_png = os.path.join(tmpdir, "frame_2x.png")

        with sync_playwright() as p:
            browser = p.chromium.launch()
            context = browser.new_context(
                viewport={"width": OUT_W, "height": OUT_H},
                device_scale_factor=2,
            )
            page = context.new_page()

            page.set_content(typo_html, wait_until="load")
            dot_box = page.locator("#statusDot").bounding_box()
            assert dot_box is not None, "Could not locate #statusDot"
            dot_center = (
                dot_box["x"] + dot_box["width"] * 0.5,
                dot_box["y"] + dot_box["height"] * 0.5,
            )
            page.screenshot(path=typo_png, omit_background=True)

            page.set_content(frame_html, wait_until="load")
            page.screenshot(path=frame_png, omit_background=True)

            browser.close()

        typo_im = Image.open(typo_png).convert("RGBA").resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)
        frame_im = Image.open(frame_png).convert("RGBA").resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)

    typo_arr = np.asarray(typo_im, dtype=np.float32) / 255.0
    frame_arr = np.asarray(frame_im, dtype=np.float32) / 255.0
    return typo_arr, frame_arr, dot_center


# ---------------------------------------------------------------------------
# Cinema VFX Precomputation & Per-Frame Renderer
# ---------------------------------------------------------------------------
def build_vfx_fields(dot_center: Tuple[float, float]):
    """Precompute static spatial masks & deterministic particle catalogs for fast, crisp compositing."""
    yy, xx = np.mgrid[0:OUT_H, 0:OUT_W].astype(np.float32)

    # 1) Planet horizon curvature fit (measured from raw artwork limb in 1200x440 coords)
    limb_pts = [
        (799.0, 180.0),
        (817.0, 109.0),
        (848.0, 51.0),
        (902.0, 4.0),
    ]
    p_cx, p_cy, p_r = fit_circle(limb_pts)
    dist_planet = np.hypot(xx - p_cx, yy - p_cy)
    dist_limb = np.abs(dist_planet - p_r)

    # Mask planet limb glow to upper-right visible curve (smoothly fading into clouds below y=185)
    vertical_fade = np.clip((255.0 - yy) / 95.0, 0.0, 1.0) ** 1.5
    horiz_fade = np.clip((xx - 755.0) / 55.0, 0.0, 1.0)
    limb_vis = vertical_fade * horiz_fade

    planet_rim_tight = np.exp(-0.5 * (dist_limb / 10.5) ** 2) * limb_vis
    planet_rim_wide = np.exp(-0.5 * (dist_limb / 38.0) ** 2) * limb_vis

    # 2) Robot glowing GitHub hoodie logo (x=235, y=252) & subtle glowing eye breath
    d_logo = np.hypot(xx - 235.0, yy - 252.0)
    logo_core = np.exp(-0.5 * (d_logo / 18.0) ** 2)
    logo_halo = np.exp(-0.5 * (d_logo / 52.0) ** 2)

    d_eye_l = np.hypot((xx - 201.0) / 14.0, (yy - 145.0) / 11.0)
    d_eye_r = np.hypot((xx - 259.0) / 14.0, (yy - 145.0) / 11.0)
    eyes_glow = np.exp(-0.5 * d_eye_l**2) + np.exp(-0.5 * d_eye_r**2)

    # Subtle cyan shimmer on neon glass balcony front corner rail
    # Segment from (165, 434) to (438, 384)
    bx0, by0, bx1, by1 = 165.0, 434.0, 438.0, 384.0
    bdx, bdy = bx1 - bx0, by1 - by0
    blen2 = bdx * bdx + bdy * bdy
    bu = np.clip(((xx - bx0) * bdx + (yy - by0) * bdy) / blen2, 0.0, 1.0)
    bpx = bx0 + bu * bdx
    bpy = by0 + bu * bdy
    balcony_rail = np.exp(-0.5 * (np.hypot(xx - bpx, yy - bpy) / 9.0) ** 2) * (np.maximum(0.0, np.sin(np.pi * bu)) ** 0.5)

    # 3) Flying sci-fi shuttle plasma trail geometry
    def make_trail_field(x0: float, y0: float, x1: float, y1: float, width0: float, width1: float):
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        rel_x, rel_y = xx - x0, yy - y0
        along = rel_x * ux + rel_y * uy
        perp = np.abs(rel_x * nx + rel_y * ny)
        u = along / L
        in_range = (u >= -0.06) & (u <= 1.08)
        u_clamped = np.clip(u, 0.0, 1.0)
        sigma = width0 + (width1 - width0) * u_clamped
        # Fade gently at start and taper smoothly toward tail tip
        env_start = np.clip((u + 0.06) / 0.14, 0.0, 1.0)
        env_end = np.clip((1.05 - u) / 0.85, 0.0, 1.0) ** 1.45
        mask = np.where(in_range, np.exp(-0.5 * (perp / sigma) ** 2) * env_start * env_end, 0.0)
        return mask.astype(np.float32), u_clamped.astype(np.float32)

    # Main shuttle plasma exhaust (engines at 1063,129 -> trailing to 1148,97)
    shuttle_main_mask, shuttle_main_u = make_trail_field(1062.0, 129.0, 1152.0, 96.0, 4.2, 13.0)
    shuttle_main_core, _ = make_trail_field(1062.0, 129.0, 1118.0, 108.0, 2.0, 5.0)
    shuttle_belly = np.exp(-0.5 * (np.hypot((xx - 1024.0) / 22.0, (yy - 149.0) / 10.0) ** 2))

    # Escort shuttles subtle trails
    escort1_mask, escort1_u = make_trail_field(872.0, 130.0, 906.0, 137.0, 1.8, 4.5)
    escort2_mask, escort2_u = make_trail_field(961.0, 297.0, 994.0, 282.0, 2.2, 5.5)

    # 4) Twinkling cosmic stars catalog (physically outside the planet disc!)
    rng = np.random.default_rng(20260901)
    stars = []
    attempts = 0
    while len(stars) < 46 and attempts < 600:
        attempts += 1
        # Bias toward open starry center & upper sky
        if len(stars) < 34:
            sx = float(rng.uniform(330.0, 845.0))
            sy = float(rng.uniform(14.0, 285.0))
        else:
            sx = float(rng.uniform(35.0, 335.0))
            sy = float(rng.uniform(14.0, 102.0))

        # Physically exclude stars overlapping the solid blue planet disc
        if math.hypot(sx - p_cx, sy - p_cy) < p_r + 14.0:
            continue
        # Avoid crowding right over the robot face
        if 95.0 <= sx <= 325.0 and 55.0 <= sy <= 310.0:
            continue

        is_flare = len(stars) in (2, 7, 13, 19, 27, 36)
        radius = float(rng.uniform(1.05, 1.55) if is_flare else rng.uniform(0.75, 1.25))
        freq = 1 if rng.random() < 0.65 else 2
        phase = float(rng.uniform(0.0, 2.0 * math.pi))
        base_int = float(rng.uniform(0.10, 0.24))
        amp = float(rng.uniform(0.45, 0.85) if is_flare else rng.uniform(0.28, 0.62))
        tint_choice = rng.random()
        if tint_choice < 0.45:
            color = np.array([0.82, 0.95, 1.00], dtype=np.float32)  # crisp ice-white
        elif tint_choice < 0.80:
            color = np.array([0.42, 0.82, 1.00], dtype=np.float32)  # cyan star
        else:
            color = np.array([0.76, 0.62, 1.00], dtype=np.float32)  # soft lavender star

        stars.append({
            "x": sx,
            "y": sy,
            "r": radius,
            "flare": is_flare,
            "freq": freq,
            "phase": phase,
            "base": base_int,
            "amp": amp,
            "color": color,
        })

    # 5) 18 delicate translucent cyan/violet floating bokeh light motes drifting upward
    motes = []
    # Curated x-zones so motes feel balanced across lower-left garden/balcony,
    # lower-center valley, open cosmic periphery, and right canyon mist
    mote_specs = [
        # (x0, y_min, y_max, radius, sway_amp, is_cyan)
        (42, 220, 420, 4.4, 7.0, False),
        (88, 120, 360, 3.2, 5.5, True),
        (145, 290, 435, 3.8, 6.0, True),
        (295, 260, 425, 4.8, 7.5, True),
        (348, 180, 395, 3.0, 5.0, False),
        (385, 285, 435, 5.2, 8.0, True),
        (442, 295, 435, 3.6, 6.5, False),
        (510, 305, 435, 4.2, 7.0, True),
        (578, 315, 438, 2.9, 5.0, False),
        (648, 305, 435, 4.6, 8.5, True),
        (722, 285, 432, 3.5, 6.0, False),
        (775, 240, 420, 5.4, 7.5, True),
        (838, 265, 430, 3.3, 5.5, False),
        (912, 275, 432, 4.4, 6.5, True),
        (985, 250, 425, 3.8, 6.0, False),
        (1060, 265, 430, 4.9, 7.0, True),
        (1132, 230, 415, 3.4, 5.5, False),
        (415, 42, 165, 2.8, 5.0, True),
    ]
    for i, (x0, y_min, y_max, rad, sway, is_cyan) in enumerate(mote_specs):
        phase0 = float((i * 0.61803398875 + 0.13) % 1.0)
        sway_phase = float(rng.uniform(0.0, 2.0 * math.pi))
        opacity = float(rng.uniform(0.24, 0.44))
        color = (
            np.array([0.28, 0.78, 0.99], dtype=np.float32)
            if is_cyan
            else np.array([0.69, 0.40, 0.99], dtype=np.float32)
        )
        motes.append({
            "x0": float(x0),
            "y_min": float(y_min),
            "y_max": float(y_max),
            "r": float(rad),
            "sway": float(sway),
            "phase0": phase0,
            "sway_phase": sway_phase,
            "opacity": opacity,
            "color": color,
        })

    # 6) Emerald status dot live pulse field
    dot_x, dot_y = dot_center
    d_dot = np.hypot(xx - dot_x, yy - dot_y)
    dot_halo = np.exp(-0.5 * (d_dot / 7.5) ** 2)

    return {
        "xx": xx,
        "yy": yy,
        "planet_rim_tight": planet_rim_tight,
        "planet_rim_wide": planet_rim_wide,
        "logo_core": logo_core,
        "logo_halo": logo_halo,
        "eyes_glow": eyes_glow,
        "balcony_rail": balcony_rail,
        "shuttle_main_mask": shuttle_main_mask,
        "shuttle_main_u": shuttle_main_u,
        "shuttle_main_core": shuttle_main_core,
        "shuttle_belly": shuttle_belly,
        "escort1_mask": escort1_mask,
        "escort1_u": escort1_u,
        "escort2_mask": escort2_mask,
        "escort2_u": escort2_u,
        "stars": stars,
        "motes": motes,
        "dot_halo": dot_halo,
    }


def add_star(buf: np.ndarray, sx: float, sy: float, r: float, color: np.ndarray, intensity: float, flare: bool):
    """Additive crisp star + optional 4-point diffraction spikes inside a small ROI."""
    if intensity <= 0.005:
        return
    pad = int(math.ceil(r * 10)) if flare else int(math.ceil(r * 5))
    x0 = max(0, int(sx) - pad)
    x1 = min(OUT_W, int(sx) + pad + 1)
    y0 = max(0, int(sy) - pad)
    y1 = min(OUT_H, int(sy) + pad + 1)
    if x0 >= x1 or y0 >= y1:
        return

    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx = xx - sx
    dy = yy - sy
    d2 = dx * dx + dy * dy

    glow = np.exp(-0.5 * d2 / (r * r))
    if flare:
        # Soft outer bloom + razor-thin 4-point cross flare
        bloom = 0.28 * np.exp(-0.5 * d2 / ((r * 3.0) ** 2))
        ray_h = 0.52 * np.exp(-np.abs(dy) / 0.85) * np.exp(-np.abs(dx) / (r * 5.2))
        ray_v = 0.52 * np.exp(-np.abs(dx) / 0.85) * np.exp(-np.abs(dy) / (r * 5.2))
        glow = glow + bloom + ray_h + ray_v

    buf[y0:y1, x0:x1] += (glow * intensity)[:, :, None] * color[None, None, :]


def add_shooting_star(buf: np.ndarray, t: float):
    """1 delicate cyan-white shooting star gliding across the upper-center open sky once per loop."""
    t_start, t_end = 0.16, 0.50
    if not (t_start <= t <= t_end):
        return
    p = (t - t_start) / (t_end - t_start)
    # Smooth bell fade-in & fade-out -> zero pop, zero loop seam
    env = math.sin(math.pi * p) ** 1.15
    if env <= 0.01:
        return

    # Glide across clean upper-center starry sky (well above headline & clear of planet/robot)
    sx0, sy0 = 728.0, 22.0
    sx1, sy1 = 452.0, 90.0
    hx = sx0 + (sx1 - sx0) * p
    hy = sy0 + (sy1 - sy0) * p

    # Unit vector pointing from head BACK toward tail
    dx, dy = sx0 - sx1, sy0 - sy1
    L = math.hypot(dx, dy)
    tx, ty = dx / L, dy / L
    nx, ny = -ty, tx
    tail_len = 72.0

    # Bounding ROI around head + tail
    min_x = max(0, int(min(hx, hx + tx * tail_len)) - 14)
    max_x = min(OUT_W, int(max(hx, hx + tx * tail_len)) + 15)
    min_y = max(0, int(min(hy, hy + ty * tail_len)) - 14)
    max_y = min(OUT_H, int(max(hy, hy + ty * tail_len)) + 15)
    if min_x >= max_x or min_y >= max_y:
        return

    yy, xx = np.mgrid[min_y:max_y, min_x:max_x].astype(np.float32)
    rx = xx - hx
    ry = yy - hy
    along = rx * tx + ry * ty
    perp = np.abs(rx * nx + ry * ny)

    # Tapered luminous tail
    u = along / tail_len
    valid = (u >= -0.04) & (u <= 1.0)
    u_pos = np.clip(u, 0.0, 1.0)
    sigma_core = 0.85 + 0.55 * u_pos
    sigma_glow = 2.6 + 1.8 * u_pos

    tail_falloff = np.where(valid, ((1.0 - u_pos) ** 1.9) * np.clip((u + 0.04) / 0.06, 0.0, 1.0), 0.0)
    streak_core = tail_falloff * np.exp(-0.5 * (perp / sigma_core) ** 2)
    streak_glow = tail_falloff * np.exp(-0.5 * (perp / sigma_glow) ** 2)

    # Crisp pinpoint head bloom
    d_head = np.hypot(rx, ry)
    head_core = np.exp(-0.5 * (d_head / 1.7) ** 2)
    head_halo = 0.42 * np.exp(-0.5 * (d_head / 5.5) ** 2)

    cyan = np.array([0.36, 0.86, 1.00], dtype=np.float32)
    white = np.array([0.96, 0.99, 1.00], dtype=np.float32)

    roi = buf[min_y:max_y, min_x:max_x]
    roi += (streak_glow * 0.42 * env)[:, :, None] * cyan[None, None, :]
    roi += (streak_core * 0.85 * env)[:, :, None] * white[None, None, :]
    roi += (head_halo * env)[:, :, None] * cyan[None, None, :]
    roi += (head_core * 1.10 * env)[:, :, None] * white[None, None, :]


def add_bokeh_motes(buf: np.ndarray, motes: list[dict], t: float):
    """Render 18 translucent cyan/violet floating bokeh light motes drifting gently upward."""
    for m in motes:
        # Seamless upward wrap-around modulo
        frac = (m["phase0"] - t) % 1.0
        cy = m["y_min"] + frac * (m["y_max"] - m["y_min"])
        cx = m["x0"] + m["sway"] * math.sin(2.0 * math.pi * t + m["sway_phase"])

        # Smooth fade at wrap boundaries (frac=0 top, frac=1 bottom) -> zero pop
        alpha = m["opacity"] * (max(0.0, math.sin(math.pi * frac)) ** 1.35)
        if alpha <= 0.008:
            continue

        r = m["r"]
        pad = int(math.ceil(r * 3.2))
        x0 = max(0, int(cx) - pad)
        x1 = min(OUT_W, int(cx) + pad + 1)
        y0 = max(0, int(cy) - pad)
        y1 = min(OUT_H, int(cy) + pad + 1)
        if x0 >= x1 or y0 >= y1:
            continue

        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.hypot(xx - cx, yy - cy)

        # Soft bokeh orb: translucent inner disc + soft rim glow
        disc = np.clip(1.0 - (d / (r * 1.15)) ** 2.4, 0.0, 1.0)
        halo = 0.55 * np.exp(-0.5 * (d / (r * 1.15)) ** 2)
        core = 0.35 * np.exp(-0.5 * (d / (r * 0.45)) ** 2)
        profile = (0.45 * disc + halo + core) * alpha

        buf[y0:y1, x0:x1] += profile[:, :, None] * m["color"][None, None, :]


def alpha_over(dst_rgb: np.ndarray, overlay_rgba: np.ndarray) -> np.ndarray:
    """Standard Porter-Duff 'over' composite of RGBA overlay onto float32 RGB canvas."""
    a = overlay_rgba[:, :, 3:4]
    rgb = overlay_rgba[:, :, :3]
    return dst_rgb * (1.0 - a) + rgb * a


def screen_blend(base: np.ndarray, add: np.ndarray) -> np.ndarray:
    """Cinema screen blend prevents harsh channel clipping in highlights."""
    add_c = np.clip(add, 0.0, 1.0)
    return 1.0 - (1.0 - base) * (1.0 - add_c)


def render_frame(
    frame_idx: int,
    base_rgb: np.ndarray,
    vfx: dict,
    typo_rgba: np.ndarray,
    frame_rgba: np.ndarray,
    rounded_mask: np.ndarray,
) -> Image.Image:
    """Render one exact seamless periodic loop frame at t = frame_idx / N_FRAMES."""
    t = frame_idx / float(N_FRAMES)
    two_pi_t = 2.0 * math.pi * t

    # Accumulate additive/screen light energy in float32
    light = np.zeros_like(base_rgb)

    # 1) Breathing cyan-blue glow on robot hoodie logo (+ subtle eye & balcony harmony)
    breath_robot = 0.5 + 0.5 * math.sin(two_pi_t)
    cyan_logo = np.array([0.22, 0.78, 1.00], dtype=np.float32)
    ice_core = np.array([0.65, 0.94, 1.00], dtype=np.float32)
    light += (vfx["logo_halo"] * (0.07 + 0.20 * breath_robot))[:, :, None] * cyan_logo
    light += (vfx["logo_core"] * (0.05 + 0.19 * breath_robot))[:, :, None] * ice_core
    light += (vfx["eyes_glow"] * (0.02 + 0.06 * breath_robot))[:, :, None] * cyan_logo
    light += (vfx["balcony_rail"] * (0.02 + 0.07 * (0.5 + 0.5 * math.sin(two_pi_t + 0.8))))[:, :, None] * cyan_logo

    # 2) Breathing cyan-blue radial glow along the luminous blue planet horizon rim
    breath_planet = 0.5 + 0.5 * math.sin(two_pi_t - 0.85)
    planet_blue = np.array([0.24, 0.68, 1.00], dtype=np.float32)
    planet_ice = np.array([0.58, 0.90, 1.00], dtype=np.float32)
    light += (vfx["planet_rim_wide"] * (0.04 + 0.17 * breath_planet))[:, :, None] * planet_blue
    light += (vfx["planet_rim_tight"] * (0.06 + 0.22 * breath_planet))[:, :, None] * planet_ice

    # 3) Soft glowing plasma trail pulse behind flying sci-fi shuttle(s)
    # Two traveling plasma waves per seamless loop (freq = 2)
    wave_main = 0.58 + 0.42 * np.sin(2.0 * two_pi_t - vfx["shuttle_main_u"] * 4.5)
    pulse_main = 0.65 + 0.35 * math.sin(2.0 * two_pi_t + 0.4)
    plasma_outer = np.array([0.36, 0.66, 1.00], dtype=np.float32)
    plasma_core = np.array([0.78, 0.94, 1.00], dtype=np.float32)
    light += (vfx["shuttle_main_mask"] * wave_main * 0.34)[:, :, None] * plasma_outer
    light += (vfx["shuttle_main_core"] * pulse_main * 0.40)[:, :, None] * plasma_core
    light += (vfx["shuttle_belly"] * (0.06 + 0.14 * pulse_main))[:, :, None] * cyan_logo

    # Escort shuttles subtle plasma pulses
    wave_e1 = 0.55 + 0.45 * np.sin(2.0 * two_pi_t - vfx["escort1_u"] * 4.0 + 1.1)
    wave_e2 = 0.55 + 0.45 * np.sin(2.0 * two_pi_t - vfx["escort2_u"] * 4.0 + 2.3)
    light += (vfx["escort1_mask"] * wave_e1 * 0.24)[:, :, None] * plasma_core
    light += (vfx["escort2_mask"] * wave_e2 * 0.28)[:, :, None] * np.array([0.58, 0.72, 1.00], dtype=np.float32)

    # 4) Twinkling cosmic stars + 1 delicate cyan-white shooting star
    for s in vfx["stars"]:
        twinkle = s["base"] + s["amp"] * (0.5 + 0.5 * math.sin(two_pi_t * s["freq"] + s["phase"]))
        add_star(light, s["x"], s["y"], s["r"], s["color"], twinkle, s["flare"])

    add_shooting_star(light, t)

    # 5) 18 floating translucent cyan/violet bokeh motes drifting gently upward
    add_bokeh_motes(light, vfx["motes"], t)

    # Screen-blend all atmospheric VFX onto the 3D artwork (preserves contrast & highlights)
    comp = screen_blend(base_rgb, light)

    # 6) Composite crisp 2x-supersampled Playwright typography + cosmic glass pill
    comp = alpha_over(comp, typo_rgba)

    # 7) Live breathing emerald pulse halo synced on the status pill dot
    dot_pulse = 0.5 + 0.5 * math.sin(two_pi_t)
    emerald = np.array([0.20, 0.88, 0.62], dtype=np.float32)
    comp = screen_blend(comp, (vfx["dot_halo"] * (0.10 + 0.34 * dot_pulse))[:, :, None] * emerald)

    # 8) Composite glowing 1.5px violet-cyan hairline glass frame
    comp = alpha_over(comp, frame_rgba)

    # 9) Apply supersampled 20px rounded corner alpha mask
    rgb_u8 = np.clip(np.round(comp * 255.0), 0, 255).astype(np.uint8)
    alpha_u8 = np.clip(np.round(rounded_mask * 255.0), 0, 255).astype(np.uint8)
    rgba_u8 = np.dstack([rgb_u8, alpha_u8])
    return Image.fromarray(rgba_u8, mode="RGBA")


def main():
    print(f"[1/4] Loading raw artwork: {RAW_BG_PATH}")
    base_rgb = build_base_background()

    print("[2/4] Rendering 2x-supersampled typography, glass pill & hairline frame via Playwright...")
    typo_rgba, frame_rgba, dot_center = render_typography_and_frame()
    print(f"      Status dot calibrated at: ({dot_center[0]:.1f}, {dot_center[1]:.1f})")

    print("[3/4] Precomputing VFX spatial fields & particle catalogs...")
    vfx = build_vfx_fields(dot_center)
    rounded_mask = make_rounded_mask(OUT_W, OUT_H, CORNER_RADIUS, scale=4)

    print(f"[4/4] Rendering {N_FRAMES} seamless frames ({OUT_W}x{OUT_H} @ {FRAME_DURATION_MS}ms)...")
    frames = [
        render_frame(i, base_rgb, vfx, typo_rgba, frame_rgba, rounded_mask)
        for i in range(N_FRAMES)
    ]

    OUTPUT_WEBP.parent.mkdir(parents=True, exist_ok=True)

    # Encode Animated WebP with minimize_size=False to avoid lossy sub-frame bounding-box seams
    # and auto-calibrate quality cleanly within the 800 KB - 1.6 MB budget.
    quality = 88
    for _ in range(5):
        frames[0].save(
            OUTPUT_WEBP,
            format="WEBP",
            save_all=True,
            append_images=frames[1:],
            duration=FRAME_DURATION_MS,
            loop=0,
            quality=quality,
            method=5,
            minimize_size=False,
        )
        size_kb = OUTPUT_WEBP.stat().st_size / 1024.0
        print(f"      Encoded quality={quality} -> {size_kb:.1f} KB ({size_kb/1024.0:.2f} MB)")
        if 800.0 <= size_kb <= 1600.0:
            break
        elif size_kb > 1600.0:
            quality = max(72, quality - 4)
        else:
            quality = min(96, quality + 3)

    # Verify animated WebP metadata
    with Image.open(OUTPUT_WEBP) as check:
        print(
            f"[DONE] {OUTPUT_WEBP} | size={check.size} | is_animated={check.is_animated} "
            f"| n_frames={check.n_frames} | bytes={OUTPUT_WEBP.stat().st_size:,} "
            f"({OUTPUT_WEBP.stat().st_size / 1024.0:.1f} KB)"
        )
        assert check.size == (OUT_W, OUT_H), f"Wrong size: {check.size}"
        assert check.is_animated, "Output WebP is NOT animated!"
        assert check.n_frames == N_FRAMES, f"Expected {N_FRAMES} frames, got {check.n_frames}"


if __name__ == "__main__":
    main()
