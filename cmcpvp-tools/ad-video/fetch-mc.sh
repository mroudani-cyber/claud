#!/bin/sh
# Downloads the Minecraft textures used by the ad into public/mc (kept out of git: they are Mojang assets).
set -e
cd "$(dirname "$0")/public" && mkdir -p mc/item mc/block mc/entity
B=https://raw.githubusercontent.com/InventivetalentDev/minecraft-assets/1.21.4/assets/minecraft/textures
for i in arrow blaze_powder book bow breeze_rod clock_00 compass_00 cooked_beef crossbow_standby diamond diamond_axe diamond_chestplate diamond_helmet diamond_sword emerald enchanted_book end_crystal ender_pearl experience_bottle firework_rocket fishing_rod golden_apple golden_carrot golden_sword iron_sword lava_bucket mace name_tag nether_star netherite_axe netherite_chestplate netherite_helmet netherite_ingot netherite_sword potion potion_overlay redstone snowball splash_potion totem_of_undying trident water_bucket wind_charge writable_book; do curl -sf -o mc/item/$i.png $B/item/$i.png; done
for b in bedrock black_concrete cobblestone cobweb crafting_table_front crafting_table_top crying_obsidian deepslate_tiles diamond_block dirt end_stone gilded_blackstone glowstone gold_block grass_block_side grass_block_top iron_block netherite_block netherrack oak_planks obsidian polished_blackstone_bricks quartz_block_side red_concrete red_wool redstone_block respawn_anchor_side0 respawn_anchor_top sand sea_lantern smooth_stone stone stone_bricks tnt_side tnt_top white_concrete; do curl -sf -o mc/block/$b.png $B/block/$b.png; done
curl -sf -o mc/entity/steve.png $B/entity/player/wide/steve.png
curl -sf -o mc/entity/alex.png $B/entity/player/slim/alex.png
