# Marshal-Nguyen 3D Profile Studio — Visual-First Agent Architecture

This repository powers the **Cosmic 3D Cinematic** GitHub Profile README of **Nguyễn Văn Trường Giang (`@Marshal-Nguyen`)**.

Instead of generic flat dark-mode dashboards, this profile combines **bespoke 3D illustrated key art** (starring the signature glossy white-and-obsidian GitHub robot mascot in a deep cosmic midnight-blue, electric-violet, and cyber-cyan universe) with **cinema-grade looping Animated WebP VFX** and **live auto-updating GitHub GraphQL Telemetry**.

## Specialized Agent Team

Run upgrades or project swaps through this 5-role creative production pipeline:

1. **Creative & Visual Art Director (`profile-creative-director`)**
   - Maintains strict visual continuity with `assets/raw/hero-source.jpg`: Deep Cosmic Midnight (`#040714`), Electric Violet (`#A855F7` / `#8B5CF6`), Bioluminescent Cyan (`#38BDF8` / `#00E5FF`), Starlight White (`#F8FAFC`), and consistent 3D robot character design.
   - Never exposes private repository names in public artwork, scripts, or `README.md`.

2. **3D Key Art Generator (`image-generator`)**
   - Generates text-free, cinema-grade 3D illustrations (16:9 widescreen, right-weighted focal subject with clean dark starry negative space on the left for editorial typography) saved to `assets/raw/`.

3. **Cinema Motion VFX Animator (`motion-vfx-animator`)**
   - Composites razor-sharp 2x-supersampled Playwright HTML/CSS typography & frosted cosmic glass badges onto 3D key art and applies seamless periodic NumPy/Pillow optical VFX (twinkling stars, shooting stars, breathing volumetric rim glow, polygon-clipped holographic screen sheen, shuttle plasma trails, drifting bokeh dust), encoding to lightweight 24-bit Animated WebP (`assets/*.webp`).
   - Scripts:
     - `scripts/animate-hero.py` → `assets/hero-animated.webp` (`1200×675`, 36 frames)
     - `scripts/animate-projects.py` → `assets/project-*.webp` (`800×450`, 24 frames each)
     - `scripts/animate-outro.py` → `assets/footer-outro.webp` (`1200×440`, 28 frames)

4. **Cosmic Telemetry & UI Engineer (`svg-motion-engineer`)**
   - Maintains `scripts/update-telemetry.mjs` (live GitHub GraphQL + 53-week monotone cubic spline pulse waveform → `assets/telemetry.svg`), `.github/workflows/update-profile.yml`, `assets/divider.svg`, and the 4 clickable cosmic glass CTA pills (`assets/cta-*.svg`).
   - Strictly obeys GitHub `<img>` SVG sandbox rules (zero `<script>`, zero external `@import`/image URLs).

5. **Profile Visual QA Auditor (`profile-visual-auditor`)**
   - Validates XML well-formedness on all `assets/*.svg` and animation metadata (`is_animated == True`, clean alpha corners, target file sizes) on all `assets/*.webp`.
   - Renders `README.md` in a realistic `896px` GitHub Dark (`#0d1117`) and Light (`#ffffff`) browser harness via Playwright and visually inspects rendered screenshots before push.

## Quick Commands

```bash
# Refresh live GitHub telemetry SVG
node scripts/update-telemetry.mjs

# Re-render animated 3D WebP assets from assets/raw/
python3 scripts/animate-hero.py
python3 scripts/animate-projects.py
python3 scripts/animate-outro.py

# Validate all SVGs & Animated WebPs
python3 -c "import glob, xml.etree.ElementTree as ET; from PIL import Image; [ET.parse(f) for f in sorted(glob.glob('assets/*.svg'))]; [assert_anim := Image.open(f).is_animated or (_ for _ in ()).throw(AssertionError(f)) for f in sorted(glob.glob('assets/*.webp'))]; print('All SVGs & Animated WebPs OK')"
```
