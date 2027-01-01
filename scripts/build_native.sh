#!/bin/bash
# 编译 native 变体（静态链接自编译 Dobby，静态链接 libc++，无 libc++_shared 依赖）
# 用法: NDK=/path/to/android-ndk-r27c ./scripts/build_native.sh [变体key...]
set -e
cd "$(dirname "$0")/.."
NDK_BIN="${NDK:-/opt/android-ndk-r27c}/toolchains/llvm/prebuilt/linux-x86_64/bin"
CXX="$NDK_BIN/aarch64-linux-android24-clang++"
DOBBY_INC="${DOBBY_INC:-../dobby_old/include}"
DOBBY_LIB="${DOBBY_LIB:-../dobby_old/build/libdobby.a}"
mkdir -p out
build_one() {
  name=$1; mode=$2; mzh=$3; ezh=$4; bgfx=${5:-0}
  "$CXX" -shared -fPIC -O2 -std=c++17 -D_GNU_SOURCE \
    -DMODE_SCAV=$mode -DMENU_ZH=$mzh -DENABLE_ZH=$ezh -DBEAUTY_GFX=$bgfx \
    -I "$DOBBY_INC" -I cpp -o "out/lib_${name}.so" \
    cpp/gongneng.cpp "$DOBBY_LIB" -llog -ldl -static-libstdc++
  echo "built out/lib_${name}.so"
}
python3 scripts/gen_zh.py cpp/zh_dict.hpp
ONLY="$@"
want() { [ -z "$ONLY" ] && return 0; case " $ONLY " in *" $1 "*) return 0;; esac; return 1; }
want menu_en && build_one menu_en 0 0 0 0
want menu_zh && build_one menu_zh 0 1 1 0
want scav_en && build_one scav_en 1 0 0 0
want scav_zh && build_one scav_zh 1 1 1 0
want scav_beauty && build_one scav_beauty 1 1 1 1
exit 0
