---
name: cmcpvp-brand
description: CMCPVP's brand identity (red, white and black; Teko and Inter; voice for a cracked Minecraft PvP practice server). Use for anything made for CMCPVP - the website, Discord banners and posts, plugin messages, menus, arenas, graphics and copy - and to review whether an output is on-brand.
---

# CMCPVP brand

CMCPVP is a cracked Minecraft PvP practice server: ranked and unranked duels, LT5 to HT1 tiers, FFA, parties, tournaments. The look is competitive, sharp and dark: red on black with white text.

## Colours

| Token | Hex | Use |
|---|---|---|
| Red | `#E3172B` | Primary accent: buttons, highlights, tier names, key numbers, active states |
| Red light | `#FF3B4E` | Hover, gradients, errors on dark backgrounds |
| Black | `#060607` | Page background |
| Ink | `#0A0A0A` | Text on red or white fills |
| Card | `#0F0F11` / `#141417` | Panels and cards |
| White | `#FFFFFF` | Main text, success states |
| Muted | `#A1A1AA` | Secondary text |
| Lines | `#FFFFFF14` / `#FFFFFF24` | Borders and dividers |

Rules:
- Only red, white, black and greys. No green for success (use white), no gold/orange/blue/purple accents.
- Red is an accent, not a background for long text. One red focal point per view.
- Titles may use a red-to-white gradient (`#E3172B` to `#FFFFFF`).
- In Minecraft chat use `#E3172B` for highlights, `#FF4F4F` for errors, white for success, `#C9C9C9` for body text, `dark_gray` as the black (true black is invisible in chat).

## Type

- Display: **Teko** 600-700, uppercase for big headings, tight line-height (~0.86-0.95).
- Body and UI: **Inter** 400-800. Small labels: Inter 800, 11-12px, uppercase, letter-spacing 0.12em.
- Fallbacks: `system-ui, sans-serif`. Minecraft surfaces use the game font; keep text short there.

## Voice

- Short, direct, confident. Talk to the player: "Queue up", "Prove your tier".
- PvP words players use: duel, queue, kit, tier (LT5 to HT1), NoDebuff, BuildUHC, Crystal, FFA, Elo, rank up.
- No corporate filler, no "unleash", no emoji spam. One emoji at most, only where it carries meaning.
- Never promise rewards, unbans or deals in public copy; staff decide those.
- Be honest about the server being cracked (offline-mode); don't imply official Mojang affiliation.

## Review checklist

Use this when asked whether something is on-brand:
1. Palette limited to the tokens above; red used as accent, not flooded.
2. Headings in Teko, body in Inter (or game font in-game).
3. Contrast: white or muted text on black passes WCAG AA; red text only at 16px+ or bold.
4. Copy is short, player-facing and uses the right PvP terms.
5. Nothing imitates another server's brand (Minemen, Hypixel, etc.) or Mojang/Microsoft branding.

## Assets in this repo

- Website: `cmcpvp-tools/website/` (tokens in `assets/site.css` `:root`).
- Discord banners: `cmcpvp-tools/banners/`.
- Plugin message theme: `cmcpvp-tools/plugin-theme/`.
- Arenas: `cmcpvp-tools/arenas/`.
