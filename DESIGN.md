---
# ZZLUXORA v10 Design System Specification
version: "1.0.0"
creative_north_star: "The Obsidian Control Deck"
platform: "desktop"
framework: "PySide6 / PyQt6 (Qt6 QSS & QPainter)"

tokens:
  colors:
    surface:
      bg_root: "#1e1e1e"
      bg_surface: "#262626"
      bg_elevated: "#2f2f2f"
      surface_void: "#080808"
      surface_obsidian: "#111111"
      surface_trough: "#151515"
      surface_input: "#191919"
      surface_hover: "#3a3a3a"
      surface_cap: "#383838"
    border:
      subtle: "#383838"
      strong: "#4f4f4f"
      highlight: "#06b6d4"
    accent:
      amber: "#f59e0b"
      cyan: "#06b6d4"
    status:
      success: "#22c55e"
      success_bg: "#143521"
      success_border: "#166534"
      danger: "#ef4444"
      danger_bg: "#3b1818"
      danger_border: "#991b1b"
      warning: "#eab308"
      warning_bg: "#2b2510"
      info: "#2563eb"
      info_bg: "#1e3a5f"
      info_border: "#2563eb"
      active_cue_bg: "#243322"
      executor_active_bg: "#262626"
    typography:
      text_primary: "#ffffff"
      text_secondary: "#d4d4d4"
      text_muted: "#a3a3a3"
      text_contrast_unpatched: "#d4d4d4"
    channels:
      dimmer: "#d97706"
      red: "#dc2626"
      green: "#16a34a"
      blue: "#2563eb"
      white: "#f8fafc"
      amber: "#f59e0b"
      uv: "#7c3aed"
      cyan: "#06b6d4"
      magenta: "#d946ef"
      yellow: "#eab308"
      strobe: "#eab308"
      shutter: "#eab308"
      pan_tilt: "#8b5cf6"
      color_macro: "#ec4899"
      gobo: "#0284c7"
      prism: "#6366f1"
      program: "#9333ea"
      speed: "#525252"
      effect: "#ec4899"
      maintenance: "#4f4f4f"
      empty: "#2c2c2c"
    hardware:
      fader_cap_top: "#474747"
      fader_cap_mid: "#383838"
      fader_cap_bot: "#242424"
      fader_rib_highlight: "#4f4f4f"
      fader_rib_shadow: "#151515"
      fader_clear_bg: "#2d1414"
      tick_major: "#6b6b6b"
      tick_minor: "#3c3c3c"
      truss_chord: "#343434"
      truss_brace: "#232323"
      rigging_clamp: "#797979"
      rigging_knob: "#8a8a8a"
      cooling_fin: "#2a2a2a"
      fixture_chassis: "#161616"
      yoke_bracket: "#444444"

  typography:
    display:
      family: "JetBrains Mono, Consolas, monospace"
      size: "14px"
      weight: 800
      features: "tabular-nums"
    section:
      family: "Inter, Segoe UI, Ubuntu, sans-serif"
      size: "13px"
      weight: 700
      letter_spacing: "0.5px"
    control:
      family: "Inter, Segoe UI, Ubuntu, sans-serif"
      size: "12px"
      weight: 600
    micro:
      family: "JetBrains Mono, Consolas, monospace"
      size: "9px"
      weight: 700
      features: "tabular-nums"

  rounded:
    none: "0px"
    xs: "2px"
    sm: "4px"
    md: "6px"
    pill: "999px"

  spacing:
    xs: "4px"
    sm: "8px"
    md: "12px"
    lg: "16px"
    xl: "24px"
---

# Design System: ZZLUXORA (The Obsidian Control Deck)

## 1. Overview
The design language of **ZZLUXORA v10** is rooted in the industrial reality of professional touring lighting consoles (**grandMA3 onPC**, **Avolites Titan**, **ChamSys MagicQ**) and precision aerospace telemetry decks.

### Creative North Star: *"The Obsidian Control Deck"*
In low-light Front-of-House (FOH) environments, the console surface must not illuminate the operator's face with bright glare, nor should it fatigue the eyes during hours of rehearsal. It uses a matte obsidian chassis with high-contrast functional luminescent accents.

### Core Doctrine: The 10% Accent Rule
- Exactly 90% of the UI surface is composed of matte dark neutrals (`#1e1e1e` to `#262626`) and dark trough framing (`#151515`).
- At most 10% of any view is occupied by high-contrast functional accents:
  - **grandMA Amber Gold (`#f59e0b`)**: Master Dimmer authority, primary tab indicator, active cue focus.
  - **Neon Cyan (`#06b6d4`)**: DMX channel fader rails, selection rings, active telemetry.
  - **Emerald Green (`#22c55e` / `#16a34a`)**: Active Art-Net transmission (`[STOP]` active toggle), master `[GO+]`, save actions.
  - **Crimson Red (`#ef4444`)**: Emergency Blackout, stop triggers, destructive clear actions.

---

