#!/bin/bash
source "$(dirname "$0")/../env.sh" 2>/dev/null || true
# Builds the physics core for every platform. Needs godot-cpp ($GODOT_CPP), scons, the Android NDK ($ANDROID_HOME) and mingw-w64.
set -e; cd "$(dirname "$0")"; OUT=../game/native; mkdir -p $OUT; HERE=$PWD
one() { ( cd $GODOT_CPP && scons -j${J:-4} "$@" target=template_release api_version=4.7 build_profile=$HERE/profile.json >&2 ); }
I="-I$GODOT_CPP/include -I$GODOT_CPP/gen/include -std=c++17 -O3 -ffast-math -fvisibility=hidden -DNDEBUG"
case $1 in
linux) one platform=linux arch=x86_64; g++ -shared -fPIC $I ext.cpp $GODOT_CPP/bin/libgodot-cpp.linux.template_release.x86_64.a -o $OUT/libisland.linux.so;;
android) one platform=android arch=arm64 ANDROID_HOME=$ANDROID_HOME ndk_version=28.1.13356709; T=$ANDROID_HOME/ndk/28.1.13356709/toolchains/llvm/prebuilt/linux-x86_64/bin; $T/aarch64-linux-android24-clang++ -shared -fPIC $I -static-libstdc++ -Wl,-z,max-page-size=16384 ext.cpp $GODOT_CPP/bin/libgodot-cpp.android.template_release.arm64.a -o $OUT/libisland.android.arm64.so; $T/llvm-strip $OUT/libisland.android.arm64.so;;
windows) one platform=windows arch=x86_64 use_mingw=yes; x86_64-w64-mingw32-g++-win32 -shared -static $I ext.cpp $GODOT_CPP/bin/libgodot-cpp.windows.template_release.x86_64.a -o $OUT/island.windows.dll; x86_64-w64-mingw32-strip $OUT/island.windows.dll;;
esac; ls -la $OUT
