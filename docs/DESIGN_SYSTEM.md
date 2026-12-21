# OBSIDIAN AURORA // HAUTE TECH — GitHub Profile Design System

> **Subject:** Trường Giang Nguyễn (`Marshal-Nguyen`)  
> **Location:** Ho Chi Minh City, Vietnam (`UTC+07:00`)  
> **Architecture:** 14 Modular Self-Contained Animated SVGs · GitHub `896px` Column · Retina `1200px` Master Grid  
> **Aesthetic Direction:** Apple VisionOS Spatial Glass × Swiss Editorial Grid × Haute Horlogerie Dark Titanium & Champagne Gold × Bioluminescent Cyan Telemetry

---

## 0. Non-Negotiable Constraints (GitHub `<img>` SVG Sandbox)

GitHub proxies and renders README SVGs inside `<img>` elements via `camo.githubusercontent.com`. Every SVG asset MUST obey:

1. **Zero external assets:** No `@import` fonts, no `<image href="https://...">`, no external CSS.
2. **Zero `<script>`:** Pure CSS `@keyframes` inside `<style>` + optional SMIL `<animate>` / `<animateTransform>`.
3. **Simulated Spatial Glass (No `backdrop-filter`):** Build glass depth via:
   - Rounded obsidian backing (`#05070E`, `rx="18"`) so cards read impeccably on both GitHub Dark and Light themes.
   - Clipped internal soft aurora `<ellipse>` blurs (`stdDeviation="36"–"56"`).
   - Multi-stop titanium glass fill (`rgba(13,19,34,0.88)` → `rgba(8,12,22,0.96)`).
   - `1px` specular top-edge linear gradient stroke (`rgba(255,255,255,0.16)` top → `rgba(255,255,255,0.03)` bottom).
4. **Anti-Cliché Mandate:** Zero rainbow GIFs, zero typing-SVG banners, zero shields.io badge walls, zero emojis in headings, zero private repository exposure.
5. **Accessibility & Performance:** Include `<title>` + `<desc>`, wrap animations with `@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }`, avoid heavy full-bleed `<feTurbulence>` noise.

---

## 1. Design Tokens

### 1.1 Color Palette

| Token | Hex / Value | Role |
| :--- | :--- | :--- |
| `--obsidian-void` | `#05070E` | Outer canvas backing & deepest recess |
| `--obsidian-deep` | `#080C16` | Secondary card recess & code well |
| `--titanium-glass` | `#0D1322` | Primary spatial glass panel surface |
| `--titanium-elevated` | `#131C31` | Elevated Bento cell / pill chip fill |
| `--gold-bright` | `#F7E7B7` | Champagne gold specular highlight |
| `--gold-primary` | `#E6C77F` | Champagne gold luxury accent & eyebrows |
| `--gold-deep` | `#B89346` | Brushed gold shadow stop |
| `--cyan-core` | `#38BDF8` | Primary futuristic telemetry & active lines |
| `--cyan-pulse` | `#00F0FF` | Bioluminescent peak glow & live beacon |
| `--nebula-indigo` | `#6366F1` | Ambient atmospheric depth orb |
| `--nebula-soft` | `#818CF8` | Secondary syntax / secondary telemetry |
| `--emerald-live` | `#34D399` | Live online status dot (`ONLINE // HCMC`) |
| `--ink-primary` | `#F8FAFC` | Display headlines, KPI numerals, titles |
| `--ink-secondary` | `#94A3B8` | Body copy, descriptions, pill labels |
| `--ink-muted` | `#475569` | Micro-telemetry, coordinates, grid ticks |
| `--hairline-specular` | `rgba(255,255,255,0.09)` | Default glass panel border |
| `--hairline-gold` | `rgba(230,199,127,0.28)` | Active/luxury highlighted border |
| `--hairline-cyan` | `rgba(56,189,248,0.24)` | Technical / telemetry highlighted border |

### 1.2 Shared SVG `<defs>` Gradients & Filters

