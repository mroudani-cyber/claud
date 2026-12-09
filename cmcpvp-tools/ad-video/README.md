# CMCPVP ad (Remotion)

54 s, 1920x1080, 30 fps. Storyboard and timings: `video.md`.

    ./fetch-mc.sh                                   # Minecraft textures (not in git)
    python3 audio/make_vo.py <kokoro-model-dir>     # voice lines + public/audio/timing.json
    python3 audio/make_music.py                     # original music bed + sound effects
    npx remotion studio                             # preview
    npx remotion render CMCPVPAd out/cmcpvp-ad.mp4  # export

The voice is Kokoro (free, local). To use ElevenLabs instead, write the same
`public/audio/vo_*.wav` files and keep `timing.json`.

Voice: `python3 audio/make_vo_fish.py` (Fish Audio, needs an API key on api.fish.audio). Set FISH_VOICE to another voice id to change the narrator.
