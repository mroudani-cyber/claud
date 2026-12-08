# CMCPvP red / white / black theme

| Role | Colour | Was |
|---|---|---|
| Accent (names, numbers, kits, buttons) | `#E3172B` CMCPVP red | gold, yellow, aqua, purple |
| Errors | `#FF4F4F` lighter red, readable on dark chat | red |
| Success | white | green |
| Body text | `#C9C9C9` soft white | gray |
| Black (separators, brackets) | dark_gray | dark_gray |
| Titles (MATCH RESULT, RANK UP, PARTY...) | red-to-white gradient | gold |

## Install

1. Stop the server.
2. Replace `plugins/CMCPvP-1.1.2.jar` with `CMCPvP-1.1.2-redtheme.jar` (only messages.yml and the web pages inside are changed; the code is untouched).
3. Replace `plugins/CMCPvP/messages.yml` with this `messages.yml`. The file in the plugin folder wins over the one in the jar, so this step is required.
4. If `plugins/CMCPvP/web/` exists, replace `index.html` and `admin.html` there too.
5. Start the server (or `/pvpadmin reload` if you only changed messages.yml).

If the plugin's auto-updater installs a new CMCPvP version, the jar's built-in pages go back to the old colours; messages.yml in the plugin folder stays.

## Rebuild

    python3 retheme.py original/messages.yml messages.yml
    python3 retheme_web.py original/web/index.html web/index.html