```xml
<!-- Champagne Gold Metallic (Horizontal Luxury Text / Hairlines) -->
<linearGradient id="gold-metal" x1="0%" y1="0%" x2="100%" y2="0%">
  <stop offset="0%" stop-color="#B89346"/>
  <stop offset="35%" stop-color="#E6C77F"/>
  <stop offset="55%" stop-color="#F7E7B7"/>
  <stop offset="80%" stop-color="#E6C77F"/>
  <stop offset="100%" stop-color="#B89346"/>
</linearGradient>

<!-- Platinum Silk Headline Gradient -->
<linearGradient id="platinum-ink" x1="0%" y1="0%" x2="0%" y2="100%">
  <stop offset="0%" stop-color="#FFFFFF"/>
  <stop offset="65%" stop-color="#E2E8F0"/>
  <stop offset="100%" stop-color="#94A3B8"/>
</linearGradient>

<!-- Bioluminescent Cyan Beam -->
<linearGradient id="cyan-beam" x1="0%" y1="0%" x2="100%" y2="0%">
  <stop offset="0%" stop-color="#38BDF8" stop-opacity="0"/>
  <stop offset="50%" stop-color="#00F0FF" stop-opacity="0.95"/>
  <stop offset="100%" stop-color="#6366F1" stop-opacity="0"/>
</linearGradient>

<!-- Brushed Titanium Glass Fill -->
<linearGradient id="glass-fill" x1="0%" y1="0%" x2="100%" y2="100%">
  <stop offset="0%" stop-color="#111A2E" stop-opacity="0.92"/>
  <stop offset="50%" stop-color="#0B1120" stop-opacity="0.96"/>
  <stop offset="100%" stop-color="#070B14" stop-opacity="0.98"/>
</linearGradient>

<!-- Specular 1px Glass Rim Stroke -->
<linearGradient id="glass-rim" x1="0%" y1="0%" x2="0%" y2="100%">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.18"/>
  <stop offset="30%" stop-color="#E6C77F" stop-opacity="0.10"/>
  <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.03"/>
</linearGradient>

<!-- Holographic Shimmer Sweep (animated via translateX) -->
<linearGradient id="holo-sweep" x1="0%" y1="0%" x2="100%" y2="25%">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset="45%" stop-color="#E6C77F" stop-opacity="0.05"/>
  <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.10"/>
  <stop offset="55%" stop-color="#38BDF8" stop-opacity="0.05"/>
  <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
</linearGradient>

<!-- Soft Aurora Glow Filter -->
<filter id="aurora-blur" x="-30%" y="-30%" width="160%" height="160%">
  <feGaussianBlur stdDeviation="42"/>
</filter>

<!-- Crisp Telemetry Glow -->
<filter id="cyan-glow" x="-40%" y="-40%" width="180%" height="180%">
  <feGaussianBlur stdDeviation="3.5" result="blur"/>
  <feMerge>
    <feMergeNode in="blur"/>
    <feMergeNode in="SourceGraphic"/>
  </feMerge>
</filter>
```

### 1.3 Typography System (GitHub-Safe System Stacks)

- **Display / Editorial Sans (`--font-display`):**  
  `'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif`
- **Precision Telemetry Mono (`--font-mono`):**  
  `'SF Mono', 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace`

| Style Role | Font | Size | Weight | Tracking (`letter-spacing`) | Fill |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Hero Wordmark | Display | `44px` | `700` | `0.12em` | `url(#platinum-ink)` |
| Hero Sub-Title | Display | `15px` | `500` | `0.06em` | `#E6C77F` |
| Section Eyebrow | Mono | `10.5px` | `600` | `0.24em` | `#E6C77F` |
| Card Title | Display | `21px` | `600` | `0.02em` | `#F8FAFC` |
| KPI Numeral | Display | `34px` | `700` | `-0.02em` | `url(#platinum-ink)` |
| Body / Description | Display | `13px` | `400` | `0.01em` | `#94A3B8` |
| Code / Terminal | Mono | `12px` | `400` | `0.02em` | Syntax palette |
| HUD Micro-Label | Mono | `10px` | `500` | `0.16em` | `#64748B` / `#475569` |
| Pill Chip | Mono | `11px` | `500` | `0.04em` | `#CBD5E1` |

---

## 2. Animation Choreography ("Haute Horlogerie Calm")

Luxury feels unhurried, mechanical, and weightless. No jitter, no bounce, no rapid blinking.

| Motion Primitive | Target Elements | Duration | Easing | Behavior |
| :--- | :--- | :--- | :--- | :--- |
| `orbit-cw` | Outer gyroscope ring & tick dial | `24s` | `linear` | Continuous `0deg → 360deg` around focal pivot |
| `orbit-ccw` | Inner gyroscope arc & satellite nodes | `16s` | `linear` | Continuous `360deg → 0deg` counter-rotation |
| `aurora-drift` | Ambient indigo/cyan/gold nebula ellipses | `18s` | `ease-in-out` | Slow `translate(±24px, ±12px)` & opacity `0.18 ↔ 0.30` |
| `holo-sweep` | Diagonal specular light sheen | `9s` | `cubic-bezier(0.4, 0, 0.2, 1)` | Sweeps `translateX(-450px → 1550px)` once every 9s (3s travel, 6s rest) |
| `laser-pulse` | Divider & telemetry scan beam | `6.5s` | `ease-in-out` | Smooth glowing packet gliding left → right |
| `beacon-breathe` | Live online dot & project status dots | `3.6s` | `ease-in-out` | Core steady, outer halo scales `1 → 2.1`, opacity `0.55 → 0` |
| `cursor-blink` | Terminal caret (`marshal.profile.ts`) | `1.1s` | `steps(1)` | Clean crisp block caret blink (only discrete step in system) |
| `wave-flow` | Telemetry activity pulse & footer horizon | `12s` | `ease-in-out` | `stroke-dashoffset` flow + subtle vertical breathing `±4px` |
| `grid-glint` | Perspective horizon grid lines | `10s` | `ease-in-out` | Subtle opacity ripple `0.06 ↔ 0.14` |
| `cta-shimmer` | Luxury CTA pill specular pass | `7.5s` | `ease-in-out` | Staggered delays (`0s`, `1.8s`, `3.6s`, `5.4s`) across the 4 pills |

