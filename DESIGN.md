---
name: ORONORTE
description: Design system for oronorte.com, the /pilot, /support and /start pages, Reels, carousels and client work. Read this before building or changing any ORONORTE visual.
---

# ORONORTE DESIGN.md

## Visual theme & atmosphere
Night sky, gold instruments. A premium, calm, precise brand: deep near-black space, warm metallic gold, one bright North Star. Luxury that comes from restraint and craft, not decoration. Honest tone: "No promises. Measured results."

## Color
| Token | Value | Use |
|---|---|---|
| `--ink` | `#04050A` | Page background |
| `--ink2` | `#080A12` | Raised sections |
| `--panel` | `rgba(16,18,28,.62)` | Cards, glass panels |
| `--line` / `--line2` | `rgba(255,236,190,.10)` / `.20` | Hairline borders |
| `--text` | `#F2EEE4` | Body and headings |
| `--soft` | `#C9C2B2` | Secondary text |
| `--mute` | `#8E8878` | Captions, fine print (12px minimum) |
| `--gold` | `#E9C25A` | Eyebrows, icons, accents |
| `--gold2` | `#F7DC86` | Highlights |
| `--metal` | `linear-gradient(120deg,#B8872E,#FFF3C4 28%,#E9C25A 46%,#A97B26 66%,#F7DC86)` | Gold text and primary buttons only |
| `--good` / `--bad` | `#7FD1A8` / `#E08C7A` | Status only, never decoration |

Brand gradient for social: `#9A6E22 → #FFF3C4 → #D9AE4E`. Dark text `#140E04` on gold buttons.

## Typography
- Inter for everything; Syncopate (uppercase, wide tracking) only for the hero headline and agent names.
- Eyebrows: Inter 600, 12px, letter-spacing .32em, uppercase, `--gold`.
- H2: Inter 700, `clamp(30px, 4.2vw, 52px)`, line-height 1.08, tracking -.02em, balanced wrapping.
- Body: 16–18px, line-height 1.5–1.6. Nothing below 12px.

## Components
- **Buttons:** pill (999px radius), minimum 44px tall (50px default). `.btn.gold` = metal gradient + glow + shine sweep on hover; `.btn.ghost` = hairline border. One gold button per view.
- **Cards / plans:** 20–22px radius, hairline border, near-transparent fill. Featured card gets a gold border, soft gold shadow and a slow rotating light on its border.
- **Chat bubbles (NORTE demo):** customer = `#2a2111` with `#FFF3C4` text; agent = glass with hairline; every agent answer shows its source in small gold text; human handoff is called out.
- **Language switch:** EN / ES / PT pill group; every page bilingual at minimum.

## Depth & motion
- Hero: live WebGL2 faceted gold North Star (`/hero3d.js`): sways (never spins edge-on), follows pointer or device tilt, recedes on scroll. Desktop: copy left, star right. Phone: star above the headline, never behind text.
- Cards tilt in 3D toward the cursor with a soft spotlight (`/fx.js`, mouse only).
- Reveal on scroll: fade + 24px rise, .9s ease.
- Every animation pauses offscreen and stops under `prefers-reduced-motion`; content must read fully with motion off.
- No libraries for 3D; no heavy assets. Home page target: under 300 KB, LCP under 1 s, CLS 0.

## Do
- Show the product working (demo chat, ledger, real screens) instead of claiming results.
- Label every example as an example; show real prices and terms before any payment.
- Keep contrast at 4.5:1 or better and tap targets at 44px or larger.

## Don't
- No invented numbers, testimonials, logos, countdowns or "spots left".
- No emoji as icons (use inline SVG line icons in `--gold`).
- No purple/blue AI gradients, no stock robots, no copyrighted characters, music or footage.
- Don't put moving 3D behind body text.

## Tools
- `/.claude/skills/ui-ux-pro-max` (MIT) for UX rules and checklists; keep this file's brand over its suggested palettes.
- `/_tools/a11y_audit.py` checks contrast, tap size, text size, labels and overflow before shipping.
