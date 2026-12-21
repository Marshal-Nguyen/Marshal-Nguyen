#!/usr/bin/env python3
"""
Cinema VFX & Editorial Typography Compositor for Marshal-Nguyen GitHub Profile Project Cards.

Renders razor-sharp 2x-supersampled HTML/CSS glass overlays via Playwright (transparent RGBA),
synthesizes tailored seamless-looping optical VFX in float32 NumPy across 24 frames,
and exports lightweight Animated WebP cards (800x450, 85ms/frame, 18px rounded corners,
delicate 1.5px glowing violet-cyan border, target 300-650 KB each).
"""

from __future__ import annotations

import html
import io
import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

WIDTH = 800
HEIGHT = 450
CORNER_RADIUS = 18
N_FRAMES = 24
FRAME_DURATION_MS = 85  # ~11.8 fps -> 2.04s buttery smooth seamless loop
TARGET_MIN_KB = 300
TARGET_MAX_KB = 650

ROOT_DIR = Path("/Users/teamscs/.gemini/antigravity/scratch/Marshal-Nguyen")
RAW_DIR = ROOT_DIR / "assets" / "raw"
OUT_DIR = ROOT_DIR / "assets"
PREVIEW_DIR = Path(
    "/Users/teamscs/.gemini/antigravity/brain/147bd5dd-ab0d-4ee5-91a7-3ef070130bac/scratch/previews"
)


@dataclass(frozen=True)
class ProjectCardSpec:
    slug: str
    source_file: str
    output_file: str
    eyebrow: str
    title: str
    desc_line1: str
    desc_line2: str
    tech_pills: tuple[str, ...]
    title_size_px: int
    accent_hex: str
    accent_secondary_hex: str
    vfx_profile: str


CARDS: tuple[ProjectCardSpec, ...] = (
    ProjectCardSpec(
        slug="emoease",
        source_file="project-emoease-bg.jpg",
        output_file="project-emoease.webp",
        eyebrow="WELLNESS AI",
        title="EmoEase",
        desc_line1="AI-powered mental wellness platform",
        desc_line2="combining empathetic chat & calm UX.",
        tech_pills=("React", "AI Chatbot", "Node.js"),
        title_size_px=42,
        accent_hex="#38BDF8",
        accent_secondary_hex="#A78BFA",
        vfx_profile="emoease",
    ),
    ProjectCardSpec(
        slug="portdeck",
        source_file="project-portdeck-bg.jpg",
        output_file="project-portdeck.webp",
        eyebrow="MACOS DEVTOOLS",
        title="Port Deck",
        desc_line1="Native macOS local port manager,",
        desc_line2="instant sharing & LAN guard utility.",
        tech_pills=("JavaScript", "macOS", "DevTools"),
        title_size_px=42,
        accent_hex="#38BDF8",
        accent_secondary_hex="#818CF8",
        vfx_profile="portdeck",
    ),
    ProjectCardSpec(
        slug="claude-agent",
        source_file="project-claude-agent-bg.jpg",
        output_file="project-claude-agent.webp",
        eyebrow="AI AGENTS",
        title="Skill Claude Agent",
        desc_line1="Autonomous AI agent skill suite &",
        desc_line2="personal workflow orchestration.",
        tech_pills=("AI Agents", "Workflows", "JS"),
        title_size_px=37,
        accent_hex="#A78BFA",
        accent_secondary_hex="#38BDF8",
        vfx_profile="claude-agent",
    ),
    ProjectCardSpec(
        slug="portfolio3d",
        source_file="project-portfolio3d-bg.jpg",
        output_file="project-portfolio3d.webp",
        eyebrow="SPATIAL WEB",
        title="Portfolio 3D",
        desc_line1="Interactive 3D spatial web showcase",
        desc_line2="built with WebGL & tactile motion.",
        tech_pills=("Three.js", "WebGL", "UI/UX"),
        title_size_px=42,
        accent_hex="#38BDF8",
        accent_secondary_hex="#C084FC",
        vfx_profile="portfolio3d",
    ),
)


# ---------------------------------------------------------------------------
# Playwright HTML/CSS Luxury Glass Overlay Renderer (2x Supersampled RGBA)
# ---------------------------------------------------------------------------