---

## 3. Modular SVG Component Specifications

All full-width modules use `viewBox="0 0 1200 H"` and render cleanly at `width="100%"` inside GitHub's `896px` README column (giving `1.34×` crisp native scale). Half-width Bento cards use `viewBox="0 0 590 230"` (`width="49%"` side-by-side). CTA pills use `viewBox="0 0 260 54"` (`width="23.5%"`).

---

### 3.1 `assets/hero.svg` — Cinematic Futuristic Hero (`1200 × 390`)

**Layout & Coordinate Blueprint:**
- **Outer Frame:** `x="0" y="0" width="1200" height="390" rx="20"`, fill `#05070E`, stroke `url(#glass-rim)` `1px`.
- **Atmosphere Layer (clipped to frame):**
  - Left-top ambient indigo orb: `cx="180" cy="60" rx="340" ry="180"`, fill `#6366F1`, opacity `0.18`, `aurora-blur`, `aurora-drift 18s`.
  - Right-center cyan orb: `cx="980" cy="195" rx="290" ry="190"`, fill `#38BDF8`, opacity `0.14`, `aurora-blur`, `aurora-drift 20s reverse`.
  - Bottom-left champagne gold warmth: `cx="280" cy="370" rx="260" ry="100"`, fill `#E6C77F`, opacity `0.11`, `aurora-blur`.
- **Animated Perspective Horizon Grid (bottom third, `y="275"` to `390"`):**
  - Vanishing point `(950, 210)`.
  - 9 subtle perspective rays + 5 horizontal logarithmic depth lines (`stroke="#38BDF8"`, opacity `0.05`–`0.12`, masked smoothly into void).
- **HUD Telemetry Corners (precision registration brackets, `14px` L-brackets in `#E6C77F` at 40% opacity):**
  - **Top-Left (`x="44" y="38"`):** Live emerald dot (`cx="44" cy="34" r="3.5"`, fill `#34D399` + breathing ring) + Mono `10.5px` uppercase: `SYS.ONLINE  //  HCMC · VN  ·  UTC+07:00`
  - **Top-Right (`x="1156" y="38"`, `text-anchor="end"`):** Mono `10.5px` muted `#94A3B8`: `EDITION 2026  ·  CAPRICORN  ·  09.01.03`
  - **Bottom-Right (`x="1156" y="362"`, `text-anchor="end"`):** Mono `9.5px` `#475569`: `LAT 10.8231° N  ·  LON 106.6297° E`
- **Left Editorial Identity Block (`x="52"` to `x="760"`):**
  - **Eyebrow (`x="52" y="102"`):** Small gold diamond glyph (`◆`) + Mono `11px` `#E6C77F`, tracking `0.26em`: `MARSHAL-NGUYEN  //  ARCHITECTURAL PROFILE`
  - **Display Wordmark (`x="50" y="162"`):** Display `46px` Bold, tracking `0.10em`, fill `url(#platinum-ink)`: `TRƯỜNG GIANG NGUYỄN`
  - **Gold Specular Rule (`x="52" y="180"`):** `width="120" height="1.5"`, fill `url(#gold-metal)` + subtle cyan tail `width="48"` (`#38BDF8`, opacity `0.45`).
  - **Role Line (`x="52" y="212"`):** Display `15px` Medium, tracking `0.05em`, fill `#CBD5E1` with `#E6C77F` middle dots:  
    `Frontend & Mobile Architect  ·  UI/UX & 3D Craftsman  ·  AI Agent Builder`
  - **Signature Philosophy Glass Plate (`x="52" y="248" width="676" height="86" rx="12"`):**
    - Fill `rgba(13,19,34,0.72)`, stroke `url(#glass-rim)`, left `2px` vertical accent bar `x="52" y="264" height="54"` fill `url(#gold-metal)`.
    - Quote line 1 (`x="74" y="283"`, Display `13.5px` italic `#E2E8F0`): `"Websites are not just code; they have souls, and those souls`
    - Quote line 2 (`x="74" y="305"`, Display `13.5px` italic `#E2E8F0`): `reflect the spirit of the coder behind them."`
    - Attribution micro-tag (`x="74" y="324"`, Mono `9.5px` `#64748B`, tracking `0.18em`): `— DESIGN PHILOSOPHY  //  SOULCRAFT ENGINEERING`
