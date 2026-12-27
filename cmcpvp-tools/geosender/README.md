# GeoSender

GeoSender is a Paper 1.21 plugin. When a player joins, it checks where they are connecting from and sends them to the nearest CMCPVP region.

## How it works
- **Looking up the player.** Their IP is looked up in a local DB-IP country database (free, CC BY 4.0). The database downloads itself and refreshes every month. IPs are never sent to any web service.
- **Choosing a region.** GeoSender checks these in order:
  1. the player's own choice, made with `/region`;
  2. the country rules;
  3. the continent rules;
  4. `default-region`.
- **Moving the player.** Players on 1.20.5 or newer are moved with Minecraft's built-in transfer. Older clients, including 1.8.9 through ViaVersion, cannot be moved: they stay where they are and get a tip with the address of their closest region.

## Protection
- **Signed tickets.** Every transfer carries a ticket signed with HMAC-SHA256. A ticket can be used once, is tied to the player and their IP, is valid only on the target server, and expires after 60 seconds. A forged, replayed or tampered ticket is ignored.
- **No ping-pong.** After a player arrives, they are not moved again for 10 minutes. Players also have a `/region` cooldown, and each IP can be transferred only a few times per minute.
- **Health checks.** The other regions are pinged in the background, and nobody is sent to a server that is down, full or has `accepts-transfers=false`.
- **No repeated failed moves.** A player who comes straight back stays. When three players bounce off a region, it is paused for 5 minutes.
- **Safe config.** A typo in `config.yml` never overwrites the file; the last working settings stay in use.
- **Fails open.** If anything goes wrong (no database, unknown IP, any error), the player simply stays on the server they joined. The one exception is the login: while its database can't be opened, nobody can join (`login.if-database-down`), because anyone could otherwise use a staff name.
- **Login handoff.** A player who switches with `/region` while logged in to AuthMe stays logged in on the other region, as long as the ticket is valid and the account is registered in the shared AuthMe database.

## Setup (same jar on every region)
1. Put `GeoSender-1.1.0.jar` in `plugins/` on every server and start each server once.
2. In `server.properties` on every server, set `accepts-transfers=true`.
3. Open `plugins/GeoSender/config.yml` and fill in each region's `host` and `port`. Keep this file private.
4. Set `this-server` to `eu` on the EU server, `asia` on the Asia server and `na` on the North America server (Dallas).
5. Copy the `secret` from the first server to all the others. It must be identical on every server.
6. Run `/geosender reload`, then `/geosender status`.

## Commands
| Command | Permission | What it does |
|---|---|---|
| `/region` | `geosender.switch` (everyone) | Opens the region menu |
| `/region <id>` | `geosender.switch` | Moves you there and remembers your choice |
| `/region auto` | `geosender.switch` | Goes back to automatic routing |
| `/geosender status` | `geosender.admin` (op) | Shows region health, the database and the config |
| `/geosender lookup <player>` | `geosender.admin` | Shows where a player resolves to |
| `/geosender check <ip>` | `geosender.admin` | Tests the routing for an IP |
| `/geosender send <player\|all> <region>` | `geosender.admin` | Moves players, for a restart for example |
| `/geosender reload` | `geosender.admin` | Reloads the config |

Players with `geosender.bypass` (nobody has it by default) are never moved automatically.

## Build
```
mvn package   # target/GeoSender-1.1.0.jar
```

## Which server am I, real ping, restarts

- **Which server am I:** CMCPvP calls every address in its server list and checks which one is itself, then tells GeoSender. A folder copied from another server fixes its own `this-server`.
- **Before joining:** players are moved on the connecting screen (`routing.move-before-join`), so they load one world. Anything unclear is decided after the join, like before.
- **Real ping:** each server saves the ping players really have (`routing.use-real-ping`, needs the shared MySQL). The closest server is used until their own ping shows another one is at least 20 ms better.
- **Restarts:** when a server stops, its players go to the best server that is still online (`routing.move-on-stop`) and get a message to go back when it is up again (`/region back`). A crash can't be caught.
- `geosender.bypass` can't be read on the connecting screen, so it counts from a player's second join on a server.
