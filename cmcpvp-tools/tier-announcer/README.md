# CMCPvP Tier Announcer

A small add-on plugin. When a player gets their first tier in a kit, or ranks up, it posts
to the Discord `#tier-results` channel. CMCPvP itself is not changed: the add-on reads the
web API CMCPvP already runs for its leaderboard site (`/api/kits`, `/api/leaderboard`,
`/api/player`).

## Install

1. Put `CMCPvP-TierAnnouncer-1.0.0.jar` in `plugins/` next to CMCPvP and restart.
2. In Discord: `#tier-results` > Edit Channel > Integrations > Webhooks > New Webhook > Copy Webhook URL.
3. Paste it as `webhook-url` in `plugins/CMCPvP-TierAnnouncer/config.yml` (on the server only, never in chat).
4. `/tierannounce reload`, then `/tierannounce test` to see a preview post.

The first check only learns everyone's current tiers, so nothing old is posted.
`/tierannounce` shows whether it can reach CMCPvP's web API. If it can't, set `api-url`
to the address of CMCPvP's web server (its port is in `plugins/CMCPvP/config.yml`).

## Build

    mvn package      # Java 21, Paper API 1.21.11