- **Right Orbital Gyroscope Emblem (Centered at `cx="968" cy="195"`):**
  - Inspired by an haute horlogerie tourbillon meets spatial holo-compass:
  - **Ring 1 (Outer Dial, `r="128"`):** Fine dashed stroke (`stroke-dasharray="2 10"`), `#E6C77F`, opacity `0.38`, `orbit-cw 24s`. Four cardinal micro-ticks at `0°, 90°, 180°, 270°`.
  - **Ring 2 (Titanium Arc, `r="102"`):** Split dual arcs (`stroke-dasharray="140 60 90 120"`), `stroke-width="1.5"`, `url(#gold-metal)`, `orbit-ccw 16s`.
  - **Ring 3 (Cyan Telemetry Orbit, `r="76"`):** Thin `#38BDF8` ring (opacity `0.45`) with two glowing orbital nodes (`r="3.5"`, `#00F0FF`, `cyan-glow`), `orbit-cw 12s`.
  - **Ring 4 (Inner Elliptical Gyro, `rx="58" ry="26"` rotated `-28deg` and `+28deg`):** Opacity `0.35`, `#818CF8` and `#E6C77F`, subtle pulse.
  - **Core Monogram (`cx="968" cy="195"`):** Dark obsidian medallion (`r="36"`, fill `#080C16`, stroke `url(#gold-metal)` `1.2px`) containing minimalist geometric `MG` / `MN` hairline monogram (`M·N`, Display `18px` `600`, tracking `0.16em`, fill `url(#gold-metal)`).
- **Holographic Light Sweep Overlay:** Angled rectangle (`width="260" height="500" transform="skewX(-22)"`), fill `url(#holo-sweep)`, animated across hero every `9s`.

---

### 3.2 `assets/divider.svg` — Razor-Thin Energy Pulse Divider (`1200 × 20`)

**Layout & Coordinate Blueprint:**
- **Canvas:** `1200 × 20`, transparent outer canvas so it floats seamlessly between sections.
- **Base Hairline:** `x1="40" y1="10" x2="1160" y2="10"`, `stroke-width="1"`, gradient (`#E6C77F` opacity `0 → 0.28 → 0`).
- **Center Precision Diamond:** Centered at `(600, 10)` — rotated `5×5` champagne-gold diamond (`#E6C77F`) flanked by two micro dots at `x="584"` and `x="616"` (`r="1.5"`, `#38BDF8`, opacity `0.65`).
- **Animated Laser Energy Packet:** `rect width="180" height="2" y="9" rx="1"` filled with `url(#cyan-beam)` (`cyan-glow`), gliding from `x="-180"` to `x="1200"` over `6.5s ease-in-out infinite`, clipped to `x="40..1160"`.

---

### 3.3 `assets/identity.svg` — Split Luxury Bento: Terminal & Capabilities (`1200 × 250`)

**Two-column Spatial Bento (`gap="20px"`):**
- **Left Panel (`x="0" y="0" width="600" height="250" rx="18"`):** Holographic Code Identity Terminal
- **Right Panel (`x="620" y="0" width="580" height="250" rx="18"`):** 2×2 Architectural Capabilities Grid

#### Left Panel: `marshal.profile.ts`
- **Container:** Fill `url(#glass-fill)`, stroke `url(#glass-rim)`, subtle cyan glow orb top-right (`cx="540" cy="30"`).
- **Window Header Bar (`y="0..38"`):** Bottom divider `rgba(255,255,255,0.06)`.
  - Three muted titanium/gold traffic lights at `x="24, 40, 56"`, `cy="19"`, `r="4"` (`#E6C77F` at 70%, `#38BDF8` at 55%, `#475569` at 60%).
  - Centered file tab (`x="300" y="23"`, Mono `11px`, `#94A3B8`): `marshal.profile.ts`
  - Right telemetry tag (`x="576" y="23"`, `text-anchor="end"`, Mono `9.5px`, `#34D399`): `UTF-8 · TS 5.x`
- **Line Numbers (`x="26"`, Mono `11.5px`, `#334155`) & Code Content (`x="48"`, `line-height="22px"`, starting `y="66"`):**
  - Colors: Keyword `#818CF8`, Identifier `#F8FAFC`, Key `#38BDF8`, String `#E6C77F`, Punctuation `#64748B`, Comment `#475569`.
  - Exact 8 lines:
    1. `const architect = {`
    2. `  name: "Nguyen Van Truong Giang",`
    3. `  handle: "Marshal-Nguyen",`
    4. `  base: "Ho Chi Minh City, VN (UTC+7)",`
    5. `  craft: ["Frontend", "Mobile", "3D Web", "AI Agents"],`
    6. `  ethos: "Software with soul & surgical precision",`
    7. `  status: "Open to visionary builds & collaborations",`
    8. `} as const;` + blinking champagne-gold block cursor (`width="7" height="13"`, fill `#E6C77F`, `cursor-blink 1.1s`).

#### Right Panel: 4 Architectural Capability Cards (2×2 Grid inside `x="620..1200"`)
- **4 Sub-Cards:** Each `width="282" height="118" rx="14"`, gap `16px` (`col1 x="620"`, `col2 x="918"`, `row1 y="0"`, `row2 y="132"`).
- Each card: fill `url(#glass-fill)`, stroke `url(#glass-rim)`, top-left bespoke `22×22` minimalist gold/cyan vector icon, index code top-right (`01`..`04`, Mono `10px` `#475569`), title (`15px` `600` `#F8FAFC`), 2-line crisp copy (`11.5px` `#94A3B8`).

