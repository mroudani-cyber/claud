#!/usr/bin/env python3
"""Give every rank a real Minecraft item as its Discord role icon.

Needs the server at boost level 2 (Discord refuses role icons below that).
    python3 role_icons.py            # set all icons
    python3 role_icons.py --clear    # remove them
"""
import base64, json, sys
from pathlib import Path
from discord_api import call, GUILD

HERE = Path(__file__).parent
ICONS = {
    # Staff
    "Owner": "nether_star", "Co-Owner": "totem_of_undying", "Server Manager": "beacon",
    "Head Admin": "netherite_sword", "Admin": "diamond_sword", "Developer": "command_block",
    "Senior Moderator": "mace", "Moderator": "iron_sword", "Trial Moderator": "stone_sword",
    "Helper": "book", "Support Team": "writable_book", "Head Tier Tester": "golden_helmet",
    "Tier Tester": "spyglass", "Event Manager": "firework_rocket", "Media Manager": "painting",
    "Builder": "diamond_pickaxe",
    # Special
    "Partner": "lead", "Tournament Champion": "golden_apple", "Tournament Winner": "gold_nugget",
    "Content Creator": "music_disc_pigstep", "YouTuber": "redstone", "Streamer": "amethyst_shard",
    "Media": "item_frame", "Legend": "dragon_breath", "MVP": "heart_of_the_sea", "VIP": "emerald",
    "Donator": "gold_ingot", "Early Supporter": "clock_00", "Beta Tester": "experience_bottle",
    "Bug Hunter": "spider_eye",
    # Tiers: material ladder, best to worst
    "HT1": "netherite_ingot", "MT1": "netherite_scrap", "LT1": "ancient_debris_side",
    "HT2": "diamond", "MT2": "diamond", "LT2": "diamond",
    "HT3": "emerald", "MT3": "emerald", "LT3": "emerald",
    "HT4": "gold_ingot", "MT4": "gold_ingot", "LT4": "gold_ingot",
    "HT5": "iron_ingot", "MT5": "copper_ingot", "LT5": "coal", "LT6": "flint",
}


def png(name):
    p = HERE / "role_icons" / f"{name}.png"
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()


def main():
    roles = {r["name"]: r["id"] for r in call("GET", f"/guilds/{GUILD}/roles")}
    clear = "--clear" in sys.argv
    for role, item in ICONS.items():
        call("PATCH", f"/guilds/{GUILD}/roles/{roles[role]}", {"icon": None if clear else png(item)},
             reason="Role icons")
        print(("cleared " if clear else "set ") + role)


if __name__ == "__main__":
    main()
