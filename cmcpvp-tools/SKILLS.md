# Design skills installed for this project

Installed in `.claude/skills/` at the repo root, so every Claude Code session opened on this repo loads them. Sources are pinned copies (no auto-update).

| # | You asked for | Installed skill(s) | Source |
|---|---|---|---|
| 1 | Frontend Design | `frontend-design` | anthropics/skills |
| 2 | Taste Skill | `design-taste-frontend` | leonxlnx/taste-skill (MIT) |
| 3 | Impeccable | `impeccable` (audit, critique, polish) | pbakaus/impeccable (Apache-2.0) |
| 4 | Interface Design | `ui-ux-pro-max`, `design` | nextlevelbuilder/ui-ux-pro-max-skill (MIT) |
| 5 | Artifacts Builder | `web-artifacts-builder` | anthropics/skills |
| 6 | Frontend UI Engineering | `frontend-design`, `pick-ui-library` | anthropics, emilkowalski/skill (MIT) |
| 7 | Prototype | `prototype` | emilkowalski/skill |
| 8 | Website Builder | `ui-ux-pro-max` (landing patterns) | nextlevelbuilder |
| 9 | Design Lang | `design-system` | nextlevelbuilder |
| 10 | UX Flow & Wireframer | `ui-ux-pro-max` (UX rules) | nextlevelbuilder |
| 11-14 | Minimalist, Neo-Brutalism, Terminal, Award | `design-taste-frontend` and `ui-ux-pro-max` style libraries | leonxlnx, nextlevelbuilder |
| 15 | 3D | `design-taste-frontend` (scenes, objects) | leonxlnx |
| 16 | Theme Factory | `theme-factory` | anthropics/skills |
| 17 | Popular Web Designs | `ui-ux-pro-max` (palettes, type scales) | nextlevelbuilder |
| 18 | UIUX Promax | `ui-ux-pro-max`, `ui-styling`, `banner-design` | nextlevelbuilder |
| 19 | Unslop | `design-taste-frontend`, `impeccable` | leonxlnx, pbakaus |
| 20 | Garden | `design-taste-frontend` (photos, backgrounds) | leonxlnx |
| 21 | GSAP Skills | `gsap-core`, `gsap-scrolltrigger`, `gsap-timeline`, `gsap-plugins`, `gsap-performance`, `gsap-utils`, `gsap-react`, `gsap-frameworks` | greensock/gsap-skills (MIT) |
| 22 | Transition | `vercel-react-view-transitions`, `choreograph` | vercel-labs/agent-skills, emilkowalski |
| 23 | React Bits | `gsap-react`, `animate` | greensock, emilkowalski |
| 24 | OpenMotion | `animate`, `choreograph`, `improve-animations`, `review-animations`, `find-animation-opportunities`, `animation-vocabulary` | emilkowalski |
| 25 | Algorithmic Art | `algorithmic-art` | anthropics/skills |
| 26 | Canvas Design | `canvas-design` | anthropics/skills |
| 27 | Slack GIF Creator | `slack-gif-creator` | anthropics/skills |
| 29 | Tailwind Design System | `design-system`, `ui-styling` | nextlevelbuilder |
| 30-34 | Brand Guidelines, Voice, Review, Discover | `cmcpvp-brand` (written for CMCPVP), `brand` | this repo, nextlevelbuilder |
| 35 | Font Pool | `ui-ux-pro-max` (font pairings), `design-taste-frontend` (type library) | |
| 37 | Vercel Web Design Guidelines | `web-design-guidelines` | vercel-labs/agent-skills |
| 38 | Accessibility Review | `web-design-guidelines`, `impeccable` audit | |
| 39 | Design Critique | `impeccable`, `break-ui`, `learn-taste` | pbakaus, emilkowalski |
| 40 | Web App Testing | `webapp-testing` | anthropics/skills |
| extra | | `fix-layout-shift`, `writing-guidelines` | emilkowalski, vercel-labs |

Not installed: **28 imagegen-frontend-mobile** and **36 Figma to Code** (no trustworthy public source found; Figma to Code also needs a Figma connector).

Fixes made while installing:
- Folder names changed to match each skill's declared name, so they load.
- Anthropic's `brand-guidelines` removed: it applies Anthropic's own colours. Replaced by `cmcpvp-brand` (red #E3172B, white, black; Teko + Inter; CMCPVP voice).
- Licence files copied next to each third-party skill.

Notes:
- `impeccable` downloads its own engine binary from the project's GitHub releases the first time its scripts run.
- `web-design-guidelines` fetches the latest Vercel guidelines from GitHub when used.