def build_overlay_html(card: ProjectCardSpec) -> str:
    pills_html = "".join(
        f"""
        <span class="tech-pill">
          <span class="pill-dot"></span>
          <span>{html.escape(tech)}</span>
        </span>
        """
        for tech in card.tech_pills
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<style>
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  html, body {{
    width: {WIDTH}px;
    height: {HEIGHT}px;
    overflow: hidden;
    background: transparent !important;
    font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', 'Segoe UI', Inter, sans-serif;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    text-rendering: geometricPrecision;
  }}

  .card-shell {{
    position: relative;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    border-radius: {CORNER_RADIUS}px;
    overflow: hidden;
  }}

  /* Smooth restrained readability vignette: left text pops, right 3D key art stays 100% vibrant */
  .vignette {{
    position: absolute;
    inset: 0;
    background:
      linear-gradient(
        90deg,
        rgba(4, 7, 20, 0.86) 0%,
        rgba(4, 7, 20, 0.62) 44%,
        rgba(4, 7, 20, 0.0) 68%
      ),
      radial-gradient(
        ellipse 62% 85% at 14% 88%,
        rgba(4, 7, 20, 0.42) 0%,
        rgba(4, 7, 20, 0.0) 70%
      );
    pointer-events: none;
  }}

  /* Subtle top specular reflection line for jewel-like glass depth */
  .top-specular {{
    position: absolute;
    top: 1px;
    left: 26px;
    right: 26px;
    height: 1px;
    background: linear-gradient(
      90deg,
      rgba(56, 189, 248, 0.0) 0%,
      rgba(125, 211, 252, 0.45) 28%,
      rgba(196, 181, 253, 0.55) 58%,
      rgba(56, 189, 248, 0.0) 100%
    );
    pointer-events: none;
  }}

  .content {{
    position: relative;
    z-index: 2;
    width: 52%;
    max-width: 412px;
    height: 100%;
    padding: 36px 0 32px 38px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .top-group {{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
  }}

  .eyebrow-pill {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 6px 13px;
    border-radius: 999px;
    background: linear-gradient(
      135deg,
      rgba(15, 23, 54, 0.82) 0%,
      rgba(25, 20, 62, 0.72) 100%
    );
    border: 1px solid rgba(139, 92, 246, 0.48);
    box-shadow:
      inset 0 1px 0 rgba(255, 255, 255, 0.14),
      0 0 18px rgba(56, 189, 248, 0.16),
      0 4px 12px rgba(2, 6, 23, 0.45);
    margin-bottom: 18px;
  }}

  .eyebrow-star {{
    font-size: 11px;
    line-height: 1;
    color: #7DD3FC;
    text-shadow: 0 0 8px rgba(56, 189, 248, 0.85);
  }}

  .eyebrow-text {{
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #E0F2FE;
    text-transform: uppercase;
    line-height: 1;
  }}

  .title {{
    font-size: {card.title_size_px}px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.028em;
    margin-bottom: 16px;
    white-space: nowrap;
    background: linear-gradient(
      98deg,
      #FFFFFF 0%,
      #F8FAFC 42%,
      #BAE6FD 72%,
      #C4B5FD 100%
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 3px 14px rgba(4, 7, 20, 0.72));
  }}

  .desc-wrap {{
    display: flex;
    align-items: stretch;
    gap: 12px;
    margin-bottom: 24px;
  }}

  .desc-bar {{
    width: 2.5px;
    border-radius: 999px;
    flex-shrink: 0;
    margin: 3px 0;
    background: linear-gradient(
      180deg,
      {card.accent_hex} 0%,
      {card.accent_secondary_hex} 100%
    );
    box-shadow: 0 0 10px rgba(56, 189, 248, 0.45);
  }}

  .description {{
    font-size: 14.5px;
    font-weight: 450;
    line-height: 1.5;
    color: #CBD5E1;
    letter-spacing: -0.005em;
    text-shadow: 0 1px 8px rgba(4, 7, 20, 0.8);
  }}

  .tech-row {{
    display: flex;
    flex-wrap: nowrap;
    align-items: center;
    gap: 8px;
  }}

  .tech-pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 11.5px;
    border-radius: 10px;
    background: rgba(9, 15, 36, 0.76);
    border: 1px solid rgba(148, 163, 184, 0.24);
    box-shadow:
      inset 0 1px 0 rgba(255, 255, 255, 0.08),
      0 3px 10px rgba(2, 6, 23, 0.45);
    font-size: 12px;
    font-weight: 600;
    color: #E2E8F0;
    letter-spacing: 0.01em;
    white-space: nowrap;
  }}

  .pill-dot {{
    width: 5.5px;
    height: 5.5px;
    border-radius: 50%;
    background: linear-gradient(135deg, #38BDF8 0%, #A78BFA 100%);
    box-shadow: 0 0 6px rgba(56, 189, 248, 0.8);
  }}

  .footer-row {{
    display: flex;
    align-items: center;
    justify-content: flex-start;
    padding-top: 14px;
    border-top: 1px solid rgba(148, 163, 184, 0.14);
    width: 248px;
  }}

  .explore-link {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12.5px;
    font-weight: 600;
    letter-spacing: 0.03em;
    color: #7DD3FC;
    text-shadow: 0 0 12px rgba(56, 189, 248, 0.42);
  }}

  .explore-arrow {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 20px;
    height: 20px;
    border-radius: 6px;
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(125, 211, 252, 0.34);
    font-size: 11px;
    line-height: 1;
    color: #BAE6FD;
  }}

  /* Crisp SVG 1.5px glowing violet-cyan rounded outer border */
  .border-svg {{
    position: absolute;
    inset: 0;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    pointer-events: none;
    z-index: 10;
  }}
