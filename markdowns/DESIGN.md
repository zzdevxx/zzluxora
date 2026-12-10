---
# ZZLUXORA v10 Design System Specification (The Obsidian Control Deck)
version: "1.0.0"
creative_north_star: "The Obsidian Control Deck"
platform: "desktop"
framework: "PySide6 / PyQt6 (Qt6 QSS & QPainter)"
---

# DESIGN.md | ZZLUXORA v10 Industrial Design System

## 1. Overview & Creative North Star: "The Obsidian Control Deck"
ZZLUXORA v10 adopts the physical presence of professional touring consoles (**grandMA3 onPC**, **Avolites Titan**, **ChamSys MagicQ**) and precision aerospace instrumentation:
- **The 10% Accent Rule**: Exactly 90% matte obsidian metal (`#1e1e1e` to `#262626`) and dark trough framing (`#151515`). Exactly 10% purposeful luminescent accents (`#f59e0b` amber, `#06b6d4` cyan, `#22c55e` emerald, `#ef4444` crimson). Every neutral is a pure grey (`R = G = B`), no slate or blue cast.
- **Fixed 4-Tier Typography Scale**: High-contrast, tabular numerals (`tabular-nums`) across all metrics, eliminating character jitter during 43.07 FPS streaming.
- **7-State Completeness**: Every control defines Idle, Hover, Pressed, Focused, Checked/Latched, Disabled, and Live Streaming.
- **Anti-Slop Industrial Rules**: Zero emojis, zero fake cyberpunk glows, and clean technical separators (`|`, `:`).

---

## 2. Color Palette & Semantic Tokens
- **Chassis Surfaces**:
  - `Theme.BG_ROOT`: `#1e1e1e` (Deep neutral charcoal)
  - `Theme.BG_SURFACE`: `#262626` (Panels, cards, tab containers)
  - `Theme.BG_ELEVATED`: `#2f2f2f` (Headers, dialogs, floating windows)
  - `Theme.SURFACE_VOID`: `#080808` (Deep stage visualizer canvas)
  - `Theme.SURFACE_OBSIDIAN`: `#111111` (Stage floor platform)
  - `Theme.SURFACE_TROUGH`: `#151515` (Recessed fader grooves & cable runs)
  - `Theme.SURFACE_INPUT`: `#191919` (Input fields & table bases)
- **Accents & Operational States**:
  - `Theme.ACCENT_AMBER`: `#f59e0b` (Grand Master authority & active tab highlight)
  - `Theme.ACCENT_CYAN`: `#06b6d4` (DMX channel fader rails & telemetry outlines)
  - `Theme.COLOR_SUCCESS`: `#22c55e` (Art-Net active streaming)
  - `Theme.COLOR_DANGER`: `#ef4444` (Blackout & emergency triggers)
- **Borders & Dividers**:
  - `Theme.BORDER_SUBTLE`: `#383838`
  - `Theme.BORDER_STRONG`: `#4f4f4f`
  - `Theme.BORDER_HIGHLIGHT`: `#06b6d4`

---

## 3. Hardware Tactility & Signature Widgets
1. **Tactile Fader (`TactileFader`)**:
   - Long thin recessed rail with cut inner shadow, matching the physical MA strip.
   - Tall full-width ribbed cap (`#4f4f4f` highlight, `#151515` shadow) with painted white index line.
   - Dense analog scale on both sides (`FL`, `50`, `0`) and a diamond centre detent.
   - Restrained level indicator: neutral grey on channels, amber on the Grand Master.
   - Touch-safe quick-zero action button.
2. **Master Playback Transport (`[GO+]`)**:
   - Commanding 48px height, 2px green glowing border, live countdown progress bar for active crossfades.
3. **Stage Visualizer (2D & 3D)**:
   - Center-aligned adaptive truss rigging and drop cables.
   - Realistic 3D PAR LED chassis with multi-cell LED matrix lens array and adjustable beam spread (15°–60°).
   - Inverted orbit mouse controls, eye-level front default camera, and collapsible control drawer.

---

## 4. Anti-Slop Industrial Rules
- Replace transport symbol glyphs (`<<`, `|>`, `[]`) with technical console markers (`[PREV]`, `[GO+]`, `[FADE BLACK]`).
- Replace raw unicode hamburger glyph with vector SVG icons (`ui/icons.py`).
- Replace decorative em-dashes (U+2014) with technical pipes (`|`).
- High-contrast unpatched channel numbers (`#d4d4d4`).
