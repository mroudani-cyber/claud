#!/bin/bash
# the contact solver for the engine: Linux ( here ) and Windows ( the game )
cd "$(dirname "$0")"; O="-O3 -march=x86-64-v2 -ffast-math -Wall -Wno-misleading-indentation -fvisibility=hidden -shared"; mkdir -p ../game/bin
gcc $O -fPIC cling.c godot.c -o ../game/bin/libcling.linux.so -lm && x86_64-w64-mingw32-gcc $O -static-libgcc cling.c godot.c -o ../game/bin/cling.windows.dll -Wl,-Bstatic -lwinpthread && strip ../game/bin/*.so; x86_64-w64-mingw32-strip ../game/bin/*.dll
ls -la ../game/bin