</style>
</head>
<body>
  <div class="card-shell">
    <div class="vignette"></div>
    <div class="top-specular"></div>

    <div class="content">
      <div class="top-group">
        <div class="eyebrow-pill">
          <span class="eyebrow-star">✦</span>
          <span class="eyebrow-text">{html.escape(card.eyebrow)}</span>
        </div>

        <h1 class="title">{html.escape(card.title)}</h1>

        <div class="desc-wrap">
          <div class="desc-bar"></div>
          <p class="description">
            {html.escape(card.desc_line1)}<br />
            {html.escape(card.desc_line2)}
          </p>
        </div>

        <div class="tech-row">
          {pills_html}
        </div>
      </div>

      <div class="footer-row">
        <div class="explore-link">
          <span>Explore Repo</span>
          <span class="explore-arrow">↗</span>
        </div>
      </div>
    </div>

    <svg class="border-svg" viewBox="0 0 {WIDTH} {HEIGHT}" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="glassBorderGrad" x1="0" y1="0" x2="{WIDTH}" y2="{HEIGHT}" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.72" />
          <stop offset="32%" stop-color="#818CF8" stop-opacity="0.52" />
          <stop offset="68%" stop-color="#A855F7" stop-opacity="0.62" />
          <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.68" />
        </linearGradient>
        <linearGradient id="outerGlowGrad" x1="0" y1="0" x2="{WIDTH}" y2="{HEIGHT}" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.24" />
          <stop offset="50%" stop-color="#8B5CF6" stop-opacity="0.20" />
          <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.24" />
        </linearGradient>
      </defs>
      <!-- Soft inner aura stroke -->
      <rect
        x="2"
        y="2"
        width="{WIDTH - 4}"
        height="{HEIGHT - 4}"
        rx="{CORNER_RADIUS - 1}"
        ry="{CORNER_RADIUS - 1}"
        stroke="url(#outerGlowGrad)"
        stroke-width="3"
      />
      <!-- Crisp 1.5px luminous hairline border -->
      <rect
        x="0.75"
        y="0.75"
        width="{WIDTH - 1.5}"
        height="{HEIGHT - 1.5}"
        rx="{CORNER_RADIUS - 0.75}"
        ry="{CORNER_RADIUS - 0.75}"
        stroke="url(#glassBorderGrad)"
        stroke-width="1.5"
      />
    </svg>
  </div>