## 2. Colors & Contrast
- **WCAG AAA Compliance**: Minimum 7:1 contrast for high-rate DMX values; 4.5:1 for secondary parameter labels.
- **Tonal Layering**: Depth is achieved via pure planar stepping (`#1e1e1e` -> `#262626` -> `#2f2f2f`) and crisp 1px borders (`#383838` / `#4f4f4f`), never via fuzzy drop shadows or artificial glow.
- **Pure Neutral Greys**: every surface, border, and text grey is strictly neutral (`R = G = B`), with no slate or blue cast. The owner requirement of 10 December 2026 is a pure dark grey console; saturated colour is reserved for meaning (DMX channels, status, master).
- **Zero Gray-on-Color**: Labels on colored tags are rendered in pure white `#ffffff` or dark obsidian `#14161a`, never washed-out mid-gray.

---

## 3. Typography & Numerals
- **Tabular Figures**: All DMX values (0–255), frame rates, BPM, frequencies, and timing countdowns mandate fixed-width monospace figures (`tabular-nums`) to prevent text jitter during 43.07 FPS streaming.
- **Fixed Scaling**: Responsive layouts adjust container gutters and fader spacing, never fluidly scaling font sizes past their defined steps.

---

## 4. Layout & Density
- **Header Hierarchy**:
  - Level 1: OS Window Title Bar (`ZZLUXORA [filepath]`).
  - Level 2: Native Menu Bar (`File`, `Fixture`, `Preview`, `Setting`, `Help`, `About`).
  - Level 3: Program View Bar (6 Workspaces on left, Art-Net status badge, `[BLACKOUT]`, `[PLAY]` on right).
- **Workspaces**:
  - Grid matrices maintain maximum 24 columns with 46x46px cells for optimal 768p and 1080p fit.
  - Mixer desk spans 513 faders (Grand Master 68x275px fixed, Channels 52x230-255px).

---

## 5. Elevation, Shapes & Depth
- **Zero Decorative Shadow**: FOH lighting operators need crisp boundaries, not diffuse light clouds.
- **Physical Bevels**: Controls use subtle 1px highlight top borders (`#4f4f4f`) and 1px shadow bottoms (`#151515`) to simulate mechanical keycaps.
- **Radius Hierarchy**: 4px for buttons and grid cells, 6px for floating windows and dialog panels, 2px for slider caps.

---

## 6. Hardware Tactility & Signature Widgets
- **Tactile Fader (`TactileFader`)**:
  - Long thin recessed rail with a cut inner shadow, matching the physical MA strip.
  - Tall ribbed cap: full-width grip grooves, each one highlight over shadow, with a painted white index line.
  - Dense analog scale on both sides (`FL`, `50`, `0` labels), with a diamond at the centre detent.
  - Restrained level indicator: neutral grey on channels, amber on the Grand Master only, no glow.
  - Touch-safe quick-zero action button.
- **Master Playback Transport (`[GO+]`)**:
  - Commanding 48px height, 2px green glowing border, live countdown progress bar for active crossfades.
- **Visualizer Canvases (2D & 3D)**:
  - Center-aligned adaptive truss rigging and drop cables.
  - Matrix multi-cell LED lenses on PAR bodies with adjustable beam spread (15°–60°).
  - Uninhibited 360° inverted orbit, front eye-level default camera, and collapsible control drawer.

---

## 7. Anti-Slop Industrial Rules (Prohibited vs Required)
| Anti-Pattern (Banned) | Industrial Standard (Required) |
| :--- | :--- |
| Transport button emojis (`⏮`, `▶`, `⏹`) | Technical console markers: `[PREV]`, `[GO+]`, `[FADE BLACK]` |
| Raw unicode hamburger (`☰`) | Vector SVG icon via `ui/icons.py:get_hamburger_svg()` |
| Decorative em-dashes (`—`) | Clean console delimiters: pipe `\|` or colon `:` |
| Fake cyberpunk orbs / glowing text shadows | Crisp vector geometry with luminescent core fills |
| Generic blue/green web buttons (`#2563eb`) | Industrial console emerald (`#16a34a`) & dark sapphire (`#1e3a5f`) |
| Unpatched numbers fading into darkness | High-contrast `#d4d4d4` numbers with crisp contrast |

---

## 8. Interactive State Matrix (7-State Completeness)
Every interactive control (Buttons, Sliders, Tabs, Faders) explicitly defines:
1. **Idle/Default**: Base matte finish.
2. **Hover**: +10% lightness lift, 1px highlight edge.
3. **Active/Pressed**: 1px downward visual displacement, inset border.
4. **Focused**: 1px cyan neon outline (`#06b6d4`).
5. **Checked/Latched**: Solid accent fill (`#16a34a` for Play, `#f59e0b` for Active Tab).
6. **Disabled**: 40% opacity, lowered contrast, non-interactive cursor.
7. **Streaming/Live**: Dynamic color feedback reflecting active Art-Net packet flow.