| Index | Icon Concept | Title | Copy (2 tight lines) |
| :--- | :--- | :--- | :--- |
| `01` | Layered spatial diamond | `Interface Architecture` | `Pixel-calibrated React, Next.js & native` / `mobile systems built for fluid speed.` |
| `02` | Orbiting wireframe cube | `Spatial & 3D Craft` | `Interactive WebGL, Three.js & Blender` / `experiences with tactile motion depth.` |
| `03` | Neural node constellation | `Autonomous AI Agents` | `Custom MCP pipelines, Claude skill suites` / `& resilient multi-agent orchestration.` |
| `04` | Precision caliper grid | `End-to-End Systems` | `Typed APIs, real-time sockets & cloud` / `data layers from Figma to production.` |

---

### 3.4 `assets/tech-matrix.svg` — 4-Column Obsidian Glass Tech Matrix (`1200 × 320`)

**Layout & Coordinate Blueprint:**
- **Outer Frame:** `1200 × 320`, `rx="20"`, fill `#05070E`, stroke `url(#glass-rim)`.
- **Header Strip (`y="18..54"`):**
  - Left (`x="32" y="38"`): Mono `10.5px` `#E6C77F`, tracking `0.24em`: `02 // TECHNICAL ARSENAL`
  - Right (`x="1168" y="38"`, `text-anchor="end"`): Mono `10px` `#64748B`, tracking `0.14em`: `4 DISCIPLINES  ·  28 CORE CAPABILITIES`
  - Subtle horizontal scan line at `y="54"` with animated cyan shimmer (`laser-pulse 8s`).
- **4 Bento Pillar Columns (`y="68"`, `height="228"`, `width="274"`, `gap="16px"`, starting `x="28"`):**
  - Column X positions: `28`, `318`, `608`, `898`.
  - Each column card: `rx="14"`, fill `url(#glass-fill)`, stroke `url(#glass-rim)`.
  - **Column Header (`dy="28"`):** Gold eyebrow index (`01`..`04`) + Pillar Name (Mono `10.5px` `#E6C77F`, tracking `0.18em`).
  - **Clean Pill Chips (auto-sized flex-row flow inside `242px` inner width, `height="26"`, `rx="13"`, fill `#131C31`, stroke `rgba(255,255,255,0.08)`, Mono `10.5px` `#E2E8F0`):**
    1. **FRONTEND & MOBILE:** `React`, `Next.js`, `React Native`, `Expo`, `TypeScript`, `TailwindCSS`, `Vite`, `Redux`
    2. **BACKEND & DATA:** `Node.js`, `NestJS`, `Express`, `Socket.io`, `PostgreSQL`, `MongoDB`, `Firebase`, `AWS`
    3. **AI & AUTOMATION:** `AI Agents`, `MCP Workflows`, `Claude CLI`, `Python`, `Prompt Architecture`, `Tooling`
    4. **DESIGN & SPATIAL:** `Figma`, `Blender`, `Three.js`, `UI/UX Systems`, `Motion Design`, `Swift`
  - **Bottom Proficiency Pulse Bar (`y="272"` inside each card):**
    - Micro label (`DOMAIN DEPTH` left, percentage right in Mono `9.5px` `#64748B`):
      - Frontend & Mobile: `96%` (Gold → Cyan fill bar)
      - Backend & Data: `88%` (Cyan → Indigo fill bar)
      - AI & Automation: `92%` (Gold → Cyan fill bar)
      - Design & Spatial: `90%` (Indigo → Gold fill bar)
    - Animated subtle traveling highlight glint along the bar (`7s` staggered by `1.4s` per column).

---

### 3.5 Flagship Project Bento Cards (`590 × 230` each — 2×2 Clickable Grid)

All 4 cards share a disciplined Swiss-luxury Bento geometry so the 2×2 grid looks razor-aligned inside GitHub's README (`width="49%"` per card).

**Shared Card Geometry (`viewBox="0 0 590 230"`):**
- **Frame:** `x="0" y="0" width="590" height="230" rx="18"`, fill `url(#glass-fill)`, stroke `url(#glass-rim)`.
- **Ambient Accent Orb (clipped top-right `cx="510" cy="40"`):** Unique per project (subtle opacity `0.14`).
- **Top Bar (`y="26..56"`):**
  - Left (`x="26" y="26"`): `44×44` obsidian emblem housing (`rx="12"`, fill `#080C16`, stroke accent hairline) containing a **unique animated geometric vector emblem**.
  - Next to emblem (`x="84"`):
    - Category eyebrow (`y="39"`, Mono `9.5px`, tracking `0.20em`, fill `#E6C77F`).
    - Project Title (`y="62"`, Display `21px` `600`, fill `#F8FAFC`).
  - Top-Right Status Beacon (`x="564"`, `text-anchor="end"`):
    - Live pulsing dot + Mono `9.5px` badge (`PUBLIC · ACTIVE`, `#34D399` or `#38BDF8`) + crisp diagonal corner arrow `↗` inside a subtle `24×24` circle (`rgba(255,255,255,0.06)`).
