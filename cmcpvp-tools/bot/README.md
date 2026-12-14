# CMCPVP bot

Runs 24/7. It does three things: tier results, tickets and welcomes.

- **Tier results, instantly.** A tester posts `player | kit | region | old -> new | score | @player`
  in #tier-test-logs → result in #tier-results within a second, tier role given, ✅ / ❌ on the line.
- **Tickets** (`tickets.py`). The panel in #support-tickets has a dropdown: General help, Report a player, Appeal,
  Partnership, Bug report, Staff application, Other. Each one pops up a short form, then a private channel
  opens in the **🎫 Tickets** category. Partnerships and staff applications only go to management.
  - Buttons: Claim (again to unclaim), Close, Close with reason. Staff tools menu: add/remove member, rename,
    priority (urgent pings management), transfer, ask the member to close, lock/unlock, transcript.
  - On close: HTML transcript in #staff-logs and in the member's DMs with a 1-5 star rating and feedback.
    Closed tickets can be reopened; they delete themselves after 24 hours.
  - Limits (2 open, 2-minute cooldown), blacklist, auto-close when the member stops answering (48h, with a reminder).
  - `/ticket panel · add · remove · close · stats · blacklist · settings`, saved replies with `/tag use · add · remove · list`.
  - `/ticket style`: colour (name, hex or RGB), rainbow colours per ticket, a panel that cycles through colours,
    dropdown or buttons (and their colour), emoji packs (default, animated, animated Minecraft), banner image or GIF,
    thumbnail, title, text, footer, dropdown text, reset. `/ticket emoji` sets any emoji for one type,
    `/ticket preview` shows the panel only to you. Every panel updates itself when the style changes.
- **Welcomer** (`welcomer.py`, cards in `cards.py`). Image card in #welcome with 5 designs (Arena, Minimal, Split, Neon,
  Pixel), a Wave button and links to rules, roles and support. Welcome DM, Member role, goodbye card, boost card,
  invite tracking, new-account alerts in #staff-logs and milestones.
  - `/welcome design · test · message · toggle · settings`, `/invites check · top`, `/growth`.

- **Server status** (`status.py`). One message that updates itself every minute: online or offline for Europe and
  Asia, players now / max, who's on, version, ping, uptime over 24 hours and today's peak, with Refresh and Show IPs
  buttons. The bot's activity shows the total online. `/status setup` posts it (optionally with a channel whose name
  shows the player count), `/status now` shows it only to you. Server addresses are at the top of `status.py`.

Settings, tickets and invites are kept in `bot/data.db` (made on first start, not in git).

## Setup (once)

1. Discord Developer Portal → your bot → **Bot** tab → turn on **Server Members Intent** and **Message Content Intent**.
   The bot needs Manage Channels, Manage Roles and Manage Server (for invite tracking); it already has them.
2. On an always-on machine with Python 3.10+, put this whole `cmcpvp-tools` folder there.
3. `pip install -r bot/requirements.txt` (installs discord.py and Pillow)
4. Start it: `DISCORD_TOKEN=your-token python3 bot/cmcpvp_bot.py`

On a Pterodactyl panel (most Minecraft hosts): make a **Python** server, upload `cmcpvp-tools`,
set the startup file to `bot/cmcpvp_bot.py`, and add `DISCORD_TOKEN` as a variable.

Never paste the token in Discord or in chat.
