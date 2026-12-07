# CMCPVP bot

Runs 24/7. Does two things:

- **Tier results, instantly.** A tester posts `player | kit | region | old -> new | score | @player`
  in #tier-test-logs → result in #tier-results within a second, tier role given, ✅ / ❌ on the line.
- **Ticket buttons.** Adds General help / Report / Appeal / Partnership buttons to the panel in
  #support-tickets. A click opens a private thread with Claim and Close buttons. Closed tickets are logged in #staff-logs.

## Setup (once)

1. Discord Developer Portal → your bot → **Bot** tab → turn on **Server Members Intent** and **Message Content Intent**.
2. On an always-on machine with Python 3.10+, put this whole `cmcpvp-tools` folder there.
3. `pip install -r bot/requirements.txt`
4. Start it: `DISCORD_TOKEN=your-token python3 bot/cmcpvp_bot.py`

On a Pterodactyl panel (most Minecraft hosts): make a **Python** server, upload `cmcpvp-tools`,
set the startup file to `bot/cmcpvp_bot.py`, and add `DISCORD_TOKEN` as a variable.

Never paste the token in Discord or in chat.