- **Editorial Description (`x="26" y="106"`, 2 crisp lines, Display `13px`, `#94A3B8`, `line-height="20px"`):** Max ~64 chars/line.
- **Hairline Divider (`x1="26" y1="158" x2="564" y2="158"`, `rgba(255,255,255,0.07)`).**
- **Footer Row (`y="174..204"`):**
  - Left (`x="26"`): 3–4 clean tech pill chips (`height="24"`, `rx="12"`, fill `#131C31`, stroke accent hairline, Mono `10px` `#CBD5E1`).
  - Right (`x="564" y="191"`, `text-anchor="end"`): Mono `10px` `#E6C77F` tracking `0.12em`: `VIEW REPO ↗`

#### Individual Card Specifications

| File | Link Target | Eyebrow & Title | Accent & Animated Emblem | Exact 2-Line Copy | Tech Pills |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `assets/project-emoease.svg` | `https://github.com/Marshal-Nguyen/mental-care-UI` | `01 // WELLNESS AI`<br>**EmoEase** | **Cyan + Rose-Gold**<br>Pulsing concentric heartbeat/calm-wave halo (`6s` breathe) | `AI-powered mental wellness and therapeutic platform` / `pairing conversational guidance with serene UI craft.` | `React` · `AI Chatbot` · `Node.js` · `Wellness Tech` |
| `assets/project-portdeck.svg` | `https://github.com/Marshal-Nguyen/port-deck` | `02 // MACOS DEVTOOLS`<br>**Port Deck** | **Champagne Gold + Cyan**<br>Precision radar port-node matrix with rotating sweep (`10s`) | `Native macOS local port control, instant sharing, and` / `LAN guard utility engineered for daily developer flow.` | `JavaScript` · `macOS` · `DevTools` |
| `assets/project-claude-agent.svg` | `https://github.com/Marshal-Nguyen/Skill_Claude_Agent` | `03 // AUTONOMOUS AI`<br>**Skill Claude Agent** | **Indigo + Gold**<br>3-node orbital neural constellation with glowing signal pulse (`8s`) | `Autonomous personal AI agent skill suite and workflow` / `orchestration framework for high-leverage automation.` | `AI Agents` · `Workflows` · `JS` |
| `assets/project-portfolio3d.svg` | `https://github.com/Marshal-Nguyen/Portfolio3D` | `04 // SPATIAL WEB`<br>**Portfolio 3D** | **Cyan + Nebula Indigo**<br>Rotating isometric wireframe prism with gold core vertex (`14s`) | `Interactive spatial web and 3D experience blending` / `WebGL shaders, tactile motion, and editorial storytelling.` | `Three.js` · `WebGL` · `UI/UX` |

---

### 3.6 `assets/telemetry.svg` — Live GitHub Telemetry HUD (`1200 × 260`)

Designed both as a high-craft static-verified SVG today AND cleanly parameterized for an optional GitHub Action updater (`<!-- AUTO-SYNC -->` comment hooks or script template). **Strictly excludes private repository names.**

**Layout & Coordinate Blueprint:**
- **Outer Frame:** `1200 × 260`, `rx="20"`, fill `#05070E`, stroke `url(#glass-rim)`.
- **Header Strip (`y="16..46"`):**
  - Left (`x="32" y="34"`): Mono `10.5px` `#E6C77F`, tracking `0.24em`: `04 // LIVE GITHUB TELEMETRY`
  - Right (`x="1168" y="34"`, `text-anchor="end"`): Pulsing emerald dot + Mono `10px` `#64748B`: `ROLLING 12-MONTH WINDOW  ·  VERIFIED`
- **Top Row — 4 KPI Readout Glass Cells (`y="56"`, `height="94"`, `width="274"`, `gap="16px"`, `x="28, 318, 608, 898"`):**
  - Each cell: `rx="14"`, fill `url(#glass-fill)`, stroke `url(#glass-rim)`, subtle top micro-accent line (`width="36" height="2"`).
  - **KPI 01:** Label `CONTRIBUTIONS (12M)` · Value `2,030` (Gold/Platinum `34px` Bold) · Sub `Consistent shipping cadence`
  - **KPI 02:** Label `ORIGINAL REPOS` · Value `23` · Sub `15 Public  ·  8 Private (Stealth)`
  - **KPI 03:** Label `PRIMARY CORE` · Value `JS / TS` · Sub `54.4% combined engineering share`
  - **KPI 04:** Label `ACTIVE HORIZON` · Value `UTC+7` · Sub `Ho Chi Minh City · Native & Web`
