"""The welcome card the bot posts in #welcome when someone joins."""
import json
from pathlib import Path

ICON = "https://cdn.discordapp.com/icons/1574852051366707240/5c6bfc12a42f832548570bd1d18a027d.png?size=128"
WELCOME_CHANNEL = 1579795657663840286
CH = dict(rules=1574861378504892518, roles=1574861388546048142, ranking=1574861385798778882,
          duel=1574861400306618428, tickets=1574861403532034048)
EMO = json.loads((Path(__file__).with_name("emoji_ids.json")).read_text())


def e(n):
    return f"<:cm_{n}:{EMO['cm_' + n]}>"


def card(user_id, name, avatar_url, member_count):
    """Discord message body (content + one embed) for a new member."""
    return {
        "content": f"<@{user_id}>",
        "embeds": [{
            "author": {"name": "WELCOME", "icon_url": ICON},
            "title": f"{e('sword')}  Welcome, {name}",
            "description": f"You're member **#{member_count}** of CMCPVP.",
            "color": 0xE3172B,
            "thumbnail": {"url": avatar_url},
            "fields": [
                {"name": "Start here", "inline": True, "value":
                    f"<#{CH['rules']}>\n<#{CH['roles']}>\n<#{CH['ranking']}>"},
                {"name": "Then", "inline": True, "value":
                    f"Pick your kits in **Channels & Roles**\nFind a fight in <#{CH['duel']}>"},
            ],
            "footer": {"text": "CMCPVP · Cracked Minecraft PvP", "icon_url": ICON},
        }],
        "allowed_mentions": {"users": [str(user_id)]},
    }
