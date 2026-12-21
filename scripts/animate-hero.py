#!/usr/bin/env python3
"""
Cinema-grade seamless looping Animated WebP VFX compositor for Marshal-Nguyen Hero Banner.

Source:  /Users/teamscs/.gemini/antigravity/scratch/Marshal-Nguyen/assets/raw/hero-source.jpg (1672x941)
Output:  /Users/teamscs/.gemini/antigravity/scratch/Marshal-Nguyen/assets/hero-animated.webp (1200x675, 36 frames, 75ms)

All animations use exact periodic functions over t = frame / N (sin(2*pi*k*t), cos(2*pi*k*t),
or modulo-wrapped lifecycles with sin(pi*u) envelopes) so frame N-1 loops back to frame 0
with zero discontinuity.
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# ---------------------------------------------------------------------------
# Paths & Encoding Configuration
# ---------------------------------------------------------------------------
ROOT = Path("/Users/teamscs/.gemini/antigravity/scratch/Marshal-Nguyen")
SOURCE_PATH = ROOT / "assets" / "raw" / "hero-source.jpg"
OUTPUT_PATH = ROOT / "assets" / "hero-animated.webp"

WIDTH = 1200
HEIGHT = 675
NUM_FRAMES = 36
DURATION_MS = 75  # 13.33 fps -> 2.70s seamless loop
CORNER_RADIUS = 20
WEBP_QUALITY = 86
WEBP_METHOD = 5

# ---------------------------------------------------------------------------
# Exact Mapped Coordinates (Normalized 0..1 verified against hero-source.jpg)
# ---------------------------------------------------------------------------
HOLO_PANELS: List[List[Tuple[float, float]]] = [
    # Panel 1: AI Automation
    [(0.035, 0.125), (0.164, 0.197), (0.161, 0.312), (0.031, 0.251)],
    # Panel 2: E-commerce
    [(0.189, 0.140), (0.303, 0.207), (0.299, 0.313), (0.186, 0.254)],
    # Panel 3: Web Development
    [(0.206, 0.289), (0.321, 0.343), (0.320, 0.440), (0.204, 0.391)],
    # Panel 4: UI/UX Design
    [(0.224, 0.422), (0.324, 0.464), (0.322, 0.550), (0.223, 0.514)],
]

LAPTOP_SCREEN_POLY: List[Tuple[float, float]] = [
    (0.185, 0.540),
    (0.260, 0.534),
    (0.244, 0.654),
    (0.185, 0.648),
]

HERO_STARS = [
    # (nx, ny, radius_px, arm_len_px, phase, color_rgb)
    (0.653, 0.116, 2.4, 20.0, 0.00, (225, 246, 255)),  # Real bright star in artwork
    (0.484, 0.102, 1.8, 12.0, 0.32, (205, 236, 255)),  # Upper center
    (0.415, 0.118, 1.7, 11.0, 0.61, (215, 228, 255)),  # Upper left-center (clear of top hairline)
    (0.585, 0.056, 1.8, 12.0, 0.84, (210, 240, 255)),  # Upper right-center
]


# ---------------------------------------------------------------------------
# Geometry & Mask Helpers
# ---------------------------------------------------------------------------
def make_polygon_mask(
    poly_norm: List[Tuple[float, float]],
    w: int,
    h: int,
    feather: float = 2.0,
) -> np.ndarray:
    """Create a smooth float32 [0..1] polygon mask."""
    img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(img)
    pts = [(px * w, py * h) for px, py in poly_norm]
    draw.polygon(pts, fill=255)
    if feather > 0:
        img = img.filter(ImageFilter.GaussianBlur(radius=feather))
    return np.asarray(img, dtype=np.float32) / 255.0


def make_rounded_frame_assets(w: int, h: int, radius: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    Create 4x supersampled antialiased rounded-rectangle alpha mask (uint8)
    and a subtle 1px translucent glass inner rim highlight (float32 [0..1]).
    """
    ss = 4
    sw, sh, sr = w * ss, h * ss, radius * ss
    mask_hi = Image.new("L", (sw, sh), 0)
    d = ImageDraw.Draw(mask_hi)
    d.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=sr, fill=255)
    alpha_mask = np.asarray(
        mask_hi.resize((w, h), Image.Resampling.LANCZOS), dtype=np.uint8
    )

    # Subtle 1px inner border rim
    rim_hi = Image.new("L", (sw, sh), 0)
    dr = ImageDraw.Draw(rim_hi)
    dr.rounded_rectangle([ss // 2, ss // 2, sw - 1 - ss // 2, sh - 1 - ss // 2], radius=sr, outline=255, width=ss)
    rim_mask = np.asarray(
        rim_hi.resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32
    ) / 255.0
    return alpha_mask, rim_mask


def add_gaussian_spot(
    acc: np.ndarray,
    cx: float,
    cy: float,
    sigma_x: float,
    sigma_y: float,
    color_rgb: Tuple[float, float, float],
    intensity: float,
) -> None:
    """Accumulate an additive soft 2D Gaussian glow into float32 HxWx3 buffer `acc`."""
    if intensity <= 1e-4:
        return
    h, w, _ = acc.shape
    rx = int(math.ceil(sigma_x * 3.5))
    ry = int(math.ceil(sigma_y * 3.5))
    x0 = max(0, int(cx) - rx)
    x1 = min(w, int(cx) + rx + 1)
    y0 = max(0, int(cy) - ry)
    y1 = min(h, int(cy) + ry + 1)
    if x0 >= x1 or y0 >= y1:
        return

    xs = (np.arange(x0, x1, dtype=np.float32) - cx) / sigma_x
    ys = (np.arange(y0, y1, dtype=np.float32) - cy) / sigma_y
    g = np.exp(-0.5 * (ys[:, None] ** 2 + xs[None, :] ** 2)) * intensity
    acc[y0:y1, x0:x1, 0] += g * color_rgb[0]
    acc[y0:y1, x0:x1, 1] += g * color_rgb[1]
    acc[y0:y1, x0:x1, 2] += g * color_rgb[2]


def add_ring_glow(
    acc: np.ndarray,
    cx: float,
    cy: float,
    radius: float,
    ring_width: float,
    color_rgb: Tuple[float, float, float],
    intensity: float,
) -> None:
    """Accumulate a soft volumetric ring glow (ideal for Octocat / planet rim)."""
    if intensity <= 1e-4:
        return
    h, w, _ = acc.shape
    outer = int(math.ceil(radius + ring_width * 3.2))
    x0 = max(0, int(cx) - outer)
    x1 = min(w, int(cx) + outer + 1)
    y0 = max(0, int(cy) - outer)
    y1 = min(h, int(cy) + outer + 1)
    if x0 >= x1 or y0 >= y1:
        return

    xs = np.arange(x0, x1, dtype=np.float32) - cx
    ys = np.arange(y0, y1, dtype=np.float32) - cy
    dist = np.sqrt(ys[:, None] ** 2 + xs[None, :] ** 2)
    ring = np.exp(-0.5 * ((dist - radius) / ring_width) ** 2) * intensity
    acc[y0:y1, x0:x1, 0] += ring * color_rgb[0]
    acc[y0:y1, x0:x1, 1] += ring * color_rgb[1]
    acc[y0:y1, x0:x1, 2] += ring * color_rgb[2]


def add_cross_glint(
    acc: np.ndarray,
    cx: float,
    cy: float,
    core_sigma: float,
    arm_len: float,
    color_rgb: Tuple[float, float, float],
    intensity: float,
) -> None:
    """Add a crisp star core + delicate 4-point cinema diffraction cross-glint."""
    if intensity <= 1e-4:
        return
    h, w, _ = acc.shape
    rad = int(math.ceil(arm_len * 1.4))
    x0 = max(0, int(cx) - rad)
    x1 = min(w, int(cx) + rad + 1)
    y0 = max(0, int(cy) - rad)
    y1 = min(h, int(cy) + rad + 1)
    if x0 >= x1 or y0 >= y1:
        return

    dx = np.arange(x0, x1, dtype=np.float32) - cx
    dy = np.arange(y0, y1, dtype=np.float32) - cy
    dx2 = dx[None, :] ** 2
    dy2 = dy[:, None] ** 2

    core = np.exp(-0.5 * (dx2 + dy2) / (core_sigma ** 2))
    halo = 0.25 * np.exp(-0.5 * (dx2 + dy2) / ((core_sigma * 3.2) ** 2))
    # Horizontal & vertical razor-thin spikes
    spike_h = 0.62 * np.exp(-0.5 * dy2 / (0.85 ** 2)) * np.exp(-np.abs(dx[None, :]) / (arm_len * 0.42))
    spike_v = 0.62 * np.exp(-0.5 * dx2 / (0.85 ** 2)) * np.exp(-np.abs(dy[:, None]) / (arm_len * 0.42))

    field = np.clip(core + halo + spike_h + spike_v, 0.0, 1.35) * intensity
    acc[y0:y1, x0:x1, 0] += field * color_rgb[0]
    acc[y0:y1, x0:x1, 1] += field * color_rgb[1]
    acc[y0:y1, x0:x1, 2] += field * color_rgb[2]


def add_shooting_star(
    acc: np.ndarray,
    t: float,
    w: int,
    h: int,
) -> None:
    """Render one delicate glowing cyan-white meteor gliding across the upper-center dark sky."""
    t_start, t_end = 0.14, 0.50
    if not (t_start <= t <= t_end):
        return
    u = (t - t_start) / (t_end - t_start)  # 0..1
    # Smooth ease-out glide and sine bell fade envelope
    ease = 1.0 - (1.0 - u) ** 1.35
    envelope = math.sin(math.pi * u) ** 1.25

    x_start, y_start = 0.365 * w, 0.076 * h
    x_end, y_end = 0.590 * w, 0.164 * h
    hx = x_start + (x_end - x_start) * ease
    hy = y_start + (y_end - y_start) * ease

    vx = x_end - x_start
    vy = y_end - y_start
    vlen = math.hypot(vx, vy)
    ux, uy = vx / vlen, vy / vlen  # Direction of travel
    px, py = -uy, ux  # Perpendicular

    tail_len = 88.0 * (0.45 + 0.55 * envelope)

    # Local bounding box around the meteor head + tail
    tx = hx - ux * tail_len
    ty = hy - uy * tail_len
    pad = 16
    x0 = max(0, int(min(hx, tx)) - pad)
    x1 = min(w, int(max(hx, tx)) + pad + 1)
    y0 = max(0, int(min(hy, ty)) - pad)
    y1 = min(h, int(max(hy, ty)) + pad + 1)
    if x0 >= x1 or y0 >= y1:
        return

    xs = np.arange(x0, x1, dtype=np.float32) - hx
    ys = np.arange(y0, y1, dtype=np.float32) - hy
    # Projection backward along tail (s >= 0 behind head)
    s = -(xs[None, :] * ux + ys[:, None] * uy)
    d = np.abs(xs[None, :] * px + ys[:, None] * py)

    # Tapered width from head (1.35px) down to 0.35px along tail
    along = np.clip(s / max(tail_len, 1.0), 0.0, 1.0)
    sigma_perp = 1.25 * (1.0 - 0.68 * along) + 0.35
    in_tail = (s >= -2.5) & (s <= tail_len)
    tail_falloff = np.where(
        in_tail,
        np.exp(-s.clip(0.0) / (tail_len * 0.34)) * np.exp(-0.5 * (d / sigma_perp) ** 2),
        0.0,
    )
    # Soft outer cyan aura around tail
    aura_falloff = np.where(
        in_tail,
        0.24 * np.exp(-s.clip(0.0) / (tail_len * 0.42)) * np.exp(-0.5 * (d / (sigma_perp * 3.2)) ** 2),
        0.0,
    )
    # Crisp bright head
    dist2 = xs[None, :] ** 2 + ys[:, None] ** 2
    head = 1.15 * np.exp(-0.5 * dist2 / (1.8 ** 2)) + 0.35 * np.exp(-0.5 * dist2 / (5.2 ** 2))

    # White-hot head + electric cyan-blue tail
    strength = envelope * 0.88
    acc[y0:y1, x0:x1, 0] += (head * 245.0 + tail_falloff * 175.0 + aura_falloff * 75.0) * strength
    acc[y0:y1, x0:x1, 1] += (head * 252.0 + tail_falloff * 235.0 + aura_falloff * 195.0) * strength
    acc[y0:y1, x0:x1, 2] += (head * 255.0 + tail_falloff * 255.0 + aura_falloff * 255.0) * strength


# ---------------------------------------------------------------------------
# Procedural Deterministic Seeded Particles
# ---------------------------------------------------------------------------
def build_starfield(w: int, h: int, panel_union: np.ndarray, base_luma: np.ndarray) -> List[dict]:
    """Generate 40 pinpoint twinkling stars strictly in the dark starry upper sky."""
    rng = np.random.default_rng(202604)
    stars = []
    attempts = 0
    while len(stars) < 40 and attempts < 4000:
        attempts += 1
        nx = float(rng.uniform(0.02, 0.84))
        ny = float(rng.uniform(0.02, 0.35))

        # Avoid top-left tagline text & decorative hairline ("BUILD • AUTOMATE • INNOVATE ---")
        if nx < 0.435 and 0.042 <= ny <= 0.092:
            continue
        # Avoid central hero typography ("Nguyễn Văn Trường Giang")
        if 0.335 <= nx <= 0.685 and ny >= 0.185:
            continue
        # Avoid the right planet & bright atmosphere
        if (nx - 0.90) ** 2 / (0.28 ** 2) + (ny - 0.33) ** 2 / (0.31 ** 2) < 1.0:
            continue

        px, py = int(nx * w), int(ny * h)
        # Ensure we don't overlap panels or bright artwork pixels
        if panel_union[py, px] > 0.05:
            continue
        if base_luma[py, px] > 58.0:
            continue

        # Minimum spacing from hero stars and existing stars
        too_close = False
        for hx, hy, *_ in HERO_STARS:
            if math.hypot(nx - hx, ny - hy) < 0.025:
                too_close = True
                break
        if too_close:
            continue
        for s in stars:
            if math.hypot(nx - s["nx"], ny - s["ny"]) < 0.024:
                too_close = True
                break
        if too_close:
            continue

        palette = [
            (235, 245, 255),
            (180, 232, 255),
            (215, 205, 255),
            (255, 255, 255),
        ]
        color = palette[int(rng.integers(0, len(palette)))]
        stars.append(
            {
                "nx": nx,
                "ny": ny,
                "sigma": float(rng.uniform(0.85, 1.55)),
                "phase": float(rng.uniform(0.0, 1.0)),
                "freq": int(rng.choice([1, 2])),  # Integer cycles -> 100% seamless
                "base_amp": float(rng.uniform(0.18, 0.36)),
                "peak_amp": float(rng.uniform(0.55, 0.90)),
                "color": color,
            }
        )
    return stars


def build_bokeh_motes(w: int, h: int) -> List[dict]:
    """Generate 22 soft translucent cyan/violet cosmic dust motes on left/right flanks."""
    rng = np.random.default_rng(77412)
    motes = []
    # 11 on left foreground/flora/robot zone, 11 on right city/mountain zone
    zones = [
        (0.02, 0.27, 0.34, 0.86, 11),
        (0.73, 0.97, 0.36, 0.86, 11),
    ]
    colors = [
        (110, 225, 255),  # Cyan
        (145, 200, 255),  # Sky cyan
        (178, 138, 255),  # Soft violet
        (135, 165, 255),  # Periwinkle
    ]
    for x_min, x_max, y_min, y_max, count in zones:
        for _ in range(count):
            motes.append(
                {
                    "x0": float(rng.uniform(x_min, x_max)) * w,
                    "y0": float(rng.uniform(y_min, y_max)) * h,
                    "dy": float(rng.uniform(28.0, 54.0)),
                    "sway": float(rng.uniform(2.5, 5.5)) * float(rng.choice([-1.0, 1.0])),
                    "sigma": float(rng.uniform(2.0, 4.4)),
                    "phase": float(rng.uniform(0.0, 1.0)),
                    "alpha": float(rng.uniform(0.18, 0.34)),
                    "color": colors[int(rng.integers(0, len(colors)))],
                }
            )
    return motes


def build_shuttle_sparks() -> List[dict]:
    """Generate 14 plasma sparks streaming continuously out of the flying shuttle thruster."""
    rng = np.random.default_rng(90901)
    sparks = []
    colors = [
        (130, 238, 255),
        (185, 245, 255),
        (182, 140, 255),
        (100, 200, 255),
    ]
    for _ in range(14):
        sparks.append(
            {
                "phase": float(rng.uniform(0.0, 1.0)),
                "cycles": int(rng.choice([2, 3])),  # Integer cycles -> seamless loop
                "dist": float(rng.uniform(34.0, 82.0)),
                "spread": float(rng.uniform(-6.5, 6.5)),
                "sigma": float(rng.uniform(0.95, 1.85)),
                "amp": float(rng.uniform(0.45, 0.85)),
                "color": colors[int(rng.integers(0, len(colors)))],
            }
        )
    return sparks


# ---------------------------------------------------------------------------
# Main Compositor Pipeline
# ---------------------------------------------------------------------------
def render_hero_webp() -> None:
    if not SOURCE_PATH.exists():
        raise FileNotFoundError(f"Source hero image not found: {SOURCE_PATH}")

    print(f"Loading source artwork: {SOURCE_PATH}")
    src_img = Image.open(SOURCE_PATH).convert("RGB")
    base_img = src_img.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    base_rgb = np.asarray(base_img, dtype=np.float32)  # (H, W, 3) in [0..255]
    base_luma = (
        0.2126 * base_rgb[:, :, 0]
        + 0.7152 * base_rgb[:, :, 1]
        + 0.0722 * base_rgb[:, :, 2]
    )

    # Precompute static masks
    alpha_mask, rim_mask = make_rounded_frame_assets(WIDTH, HEIGHT, CORNER_RADIUS)
    panel_masks = [make_polygon_mask(poly, WIDTH, HEIGHT, feather=2.2) for poly in HOLO_PANELS]
    panel_union = np.clip(np.sum(panel_masks, axis=0), 0.0, 1.0)
    laptop_mask = make_polygon_mask(LAPTOP_SCREEN_POLY, WIDTH, HEIGHT, feather=2.0)

    # Coordinate grids for vectorized holographic sweep
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    nx_grid = xx / WIDTH
    ny_grid = yy / HEIGHT
    # Diagonal projection across upper-left panels
    diag_coord = nx_grid * 0.82 + ny_grid * 0.57

    # Luminance weight for planet/horizon volumetric breathing (protects dark space & dark Octocat body)
    luma_weight = np.clip((base_luma - 28.0) / 145.0, 0.18, 1.0)

    # Seeded deterministic particles
    stars = build_starfield(WIDTH, HEIGHT, panel_union, base_luma)
    motes = build_bokeh_motes(WIDTH, HEIGHT)
    sparks = build_shuttle_sparks()

    # Shuttle rear thruster geometry
    thr_x, thr_y = 0.884 * WIDTH, 0.443 * HEIGHT
    trail_end_x, trail_end_y = 0.952 * WIDTH, 0.411 * HEIGHT
    ex_dx = trail_end_x - thr_x
    ex_dy = trail_end_y - thr_y
    ex_len = math.hypot(ex_dx, ex_dy)
    ex_ux, ex_uy = ex_dx / ex_len, ex_dy / ex_len
    ex_px, ex_py = -ex_uy, ex_ux

    # Precompute static subtle glass rim RGB
    rim_rgb = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    rim_rgb[:, :, 0] = rim_mask * 135.0 * 0.22
    rim_rgb[:, :, 1] = rim_mask * 208.0 * 0.22
    rim_rgb[:, :, 2] = rim_mask * 255.0 * 0.22

    frames: List[Image.Image] = []
    print(f"Rendering {NUM_FRAMES} seamless VFX frames at {WIDTH}x{HEIGHT}...")

    for frame_idx in range(NUM_FRAMES):
        t = frame_idx / NUM_FRAMES  # [0, 1)
        tau = 2.0 * math.pi * t

        # Additive/Screen VFX accumulation buffer in 0..255 float32 space
        vfx = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)

        # -------------------------------------------------------------------
        # 1. Twinkling Cosmic Starfield (40 pinpoint stars + 4 Hero Glints)
        # -------------------------------------------------------------------
        for s in stars:
            twinkle = 0.5 + 0.5 * math.sin(2.0 * math.pi * (s["freq"] * t + s["phase"]))
            amp = s["base_amp"] + (s["peak_amp"] - s["base_amp"]) * (twinkle ** 1.6)
            cx, cy = s["nx"] * WIDTH, s["ny"] * HEIGHT
            add_gaussian_spot(vfx, cx, cy, s["sigma"], s["sigma"], s["color"], amp * 0.72)
            # Micro-halo on peak sparkle
            if twinkle > 0.55:
                add_gaussian_spot(
                    vfx, cx, cy, s["sigma"] * 2.8, s["sigma"] * 2.8, s["color"], (twinkle - 0.55) * 0.22
                )

        for hx, hy, hrad, harm, hphase, hcol in HERO_STARS:
            pulse = 0.5 + 0.5 * math.sin(tau + 2.0 * math.pi * hphase)
            intensity = 0.24 + 0.44 * (pulse ** 1.4)
            add_cross_glint(
                vfx,
                hx * WIDTH,
                hy * HEIGHT,
                core_sigma=hrad,
                arm_len=harm * (0.82 + 0.28 * pulse),
                color_rgb=hcol,
                intensity=intensity,
            )

        # -------------------------------------------------------------------
        # 2. Shooting Star Streak (upper-center starry sky, once per loop)
        # -------------------------------------------------------------------
        add_shooting_star(vfx, t, WIDTH, HEIGHT)

        # -------------------------------------------------------------------
        # 3. Breathing Volumetric Planet & Octocat Rim Glow (right)
        # -------------------------------------------------------------------
        planet_acc = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
        octo_pulse = 0.5 + 0.5 * math.sin(tau)
        arc_pulse = 0.5 + 0.5 * math.sin(tau - 0.65)

        # Octocat luminous halo ring (preserves crisp dark Octocat silhouette inside)
        add_ring_glow(
            planet_acc,
            cx=0.878 * WIDTH,
            cy=0.224 * HEIGHT,
            radius=76.0,
            ring_width=32.0,
            color_rgb=(105, 205, 255),
            intensity=0.13 * octo_pulse,
        )
        # Planet luminous atmospheric horizon limb
        add_gaussian_spot(
            planet_acc, 0.752 * WIDTH, 0.198 * HEIGHT, 88.0, 56.0, (82, 185, 255), 0.125 * arc_pulse
        )
        add_gaussian_spot(
            planet_acc, 0.832 * WIDTH, 0.100 * HEIGHT, 96.0, 48.0, (115, 215, 255), 0.12 * octo_pulse
        )
        add_gaussian_spot(
            planet_acc, 0.935 * WIDTH, 0.048 * HEIGHT, 86.0, 42.0, (135, 225, 255), 0.11 * arc_pulse
        )
        # Weight by base luminance so deep dark space stays ultra-clean
        vfx += planet_acc * luma_weight[:, :, None]

        # -------------------------------------------------------------------
        # 4. Robot Glow, Laptop Pulse & Holographic UI Panel Sheen
        # -------------------------------------------------------------------
        robot_pulse = 0.5 + 0.5 * math.sin(tau + 0.8)
        eyes_pulse = 0.5 + 0.5 * math.sin(tau * 2.0 + 0.4)
        laptop_pulse = 0.5 + 0.5 * math.sin(tau + 1.5)

        # Robot glowing GitHub logo on hoodie
        add_gaussian_spot(
            vfx, 0.088 * WIDTH, 0.568 * HEIGHT, 24.0, 26.0, (85, 210, 255), 0.18 * robot_pulse
        )
        add_gaussian_spot(
            vfx, 0.088 * WIDTH, 0.568 * HEIGHT, 46.0, 48.0, (70, 165, 255), 0.08 * robot_pulse
        )
        # Robot visor eyes subtle cyan shimmer
        add_gaussian_spot(
            vfx, 0.155 * WIDTH, 0.422 * HEIGHT, 10.0, 10.0, (95, 232, 255), 0.09 * eyes_pulse
        )
        add_gaussian_spot(
            vfx, 0.181 * WIDTH, 0.435 * HEIGHT, 10.0, 10.0, (95, 232, 255), 0.09 * eyes_pulse
        )
        # Laptop glowing screen (strictly masked to screen polygon + subtle ambient spill)
        laptop_glow = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
        add_gaussian_spot(
            laptop_glow, 0.215 * WIDTH, 0.595 * HEIGHT, 36.0, 38.0, (95, 212, 255), 0.17 * laptop_pulse
        )
        vfx += laptop_glow * (0.28 + 0.72 * laptop_mask[:, :, None])

        # 4 Holographic UI Panels: staggered diagonal holographic glass sheen
        panel_phases = [0.00, 0.15, 0.28, 0.40]
        for p_mask, p_phase in zip(panel_masks, panel_phases):
            u = (t + p_phase) % 1.0
            # Sweep diagonal center from 0.04 to 0.62 over u in [0.0, 0.65]
            if u <= 0.68:
                su = u / 0.68
                sweep_pos = 0.02 + su * 0.60
                env = math.sin(math.pi * su)
                dist_band = diag_coord - sweep_pos
                # Sharp specular highlight + soft wider glass sheen
                band = (
                    0.75 * np.exp(-0.5 * (dist_band / 0.014) ** 2)
                    + 0.32 * np.exp(-0.5 * (dist_band / 0.042) ** 2)
                ) * env
                sheen = band * p_mask * 0.20
                vfx[:, :, 0] += sheen * 155.0
                vfx[:, :, 1] += sheen * 228.0
                vfx[:, :, 2] += sheen * 255.0

            # Gentle ambient holographic breathing per panel
            p_breathe = (0.5 + 0.5 * math.sin(tau + p_phase * 2.0 * math.pi)) * 0.045
            vfx[:, :, 0] += p_mask * p_breathe * 95.0
            vfx[:, :, 1] += p_mask * p_breathe * 180.0
            vfx[:, :, 2] += p_mask * p_breathe * 255.0

        # Subtle micro-sparkle on "AI Engineer" badge star & city spire beacons
        badge_pulse = 0.5 + 0.5 * math.sin(tau + 2.1)
        add_cross_glint(
            vfx, 0.688 * WIDTH, 0.333 * HEIGHT, 1.5, 9.0, (255, 240, 200), 0.28 * badge_pulse
        )
        spire1 = 0.5 + 0.5 * math.sin(tau * 2.0)
        spire2 = 0.5 + 0.5 * math.sin(tau * 2.0 + 1.8)
        add_gaussian_spot(vfx, 0.980 * WIDTH, 0.200 * HEIGHT, 3.0, 3.0, (145, 225, 255), 0.38 * spire1)
        add_gaussian_spot(vfx, 0.945 * WIDTH, 0.305 * HEIGHT, 2.8, 2.8, (185, 165, 255), 0.34 * spire2)

        # -------------------------------------------------------------------
        # 5. Flying Shuttle Thruster Trail & Drifting Plasma Sparks
        # -------------------------------------------------------------------
        thr_flicker = (
            0.55
            + 0.28 * math.sin(tau * 2.0 + 0.3)
            + 0.17 * math.sin(tau * 3.0 + 1.1)
        )
        # Main engine flare & belly thruster glow
        add_gaussian_spot(vfx, thr_x, thr_y, 7.5, 6.0, (215, 248, 255), 0.42 * thr_flicker)
        add_gaussian_spot(vfx, thr_x + ex_ux * 8.0, thr_y + ex_uy * 8.0, 18.0, 11.0, (110, 205, 255), 0.22 * thr_flicker)
        add_gaussian_spot(vfx, thr_x + ex_ux * 24.0, thr_y + ex_uy * 24.0, 26.0, 13.0, (145, 135, 255), 0.13 * thr_flicker)
        add_gaussian_spot(vfx, 0.858 * WIDTH, 0.474 * HEIGHT, 9.0, 5.5, (115, 225, 255), 0.22 * thr_flicker)

        # Streaming plasma sparks behind shuttle (modulo-wrapped seamless)
        for sp in sparks:
            u = (t * sp["cycles"] + sp["phase"]) % 1.0
            env = math.sin(math.pi * u) ** 0.9 * (1.0 - 0.35 * u)
            dist = 4.0 + u * sp["dist"]
            lat = sp["spread"] * (0.25 + 0.75 * u) + math.sin(tau * 2.0 + sp["phase"] * 6.28) * 1.2
            sx = thr_x + ex_ux * dist + ex_px * lat
            sy = thr_y + ex_uy * dist + ex_py * lat
            add_gaussian_spot(vfx, sx, sy, sp["sigma"], sp["sigma"], sp["color"], sp["amp"] * env * 0.86)

        # -------------------------------------------------------------------
        # 6. Subtle Drifting Cosmic Bokeh Dust (left/right flanks)
        # -------------------------------------------------------------------
        for m in motes:
            u = (t + m["phase"]) % 1.0
            env = math.sin(math.pi * u) ** 1.35
            mx = m["x0"] + math.sin(tau + m["phase"] * 2.0 * math.pi) * m["sway"]
            my = m["y0"] - u * m["dy"]
            add_gaussian_spot(vfx, mx, my, m["sigma"], m["sigma"], m["color"], m["alpha"] * env)

        # -------------------------------------------------------------------
        # 7. Filmic Soft-Screen Compositing + Rounded Frame & Subtle Glass Rim
        # -------------------------------------------------------------------
        # Soft-screen preserves deep blacks & highlights without harsh clipping
        screen_factor = 1.0 - (base_rgb / 255.0) * 0.42
        comp_rgb = base_rgb + (vfx + rim_rgb) * screen_factor
        comp_u8 = np.clip(np.rint(comp_rgb), 0, 255).astype(np.uint8)

        # Combine with crisp antialiased rounded-corner alpha mask
        rgba = np.empty((HEIGHT, WIDTH, 4), dtype=np.uint8)
        rgba[:, :, :3] = comp_u8
        rgba[:, :, 3] = alpha_mask
        # Clean premultiplied-free dark edge outside rounded corners for optimal WebP coding
        rgba[alpha_mask == 0, :3] = 0

        frames.append(Image.fromarray(rgba, mode="RGBA"))

    # Ensure output directory exists
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Save Animated WebP (with adaptive fallback if > 2.45 MB)
    quality = WEBP_QUALITY
    for attempt in range(3):
        print(f"Encoding Animated WebP (quality={quality}, method={WEBP_METHOD}, frames={NUM_FRAMES})...")
        frames[0].save(
            OUTPUT_PATH,
            format="WEBP",
            save_all=True,
            append_images=frames[1:],
            duration=DURATION_MS,
            loop=0,
            quality=quality,
            method=WEBP_METHOD,
            minimize_size=True,
        )
        size_mb = OUTPUT_PATH.stat().st_size / (1024 * 1024)
        print(f"  -> {OUTPUT_PATH} ({size_mb:.2f} MB)")
        if size_mb <= 2.45 or quality <= 74:
            break
        quality -= 4

    # Verification
    with Image.open(OUTPUT_PATH) as check:
        assert check.is_animated, "Output WebP is NOT animated!"
        assert check.n_frames == NUM_FRAMES, f"Expected {NUM_FRAMES} frames, got {check.n_frames}"
        print(
            f"VERIFIED: {OUTPUT_PATH} | size={check.size} | mode={check.mode} | "
            f"is_animated={check.is_animated} | n_frames={check.n_frames} | "
            f"file_size={OUTPUT_PATH.stat().st_size / (1024 * 1024):.2f} MB"
        )


if __name__ == "__main__":
    render_hero_webp()
