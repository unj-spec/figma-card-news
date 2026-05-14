# Design system — Soft Geometry

The visual language for this carousel. Every value here is calibrated — DO NOT improvise variations without explicit user request.

## Canvas

- **Size**: 1080 × 1350 (Instagram 4:5)
- **Layout**: 4 frames laid out horizontally in Figma with 100px gutters
- **Coordinate origin**: top-left (Figma standard)
- **Safe area**: 90px left/right margin, 130–150px top, 50–90px bottom

## Color palette

Single hue family — pink — 7 calibrated stops, plus white.

| Token | Hex | Figma RGB (0–1) | Use |
|---|---|---|---|
| BG | `#FDF4F7` | `{r:0.992, g:0.957, b:0.969}` | Page background |
| PINK_50 | `#FBEAF0` | `{r:0.984, g:0.918, b:0.941}` | Highlight cards, badges, light text on accent |
| PINK_100 | `#F4C0D1` | `{r:0.957, g:0.753, b:0.820}` | Card borders, large decorative circles |
| PINK_200 | `#ED93B1` | `{r:0.929, g:0.576, b:0.694}` | Index pills, small circles, dividers (with 0.5 opacity) |
| PINK_ACCENT | `#D4537E` | `{r:0.831, g:0.325, b:0.494}` | The hero accent — 1–2× per page max |
| PINK_800 | `#993556` | `{r:0.600, g:0.208, b:0.337}` | Subtitles, muted body text |
| INK | `#4B1528` | `{r:0.294, g:0.082, b:0.157}` | Primary text |
| WHITE | `#FFFFFF` | `{r:1, g:1, b:1}` | Text on accent backgrounds, card fill |

### Decorative circle patterns

**Page 1 & 4 (cover/close — bookend pattern):**
- Top-right: cx=940, cy=180, r=120, PINK_100 @ 0.55
- Bottom-left: cx=130, cy=1180, r=160, PINK_100 @ 0.4
- Small accent: page-specific (Page 1: cx=900,cy=1240,r=60 / Page 4: cx=900,cy=1100,r=40), PINK_200 @ 0.5–0.6

**Page 2 & 3 (interior pages):**
- Top-right small: cx=980, cy=120, r=80, PINK_100 @ 0.45
- Page 2 only — bottom-left: cx=80, cy=1260, r=100, PINK_100 @ 0.35

## Typography

Two fonts in conversation:
- **Gaegu** — Korean hand-drawn display, used for all headlines, indices, CTAs, brand name
- **Gowun Dodum** — Korean clean modern sans, used for body, labels, captions

Both available on Figma's font server.

### Size scale

| Element | Font | Size | Notes |
|---|---|---|---|
| Page 1 cover headline | Gaegu | 115 | Hook lines |
| Page 4 CTA question | Gaegu | 105 | Closing rhyme |
| Page 2 definition | Gaegu | 100 | Big def line |
| Page 3 setup | Gaegu | 78 | Smaller — needs room for cards below |
| Card title (page 3) | Gaegu | 32 | Per card |
| CTA button label | Gaegu | 30 | Inside accent block |
| Page 1 keyword / Page 4 brand | Gaegu | 30–34 |
| Index pill number | Gaegu | 28 |
| Tag pill ("2026 TREND") | Gaegu | 28 |
| SWIPE label | Gaegu | 26 |
| Page 1 subcopy | Gowun Dodum | 38 |
| Page 2 body / Page 4 invitation | Gowun Dodum | 32–34 |
| Index pill label | Gowun Dodum | 26 |
| Page 1 source line | Gowun Dodum | 24 |
| Page 3 card desc | Gowun Dodum | 21 |
| Page number | Gowun Dodum | 22 |

### Letter spacing

Only one use case: `letter-spacing: 2` on the page 1 category subtitle. Everywhere else, leave at 0 — Gaegu and Gowun Dodum have natural loose spacing.

## Components

### Index pill (top-left of pages 2–4)
- Position: `(90, 130)` — page 4 uses `(90, 150)` instead
- Size: 76 × 56, corner radius 28 (full pill)
- Fill: PINK_200
- Number text inside: Gaegu 28, WHITE, centered (resize text to 76×32)
- Label text next to it: at `(184, 144)` — Gowun Dodum 26, PINK_800

### Tag pill (page 1 only)
- Position: `(90, 140)`
- Auto-sized width based on content (≈ 220 for "2026 TREND")
- Same construction as index pill but with different label

### Decorative circle
- Always semi-transparent (0.35–0.6 alpha)
- Always PINK_100 or PINK_200
- Never overlaps important text

### Card (page 3)
- Size: 900 × 110, corner radius 24
- Stacking stride: 126px (110 height + 16 gap)
- Base 4 cards: WHITE fill, PINK_100 stroke 2px
- 5th card: PINK_ACCENT fill, no stroke (text inverts to WHITE / PINK_50)
- Number badge: 30px PINK_50 circle at `(150, ty+55)`, Gaegu 30 number inside (color PINK_ACCENT regardless of card variant)
- Title: Gaegu 32 at `(210, ty+22)`
- Desc: Gowun Dodum 21 at `(210, ty+68)`

### Highlight box (page 2)
- 900 × 120 rect at `(90, 1180)`, corner radius 28
- Fill PINK_50, stroke PINK_200 2px
- Text at y=1218, Gowun Dodum 32, mixed colors via segment split

### CTA block (page 4)
- 900 × 260 rect at `(90, 960)`, corner radius 32, fill PINK_ACCENT
- 3 check-circle + label rows, stride 75px, first row at y_offset 45
- Check circle: PINK_50, r=22; checkmark drawn as vector path with stroke PINK_ACCENT 3px
- Label: Gaegu 30, WHITE

### Page number
- Always at y=1325 (bottom band)
- Right-anchored at x=990: create text with `textAlignHorizontal: 'RIGHT'`, resize to width 990, x=0
- Gowun Dodum 22, PINK_800
- Format: "01 / 04", "02 / 04", etc.

### SWIPE pill (page 1 only)
- 150 × 56 at `(840, 1200)`, corner radius 28, fill INK
- "SWIPE →" centered, Gaegu 26, PINK_50

## Layout principles

1. **Asymmetric balance** — Headlines hug the left edge at x=90. Labels and page numbers ride opposite corners.
2. **Single column** — No multi-column layouts. The 900px content width is single-column on every page.
3. **Page consistency** — Pages 1 and 4 share decorative pattern (cover/close); pages 2 and 3 share interior scaffold.
4. **Accent restraint** — PINK_ACCENT appears 1–2 times per page max. If more emphasis needed, use PINK_800.
5. **No mid-page horizontal rules** — Only allowed: a 2px PINK_200 @ 0.5 divider as section separator. No vertical lines.
