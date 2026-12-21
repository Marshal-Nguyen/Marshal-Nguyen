---
name: luxury-profile-studio
description: Design, generate 3D key art, animate looping WebP VFX, refresh live GitHub telemetry, and visually audit the Marshal-Nguyen Cosmic 3D GitHub Profile README.
---

# Luxury 3D Profile Studio Skill

Use this skill whenever upgrading **Nguyễn Văn Trường Giang (`@Marshal-Nguyen`)**'s GitHub Profile README (`README.md`), adding or swapping 3D flagship project cards, regenerating cinema VFX animations (`assets/*.webp`), or updating live GitHub telemetry (`assets/telemetry.svg`).

## 1. Visual Universe Contract
- **Style Reference**: `assets/raw/hero-source.jpg` — Pixar/Octane-grade glossy 3D sci-fi illustration starring the cute white-and-obsidian robot wearing headphones & a glowing GitHub hoodie.
- **Palette**: Deep Cosmic Midnight (`#040714` → `#091026`), Electric Violet (`#A855F7` / `#8B5CF6`), Cyber Cyan (`#38BDF8` / `#00E5FF`), Starlight White (`#F8FAFC`).
- **Privacy Rule**: NEVER include private repository names in any SVG, WebP, script log, or Markdown file.

## 2. Adding or Swapping a Flagship Project Card
1. Invoke `image-generator` with `assets/raw/hero-source.jpg` as style reference to generate a **text-free** 16:9 3D scene (focal 3D subject on the RIGHT half; clean deep starry negative space on the LEFT half) and save it to `assets/raw/project-<slug>-bg.jpg`.
2. Add the project entry (eyebrow, title, 2-line description, 3 tech pills, glow anchor coordinates) to `scripts/animate-projects.py` and run `python3 scripts/animate-projects.py` to generate `assets/project-<slug>.webp` (`800×450`, 24 frames, ~300–400 KB).
3. Update the corresponding `<a href="..."><img src="./assets/project-<slug>.webp" width="49%" alt="..." /></a>` line in `README.md`.

## 3. Refreshing Live GitHub Telemetry
```bash
node scripts/update-telemetry.mjs
```
Pulls live 12-month contributions, original repo counts, top 5 non-fork languages, and 53-week activity waveform from GitHub GraphQL (also automated daily via `.github/workflows/update-profile.yml`).

## 4. Mandatory Visual QA Before Push
1. Verify all `assets/*.svg` parse cleanly with `xml.etree.ElementTree` and have zero `<script>` / external URLs.
2. Verify all `assets/*.webp` have `is_animated == True`, crisp transparent rounded corners, and reasonable GitHub sizes (< 1 MB per asset).
3. Render `README.md` at `896px` width in Playwright (GitHub Dark `#0d1117` and Light `#ffffff`) and visually inspect screenshots for layout balance, zero text collision, and seamless visual harmony.