</body>
</html>
"""


def render_overlays(cards: tuple[ProjectCardSpec, ...]) -> dict[str, Image.Image]:
    """Render all card UI overlays at 2x DPI via Playwright and downsample cleanly to 800x450 RGBA."""
    overlays: dict[str, Image.Image] = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(
            viewport={"width": WIDTH, "height": HEIGHT},
            device_scale_factor=2,
        )
        page = context.new_page()
        for card in cards:
            page.set_content(build_overlay_html(card), wait_until="load")
            png_bytes = page.screenshot(type="png", omit_background=True)
            img_2x = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
            img_1x = img_2x.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
            overlays[card.slug] = img_1x
        browser.close()
    return overlays


# ---------------------------------------------------------------------------
# Supersampled Rounded Corner Mask & Optical Compositing Helpers
# ---------------------------------------------------------------------------


def build_rounded_mask(width: int, height: int, radius: int, supersample: int = 4) -> np.ndarray:
    """Return a float32 antialiased [H, W] rounded-rectangle alpha mask in [0, 1]."""
    sw, sh, sr = width * supersample, height * supersample, radius * supersample
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32) + 0.5

    # Distance outside inner rounded box
    dx = np.maximum(np.maximum(sr - xx, xx - (sw - sr)), 0.0)
    dy = np.maximum(np.maximum(sr - yy, yy - (sh - sr)), 0.0)
    dist = np.sqrt(dx * dx + dy * dy)
    hi_mask = np.clip(sr - dist + 0.5, 0.0, 1.0)

    # Box-filter downsample supersample x supersample -> exact antialiased coverage
    mask = hi_mask.reshape(height, supersample, width, supersample).mean(axis=(1, 3))
    return mask.astype(np.float32)


def build_coord_grids(width: int, height: int) -> tuple[np.ndarray, np.ndarray]:
    """Normalized [0, 1] x and y grids for vectorized optical VFX."""
    x = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :]
    y = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
    return x, y


def add_elliptical_glow(
    light_buf: np.ndarray,
    xg: np.ndarray,
    yg: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color_rgb: tuple[float, float, float],
    intensity: float,
    falloff: float = 2.0,
) -> None:
    """Accumulate a smooth optical Gaussian-like radial glow into float32 light buffer."""
    if intensity <= 1e-4:
        return
    dx = (xg - cx) / rx
    dy = (yg - cy) / ry
    r2 = dx * dx + dy * dy
    g = np.exp(-np.power(r2, falloff * 0.5) * 2.2) * intensity
    light_buf[:, :, 0] += g * color_rgb[0]
    light_buf[:, :, 1] += g * color_rgb[1]
    light_buf[:, :, 2] += g * color_rgb[2]


def add_mote(
    light_buf: np.ndarray,
    cx_px: float,
    cy_px: float,
    radius_px: float,
    color_rgb: tuple[float, float, float],
    intensity: float,
    star_spikes: bool = False,
) -> None:
    """Fast localized ROI accumulation for bioluminescent motes, sparks, and twinkling stars."""
    if intensity <= 1e-4:
        return
    pad = int(math.ceil(radius_px * (4.2 if star_spikes else 3.2)))
    x0 = max(0, int(math.floor(cx_px)) - pad)
    x1 = min(WIDTH, int(math.ceil(cx_px)) + pad + 1)
    y0 = max(0, int(math.floor(cy_px)) - pad)
    y1 = min(HEIGHT, int(math.ceil(cy_px)) + pad + 1)
    if x0 >= x1 or y0 >= y1:
        return

    xs = np.arange(x0, x1, dtype=np.float32)[None, :] - cx_px
    ys = np.arange(y0, y1, dtype=np.float32)[:, None] - cy_px
    r2 = xs * xs + ys * ys
    inv_2s2 = 1.0 / max(2.0 * radius_px * radius_px, 0.25)

    # Hot core + soft optical halo
    core = np.exp(-r2 * inv_2s2 * 3.2)
    halo = 0.42 * np.exp(-r2 * inv_2s2 * 0.45)
    g = core + halo

    if star_spikes:
        # Subtle crisp 4-point diffraction star spikes
        spike_len = max(radius_px * 3.4, 3.0)
        spike_w = max(radius_px * 0.42, 0.75)
        sx = np.exp(-(ys * ys) / (2.0 * spike_w * spike_w)) * np.exp(-np.abs(xs) / spike_len)
        sy = np.exp(-(xs * xs) / (2.0 * spike_w * spike_w)) * np.exp(-np.abs(ys) / spike_len)
        g = g + 0.55 * (sx + sy)

    g *= intensity
    roi = light_buf[y0:y1, x0:x1]
    roi[:, :, 0] += g * color_rgb[0]
    roi[:, :, 1] += g * color_rgb[1]
    roi[:, :, 2] += g * color_rgb[2]


def screen_blend(base: np.ndarray, light: np.ndarray) -> np.ndarray:
    """Cinema screen blend: lifts glows naturally without clipping midtones harshly."""
    light_clamped = np.clip(light, 0.0, 1.0)
    return 1.0 - (1.0 - base) * (1.0 - light_clamped)


def alpha_composite_over(dst_rgb: np.ndarray, overlay_rgba: np.ndarray) -> np.ndarray:
    """Straight-alpha composite of float32 RGBA overlay over float32 RGB base."""
    ov_rgb = overlay_rgba[:, :, :3]
    ov_a = overlay_rgba[:, :, 3:4]
    return ov_rgb * ov_a + dst_rgb * (1.0 - ov_a)


# ---------------------------------------------------------------------------
# Deterministic Seeded Particle Systems (Exact Periodic Seamless Loops)
# ---------------------------------------------------------------------------


def make_particles(seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)

    # Background twinkling stars focused in upper-left & top cosmic sky
    n_stars = 16
    stars = []
    for _ in range(n_stars):
        sx = float(rng.uniform(0.05, 0.92))
        sy = float(rng.uniform(0.05, 0.40 if sx > 0.45 else 0.75))
        stars.append(
            {
                "x": sx,
                "y": sy,
                "r": float(rng.uniform(0.95, 1.85)),
                "phase": float(rng.uniform(0.0, 2.0 * math.pi)),
                "freq": int(rng.choice([1, 2])),
                "base": float(rng.uniform(0.08, 0.22)),
                "amp": float(rng.uniform(0.32, 0.68)),
                "spikes": bool(rng.random() < 0.45),
                "color": (
                    (0.75, 0.93, 1.0)
                    if rng.random() < 0.65
                    else (0.86, 0.78, 1.0)
                ),
            }
        )

    # Rising bioluminescent motes / cosmic sparks (right focal half)
    n_motes = 20
    motes = []
    for _ in range(n_motes):
        motes.append(
            {
                "x0": float(rng.uniform(0.50, 0.94)),
                "y_base": float(rng.uniform(0.18, 0.88)),
                "rise": float(rng.uniform(0.12, 0.24)),
                "sway_x": float(rng.uniform(0.008, 0.024)),
                "phase": float(rng.uniform(0.0, 1.0)),
                "sway_phase": float(rng.uniform(0.0, 2.0 * math.pi)),
                "r": float(rng.uniform(1.3, 2.8)),
                "amp": float(rng.uniform(0.38, 0.82)),
                "color": (
                    (0.35, 0.88, 1.0)
                    if rng.random() < 0.55
                    else (0.76, 0.56, 1.0)
                ),
            }
        )

    # Orbital sparks (used by Port Deck & Skill Claude Agent)
    n_orbital = 12
    orbitals = []
    for i in range(n_orbital):
        orbitals.append(
            {
                "offset": i / n_orbital + float(rng.uniform(-0.02, 0.02)),
                "radial_scale": float(rng.uniform(0.92, 1.08)),
                "r": float(rng.uniform(1.5, 2.7)),
                "amp": float(rng.uniform(0.48, 0.90)),
                "phase": float(rng.uniform(0.0, 2.0 * math.pi)),
                "color": (0.42, 0.92, 1.0) if i % 2 == 0 else (0.78, 0.55, 1.0),
            }
        )

    return {"stars": stars, "motes": motes, "orbitals": orbitals}


def render_vfx_frame(
    profile: str,
    base_rgb: np.ndarray,
    xg: np.ndarray,
    yg: np.ndarray,
    particles: dict[str, Any],
    t: float,
) -> np.ndarray:
    """
    Synthesize seamless-looping optical VFX for normalized time t in [0, 1).
    Every motion uses exact periodic functions over 2*pi*t or wrap-around modulo 1.0.
    """
    tau = 2.0 * math.pi * t
    breath_a = 0.5 + 0.5 * math.sin(tau)
    breath_b = 0.5 + 0.5 * math.sin(tau + math.pi * 0.65)
    breath_c = 0.5 + 0.5 * math.cos(tau)

    light = np.zeros_like(base_rgb, dtype=np.float32)

    # 1. Shared subtle twinkling cosmic stars (respects dark negative space)
    for s in particles["stars"]:
        twinkle = s["base"] + s["amp"] * (0.5 + 0.5 * math.sin(tau * s["freq"] + s["phase"]))
        add_mote(
            light,
            s["x"] * WIDTH,
            s["y"] * HEIGHT,
            s["r"],
            s["color"],
            twinkle * 0.72,
            star_spikes=s["spikes"],
        )

    # 2. Profile-tailored Cinema Lighting & Atmospheric VFX
    if profile == "emoease":
        # Breathing cyan-violet aura on lotus & hovering AI orb (x=0.70, y=0.52)
        add_elliptical_glow(
            light, xg, yg,
            cx=0.70, cy=0.52, rx=0.22, ry=0.26,
            color_rgb=(0.24, 0.78, 0.98),
            intensity=0.07 + 0.14 * breath_a,
        )
        # Hovering AI orb radiant pulse (x=0.70, y=0.34)
        add_elliptical_glow(
            light, xg, yg,
            cx=0.70, cy=0.34, rx=0.095, ry=0.14,
            color_rgb=(0.74, 0.58, 1.0),
            intensity=0.08 + 0.17 * breath_b,
        )
        # Soft lotus water-ripple luminescence below lotus
        add_elliptical_glow(
            light, xg, yg,
            cx=0.70, cy=0.69, rx=0.23, ry=0.10,
            color_rgb=(0.20, 0.72, 0.96),
            intensity=0.05 + 0.10 * breath_c,
        )
        # Gentle rising bioluminescent light motes
        for m in particles["motes"]:
            u = (t + m["phase"]) % 1.0
            fade = math.sin(math.pi * u) ** 1.35
            mx = m["x0"] + m["sway_x"] * math.sin(tau + m["sway_phase"])
            my = m["y_base"] - u * m["rise"]
            if 0.04 < my < 0.96:
                add_mote(
                    light,
                    mx * WIDTH,
                    my * HEIGHT,
                    m["r"],
                    m["color"],
                    m["amp"] * fade * 0.78,
                    star_spikes=False,
                )

    elif profile == "portdeck":
        # Breathing cyan-violet energy pulse on hexagonal shield dome (x=0.72, y=0.45)
        add_elliptical_glow(
            light, xg, yg,
            cx=0.72, cy=0.45, rx=0.18, ry=0.24,
            color_rgb=(0.24, 0.80, 1.0),
            intensity=0.08 + 0.16 * breath_a,
        )
        add_elliptical_glow(
            light, xg, yg,
            cx=0.75, cy=0.43, rx=0.15, ry=0.20,
            color_rgb=(0.66, 0.42, 1.0),
            intensity=0.06 + 0.13 * breath_b,
        )
        # Hardware base port LED energy pulses
        add_elliptical_glow(
            light, xg, yg,
            cx=0.635, cy=0.615, rx=0.055, ry=0.045,
            color_rgb=(0.35, 0.92, 1.0),
            intensity=0.08 + 0.16 * breath_c,
        )
        add_elliptical_glow(
            light, xg, yg,
            cx=0.825, cy=0.555, rx=0.055, ry=0.045,
            color_rgb=(0.38, 0.94, 1.0),
            intensity=0.08 + 0.15 * breath_a,
        )
        # Glowing spark motes orbiting seamlessly along the tilted fiber ring
        tilt = math.radians(-11.0)
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        for orb in particles["orbitals"]:
            ang = 2.0 * math.pi * ((t + orb["offset"]) % 1.0)
            lx = 0.235 * orb["radial_scale"] * math.cos(ang)
            ly = 0.095 * orb["radial_scale"] * math.sin(ang)
            ox = 0.72 + lx * cos_t - ly * sin_t
            oy = 0.51 + lx * sin_t + ly * cos_t
            # Slight depth brightening on front arc of orbit
            depth_boost = 0.55 + 0.45 * math.sin(ang)
            tw = 0.72 + 0.28 * math.sin(tau * 2.0 + orb["phase"])
            add_mote(
                light,
                ox * WIDTH,
                oy * HEIGHT,
                orb["r"],
                orb["color"],
                orb["amp"] * depth_boost * tw * 0.85,
                star_spikes=(orb["r"] > 2.2),
            )

    elif profile == "claude-agent":
        # Radiant pulsing violet-cyan glow on central crystal prism (x=0.71, y=0.52)
        add_elliptical_glow(
            light, xg, yg,
            cx=0.71, cy=0.52, rx=0.14, ry=0.22,
            color_rgb=(0.76, 0.46, 1.0),
            intensity=0.10 + 0.20 * breath_a,
        )
        add_elliptical_glow(
            light, xg, yg,
            cx=0.71, cy=0.52, rx=0.075, ry=0.13,
            color_rgb=(0.40, 0.92, 1.0),
            intensity=0.09 + 0.18 * breath_b,
        )
        # Soft pulsing thruster glows beneath the 3 hovering mini robots
        thrusters = [
            (0.556, 0.555, 0.045, 0.055, 0.0),
            (0.822, 0.452, 0.040, 0.050, 2.1),
            (0.874, 0.852, 0.045, 0.055, 4.2),
        ]
        for tx, ty, trx, try_, ph in thrusters:
            pulse = 0.5 + 0.5 * math.sin(tau * 2.0 + ph)
            add_elliptical_glow(
                light, xg, yg,
                cx=tx, cy=ty, rx=trx, ry=try_,
                color_rgb=(0.32, 0.88, 1.0),
                intensity=0.08 + 0.18 * pulse,
            )
        # Drifting cosmic energy sparks around the prism & orbital rings
        tilt = math.radians(-20.0)
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        for orb in particles["orbitals"]:
            ang = 2.0 * math.pi * ((t + orb["offset"]) % 1.0)
            lx = 0.165 * orb["radial_scale"] * math.cos(ang)
            ly = 0.075 * orb["radial_scale"] * math.sin(ang)
            ox = 0.71 + lx * cos_t - ly * sin_t
            oy = 0.52 + lx * sin_t + ly * cos_t
            fade = 0.55 + 0.45 * math.sin(tau + orb["phase"])
            add_mote(
                light,
                ox * WIDTH,
                oy * HEIGHT,
                orb["r"] * 0.9,
                orb["color"],
                orb["amp"] * fade * 0.82,
                star_spikes=(orb["r"] > 2.3),
            )
        # Subtle rising cosmic sparks
        for m in particles["motes"][:10]:
            u = (t + m["phase"]) % 1.0
            fade = math.sin(math.pi * u) ** 1.4
            mx = 0.52 + (m["x0"] - 0.50) * 0.95 + m["sway_x"] * math.sin(tau + m["sway_phase"])
            my = m["y_base"] - u * (m["rise"] * 0.8)
            if 0.08 < my < 0.94:
                add_mote(
                    light,
                    mx * WIDTH,
                    my * HEIGHT,
                    m["r"] * 0.85,
                    m["color"],
                    m["amp"] * fade * 0.65,
                )

    elif profile == "portfolio3d":
        # Breathing cyan-blue planet rim & dome light (x=0.73, y=0.48)
        add_elliptical_glow(
            light, xg, yg,
            cx=0.73, cy=0.46, rx=0.19, ry=0.21,
            color_rgb=(0.24, 0.80, 1.0),
            intensity=0.08 + 0.15 * breath_a,
        )
        # Planet atmospheric rim bloom (upper right arc)
        add_elliptical_glow(
            light, xg, yg,
            cx=0.83, cy=0.22, rx=0.22, ry=0.14,
            color_rgb=(0.30, 0.76, 1.0),
            intensity=0.07 + 0.14 * breath_b,
        )
        # Gentle holographic sparkle glints across the floating WebGL exhibition panels
        panel_glints = [
            (0.498, 0.475, (0.42, 0.92, 1.0), 0.0, 2.2),
            (0.614, 0.308, (0.45, 0.90, 1.0), 1.3, 2.0),
            (0.848, 0.320, (0.76, 0.62, 1.0), 2.5, 2.1),
            (0.805, 0.745, (0.38, 0.88, 1.0), 3.7, 2.3),
            (0.488, 0.675, (0.72, 0.58, 1.0), 4.9, 1.9),
            (0.540, 0.345, (0.82, 0.88, 1.0), 0.7, 2.0),
            (0.653, 0.118, (0.85, 0.95, 1.0), 2.0, 2.4),  # Hero deep-space star
        ]
        for px, py, col, ph, rad in panel_glints:
            tw = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(tau + ph)) ** 1.6
            add_mote(
                light,
                px * WIDTH,
                py * HEIGHT,
                rad,
                col,
                tw * 0.85,
                star_spikes=True,
            )
        # Subtle spatial dust motes rising around the floating exhibition island
        for m in particles["motes"][:14]:
            u = (t + m["phase"]) % 1.0
            fade = math.sin(math.pi * u) ** 1.4
            mx = m["x0"] + m["sway_x"] * math.sin(tau + m["sway_phase"])
            my = m["y_base"] - u * (m["rise"] * 0.75)
            if 0.06 < my < 0.94:
                add_mote(
                    light,
                    mx * WIDTH,
                    my * HEIGHT,
                    m["r"] * 0.85,
                    m["color"],
                    m["amp"] * fade * 0.62,
                )

    # Subtle traveling specular shimmer along top edge (ultra-restrained, keeps glass jewel-like)
    shimmer_x = 0.18 + 0.64 * (0.5 + 0.5 * math.sin(tau))
    add_elliptical_glow(
        light, xg, yg,
        cx=shimmer_x, cy=0.008, rx=0.14, ry=0.014,
        color_rgb=(0.56, 0.86, 1.0),
        intensity=0.14,
    )

    return screen_blend(base_rgb, light)


# ---------------------------------------------------------------------------
# Card Build & Smart Size-Budgeted Animated WebP Export
# ---------------------------------------------------------------------------


def save_animated_webp(frames: list[Image.Image], out_path: Path) -> tuple[int, int]:
    """
    Save Animated WebP and auto-calibrate quality so every card hits the luxury
    300-650 KB GitHub performance budget with maximum visual sharpness.
    """
    # Try high quality first, adjust only if outside target budget
    quality_candidates = [84, 80, 76, 72]
    chosen_q = 84

    for q in quality_candidates:
        frames[0].save(
            out_path,
            format="WEBP",
            save_all=True,
            append_images=frames[1:],
            duration=FRAME_DURATION_MS,
            loop=0,
            quality=q,
            method=4,
            minimize_size=False,
        )
        size_kb = out_path.stat().st_size / 1024.0
        chosen_q = q
        if size_kb <= TARGET_MAX_KB:
            break

    # If surprisingly tiny (< 300 KB), boost quality to maximize crispness
    if out_path.stat().st_size / 1024.0 < TARGET_MIN_KB:
        for q in (88, 92, 95):
            frames[0].save(
                out_path,
                format="WEBP",
                save_all=True,
                append_images=frames[1:],
                duration=FRAME_DURATION_MS,
                loop=0,
                quality=q,
                method=4,
                minimize_size=False,
            )
            chosen_q = q
            size_kb = out_path.stat().st_size / 1024.0
            if size_kb >= TARGET_MIN_KB or size_kb > TARGET_MAX_KB * 0.92:
                break

    return out_path.stat().st_size, chosen_q


def build_card(
    card: ProjectCardSpec,
    overlay_img: Image.Image,
    rounded_mask: np.ndarray,
    xg: np.ndarray,
    yg: np.ndarray,
    seed_index: int,
) -> dict[str, Any]:
    src_path = RAW_DIR / card.source_file
    out_path = OUT_DIR / card.output_file

    # Load & resize 3D key art cleanly to 800x450
    bg_img = Image.open(src_path).convert("RGB").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    base_rgb = np.asarray(bg_img, dtype=np.float32) / 255.0
    overlay_rgba = np.asarray(overlay_img, dtype=np.float32) / 255.0

    # Deep cosmic #040714 backing color for clean rounded-corner matte
    matte_rgb = np.array([4.0 / 255.0, 7.0 / 255.0, 20.0 / 255.0], dtype=np.float32)
    mask_3 = rounded_mask[:, :, None]
    alpha_u8 = np.clip(np.round(rounded_mask * 255.0), 0, 255).astype(np.uint8)

    particles = make_particles(seed=1009 + seed_index * 73)
    frames: list[Image.Image] = []

    for i in range(N_FRAMES):
        t = i / N_FRAMES
        lit_rgb = render_vfx_frame(card.vfx_profile, base_rgb, xg, yg, particles, t)

        # Composite razor-sharp Playwright glass UI + vignette + glowing border
        comp_rgb = alpha_composite_over(lit_rgb, overlay_rgba)

        # Matte interior edges cleanly against #040714 and apply 18px rounded-corner alpha
        # so cards look jewel-like with crisp rounded corners on both GitHub Dark & Light modes
        comp_rgb = comp_rgb * mask_3 + matte_rgb * (1.0 - mask_3)
        rgb_u8 = np.clip(np.round(comp_rgb * 255.0), 0, 255).astype(np.uint8)
        rgba_u8 = np.dstack([rgb_u8, alpha_u8])
        frames.append(Image.fromarray(rgba_u8, mode="RGBA"))

    size_bytes, used_q = save_animated_webp(frames, out_path)

    # Save frame 0 and frame 12 PNGs to scratch previews for visual QA inspection
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    frames[0].save(PREVIEW_DIR / f"{card.slug}-f00.png")
    frames[N_FRAMES // 2].save(PREVIEW_DIR / f"{card.slug}-f12.png")

    # Independent verification by re-opening the written Animated WebP
    with Image.open(out_path) as check:
        is_anim = bool(getattr(check, "is_animated", False))
        n_frames = int(getattr(check, "n_frames", 1))
        dims = check.size

    return {
        "slug": card.slug,
        "output": str(out_path),
        "dimensions": dims,
        "frames": n_frames,
        "is_animated": is_anim,
        "size_bytes": size_bytes,
        "size_kb": size_bytes / 1024.0,
        "quality": used_q,
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Rendering 2x-supersampled Playwright glass overlays...")
    overlays = render_overlays(CARDS)

    rounded_mask = build_rounded_mask(WIDTH, HEIGHT, CORNER_RADIUS, supersample=4)
    xg, yg = build_coord_grids(WIDTH, HEIGHT)

    results = []
    for idx, card in enumerate(CARDS):
        print(f"Compositing {card.slug} ({N_FRAMES} frames @ {WIDTH}x{HEIGHT})...")
        res = build_card(card, overlays[card.slug], rounded_mask, xg, yg, idx)
        results.append(res)
        print(
            f"  -> {res['output']} | {res['dimensions'][0]}x{res['dimensions'][1]} | "
            f"{res['frames']} frames | animated={res['is_animated']} | "
            f"{res['size_kb']:.1f} KB (q={res['quality']})"
        )

    all_ok = all(r["is_animated"] and r["frames"] == N_FRAMES for r in results)
    if not all_ok:
        print("ERROR: Verification failed for one or more WebP outputs!", file=sys.stderr)
        return 1

    print("\nAll 4 Animated WebP project cards built and verified successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
