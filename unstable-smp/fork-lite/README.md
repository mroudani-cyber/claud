# Lite patch for the 2.3.3 fork (voice + AI build)

Recompiled classes swapped into that fork's jar to fit a 6 GB host.
Voice recognition (Vosk), Piper and the local/Director AI are untouched.

- Bot caps: soldiers per side 20 max (default 12), fighting soldiers 24 max (16),
  army size 100% max (75), +% per party member 25 max (5), war army 10 max (5),
  citizen bots 5 max (2), roamers 2 max (1), FFA fighters 10 max (was 40),
  story bots 70 max (was 210+). Existing configs are clamped down on load.
- Bots.spawn refuses new bots while the heap is over 80% full.
- 24/7 (KeepAlive, its own main entrypoint): an always-on spectator bot at world
  spawn (alwaysOnBot, alwaysOnBotName) so free hosts never see an empty server, and a
  memory watchdog (memoryWatchdog, memoryWatchdogPercent=90) that clears roaming map
  bots before the host kills the server for running out of memory.
- Version 2.3.3.2 (fabric.mod.json also lists dev.unstablesmp.KeepAlive under main).

Build: compile src/*.java against the fork's own classes + its nested jars,
then zip the classes into a copy of the fork jar.