- **Bottom Split (`y="166"`, `height="76"`):**
  - **Left Module (`x="28" width="668"`): Language Energy Distribution Bar**
    - Eyebrow (`y="182"`, Mono `10px` `#94A3B8`, tracking `0.18em`): `LANGUAGE SPECTRUM (OWN REPOSITORIES)`
    - Segmented rounded energy bar (`x="28" y="194" width="668" height="10" rx="5"`, track `#0D1322`) with subtle animated specular sweep across the full bar (`8s`):
      - `JavaScript` `29.4%` (`196px`) — `#E6C77F` (Champagne Gold)
      - `HTML` `28.3%` (`189px`) — `#38BDF8` (Cyber Cyan)
      - `TypeScript` `25.0%` (`167px`) — `#818CF8` (Nebula Indigo)
      - `Swift` `10.2%` (`68px`) — `#F7E7B7` (Pale Gold)
      - `Python` `5.2%` (`35px`) — `#34D399` (Emerald)
      - `Other` `1.9%` (`13px`) — `#334155` (Muted Slate)
    - Crisp inline legend row (`y="224"`, Mono `10.5px` `#CBD5E1`) with `6×6` rounded color swatches:  
      `JavaScript 29.4%   HTML 28.3%   TypeScript 25.0%   Swift 10.2%   Python 5.2%`
  - **Right Module (`x="716" width="456"`): Contribution Activity Pulse Waveform**
    - Glass recess (`rx="12"`, fill `#080C16`, stroke `rgba(56,189,248,0.14)`).
    - Micro header (`x="732" y="184"`, Mono `9.5px` `#64748B`): `CONTRIBUTION CADENCE  //  SIGNAL`
    - Smooth cubic-bezier telemetry waveform (`stroke="#38BDF8"`, `stroke-width="1.8"`, `cyan-glow`) + soft vertical cyan gradient area fill underneath + animated glowing pulse dot traversing the curve (`wave-flow 10s`).

---

### 3.7 Custom Luxury CTA Pill SVGs (`260 × 54` each — 4 Clickable Pills)

Displayed as a centered 4-pill horizontal dock directly above the footer. Each pill is individually clickable in Markdown (`<a href="..."><img src="assets/cta-*.svg" width="23.5%" /></a>`).

**Shared Pill Geometry (`viewBox="0 0 260 54"`):**
- **Outer Pill:** `x="1" y="1" width="258" height="52" rx="26"`, fill `url(#glass-fill)`, stroke hairline (`url(#gold-metal)` at 38% opacity for primary Email/GitHub, `#38BDF8` at 32% opacity for LinkedIn/Facebook).
- **Left Icon Disc:** `cx="28" cy="27" r="16"`, fill `#080C16`, stroke `rgba(255,255,255,0.10)` with crisp `16×16` minimalist monochrome/accent vector icon.
- **Label Stack (`x="54"`):**
  - Eyebrow (`y="22"`, Mono `8.5px` `#64748B`, tracking `0.20em`).
  - Action Title (`y="38"`, Display `13px` `600`, `#F8FAFC`, tracking `0.03em`).
- **Right Micro-Arrow:** `x="234" y="31"` crisp `↗` (`#E6C77F` or `#38BDF8`).
- **Animated Specular Sheen:** Subtle diagonal `holo-sweep` clipped to pill (`7.5s`, staggered start delays).

| File | Href Target | Eyebrow | Title | Accent & Delay |
| :--- | :--- | :--- | :--- | :--- |
| `assets/cta-email.svg` | `mailto:gianggg244@gmail.com` | `DIRECT MAIL` | `Email Me` | Gold `#E6C77F` · `0s` |
| `assets/cta-linkedin.svg` | `https://linkedin.com/in/truonggiangnguyen0901/` | `NETWORK` | `LinkedIn` | Cyan `#38BDF8` · `1.8s` |
| `assets/cta-facebook.svg` | `https://facebook.com/TruongGiangNguyen0901` | `SOCIAL` | `Facebook` | Indigo `#818CF8` · `3.6s` |
| `assets/cta-github.svg` | `https://github.com/Marshal-Nguyen` | `SOURCE` | `GitHub` | Gold `#E6C77F` · `5.4s` |

---

### 3.8 `assets/footer.svg` — Aurora Horizon Wave & Manifesto (`1200 × 170`)

**Layout & Coordinate Blueprint:**
- **Outer Frame:** `1200 × 170`, `rx="20"`, fill `#05070E`, stroke `url(#glass-rim)`.
- **Animated Dark Aurora Horizon Waves (bottom half, clipped to frame):**
  - Layer 1 (Back): Smooth cubic sine horizon from `y="112"`, fill gradient (`#6366F1` 18% → `#05070E` 0%), slow horizontal/vertical drift (`16s`).
  - Layer 2 (Mid): Glowing cyan hairline crest (`stroke="#38BDF8"`, opacity `0.45`, `stroke-width="1.2"`), fill (`#38BDF8` 10% → transparent), drift (`12s reverse`).
  - Layer 3 (Front): Champagne-gold razor crest (`stroke="url(#gold-metal)"`, opacity `0.55`, `stroke-width="1"`), drift (`20s`).
- **Centered Closing Manifesto (`text-anchor="middle"`, `x="600"`):**
  - Eyebrow (`y="44"`, Mono `10px` `#E6C77F`, tracking `0.28em`): `CRAFTED WITH PRECISION  //  OBSIDIAN AURORA`
  - Headline (`y="76"`, Display `20px` `500`, fill `url(#platinum-ink)`, tracking `0.04em`): `Building digital artifacts that endure.`
