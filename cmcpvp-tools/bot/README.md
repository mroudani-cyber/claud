# CMCPVP bot

Runs 24/7. Type `/help` on Discord for the command list and `/bot panel` to switch parts on or off.

| Part | What it does | Commands |
|---|---|---|
| Game (`game.py`) | Player profiles, comparisons, leaderboards, who is online, ranked results. Reads the same public data as the website | `/player /compare /top /online /ip /live` |
| Tier results | A tester posts `player \| kit \| region \| old -> new \| score \| @player` in #tier-test-logs, the result is posted and the role given | |
| Tickets (`tickets.py`) | Private channel per ticket, forms, claim, priority, transcripts, ratings, saved replies | `/ticket /tag` |
| Moderation (`mod.py`) | Every action is a numbered case in #staff-logs. Anti-spam and extra logs (off at first) | `/mod`, hold a message > Apps > Report message |
| Community (`community.py`) | Giveaways, polls, duel posts, chat levels, road to 100 members, role picker, suggestions, reminders | `/giveaway /poll /duel /level /levels /goal /roles /suggest /remind` |
| Welcomer (`welcomer.py`) | Welcome, goodbye and boost cards, welcome DM, invite tracking | `/welcome /invites /growth` |
| Chat (`chat.py`) | Swear filter and automatic answers | `/chat` |
| Status (`status.py`) | A message that updates every minute with players, version and uptime | `/status now /status setup` |
| Staff (`panel.py`) | Control panel, setup check, backups, announcements with a preview | `/bot /announce` |

Roles, channels and servers are in `ids.py`. Servers that must stay out of this repository go in `bot/private.json`:
`{"servers": [["North America", "cm_na", "host", 25565]]}`.

Until **Servers open** is switched on in `/bot panel`, the bot never shows an address and says that it opens soon.

## Setup (once)

1. Discord Developer Portal > your bot > **Bot**: turn on **Server Members Intent** and **Message Content Intent**.
2. Upload the zip to a host that runs Python 3.10 or newer, unzip it there. Start file: `main.py`.
3. Add a variable `DISCORD_TOKEN` with the token. If the host has no variables, put the token alone in `bot/token.txt`.
4. Start it, then run `/bot check` on Discord. It lists anything that is missing.

Updating: keep `bot/data.db`. It holds tickets, warnings, levels and settings. `/bot backup` downloads a copy.

If the Minecraft plugin uses the same bot, both can run together: its `/link` and `/cheaters` are left alone.

Never paste the token in Discord or in chat.
