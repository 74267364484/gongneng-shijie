#!/bin/bash
# 用法: NDK=<android-ndk-r27c 路径> ./scripts/build_native.sh
set -e
NDK_BIN=${NDK:-/path/to/android-ndk-r27c}/toolchains/llvm/prebuilt/linux-x86_64/bin
"$NDK_BIN/aarch64-linux-android24-clang++" -shared -fPIC -O2 -Wall \
  -o modsrc/libLITEAPKS.COM.so modsrc/gongneng.cpp -llog -ldl -static-libstdc++