- **Availability Telemetry Strip (`y="116"`, centered rounded glass capsule `x="355" y="98" width="490" height="30" rx="15"`):**
  - Fill `rgba(13,19,34,0.82)`, stroke `rgba(230,199,127,0.22)`.
  - Pulsing emerald beacon + Mono `10.5px` `#CBD5E1`, tracking `0.12em`:  
    `AVAILABLE FOR SELECT BUILDS  ·  HCMC (GMT+7)  ·  RESPONSE < 2H`
- **Bottom Micro-Signature (`x="600" y="152"`, `text-anchor="middle"`, Mono `9.5px` `#475569`, tracking `0.18em`):**  
  `© TRƯỜNG GIANG NGUYỄN  ·  MARSHAL-NGUYEN`

---

## 4. README.md Assembly Blueprint

Keep `README.md` ultra-clean HTML centered alignment so GitHub renders zero extra spacing, zero markdown tables borders, and crisp responsive scaling:

```markdown
<div align="center">
  <img src="./assets/hero.svg" width="100%" alt="Trường Giang Nguyễn — Marshal-Nguyen Hero" />
</div>

<div align="center">
  <img src="./assets/divider.svg" width="100%" alt="" />
</div>

<div align="center">
  <img src="./assets/identity.svg" width="100%" alt="Identity & Core Architecture" />
</div>

<div align="center">
  <img src="./assets/divider.svg" width="100%" alt="" />
</div>

<div align="center">
  <img src="./assets/tech-matrix.svg" width="100%" alt="Technical Arsenal" />
</div>

<div align="center">
  <img src="./assets/divider.svg" width="100%" alt="" />
</div>

<!-- Flagship Builds (2x2 Clickable Bento Grid) -->
<div align="center">
  <a href="https://github.com/Marshal-Nguyen/mental-care-UI">
    <img src="./assets/project-emoease.svg" width="49%" alt="EmoEase — AI Mental Wellness Platform" />
  </a>
  <a href="https://github.com/Marshal-Nguyen/port-deck">
    <img src="./assets/project-portdeck.svg" width="49%" alt="Port Deck — Native macOS Local Port Control" />
  </a>
  <br />
  <a href="https://github.com/Marshal-Nguyen/Skill_Claude_Agent">
    <img src="./assets/project-claude-agent.svg" width="49%" alt="Skill Claude Agent — Autonomous AI Agent Suite" />
  </a>
  <a href="https://github.com/Marshal-Nguyen/Portfolio3D">
    <img src="./assets/project-portfolio3d.svg" width="49%" alt="Portfolio 3D — Interactive Spatial Web Experience" />
  </a>
</div>

<div align="center">
  <img src="./assets/divider.svg" width="100%" alt="" />
</div>

<div align="center">
  <img src="./assets/telemetry.svg" width="100%" alt="Live GitHub Telemetry" />
</div>

<div align="center">
  <img src="./assets/divider.svg" width="100%" alt="" />
</div>

<!-- Direct Channels Dock (4 Clickable Luxury Pills) -->
<div align="center">
  <a href="mailto:gianggg244@gmail.com">
    <img src="./assets/cta-email.svg" width="23.5%" alt="Email Trường Giang Nguyễn" />
  </a>
  <a href="https://linkedin.com/in/truonggiangnguyen0901/">
    <img src="./assets/cta-linkedin.svg" width="23.5%" alt="LinkedIn" />
  </a>
  <a href="https://facebook.com/TruongGiangNguyen0901">
    <img src="./assets/cta-facebook.svg" width="23.5%" alt="Facebook" />
  </a>
  <a href="https://github.com/Marshal-Nguyen">
    <img src="./assets/cta-github.svg" width="23.5%" alt="GitHub" />
  </a>
</div>

<br />

<div align="center">
  <img src="./assets/footer.svg" width="100%" alt="Trường Giang Nguyễn — Availability & Manifesto" />
</div>
```

---

## 5. Verification Checklist for `svg-motion-engineer`

Before sign-off, verify every SVG against these gates:
- [ ] All 14 SVG files exist under `assets/` with exact specified `viewBox` dimensions and `xmlns="http://www.w3.org/2000/svg"`.
- [ ] Zero external font imports, zero `<script>`, zero external image URLs, zero `backdrop-filter`.
- [ ] Zero emojis, zero private repo names, zero typos in Vietnamese diacritics (`Trường Giang Nguyễn`) and exact verified telemetry (`2,030`, `23` / `15 Public · 8 Private`, `29.4% / 28.3% / 25.0% / 10.2% / 5.2%`).
- [ ] Every card has `#05070E` rounded obsidian backing (`rx="18"` or `20`, pills `rx="26"`) so edges remain crisp on both GitHub Light and Dark themes.
- [ ] All CSS animations respect `@media (prefers-reduced-motion: reduce)` and stay within calm luxury tempos (`3.6s` beacon, `6.5s–24s` orbital/drift/sweep loops).
- [ ] All `<clipPath>` / `<linearGradient>` / `<filter>` IDs are clean and self-contained inside each file.
