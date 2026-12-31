# 构建说明

环境：Android NDK 28.2.13676358、CMake + Ninja、C++20；`EDEN_SOURCE_ROOT=/opt/peanuts-work/eden-sdk`（Ubuntu）。

```bash
export PATH=/opt/bananative-env/bin:$PATH
# Android 模块
cmake -S source/native/modules -B build-android -G Ninja \
  -DEDEN_SOURCE_ROOT=/opt/peanuts-work/eden-sdk \
  -DCMAKE_TOOLCHAIN_FILE=/opt/peanuts-work/android-sdk/ndk/28.2.13676358/build/cmake/android.toolchain.cmake \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-24 -DANDROID_STL=c++_static \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build-android --parallel 8 --target dsmod-uo
# Linux 模块 + 测试
cmake -S source/native/modules -B build-linux -G Ninja \
  -DEDEN_SOURCE_ROOT=/opt/peanuts-work/eden-sdk -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build-linux --parallel 8 --target dsmod-uo dsmod-uo-module-test
./build-linux/dsmod-uo-module-test
# strip 后打包（官方文件名格式）
python3 source/tools/build_dualscreen_package.py --package source/packages/UnicornOverlord \
  --output dist --title-id 010054B01AD92000 --name UnicornOverlord --version 1.0.4 \
  --module android-arm64-v8a=build-android/010054B01AD92000.so \
  --module linux-x86_64=build-linux/010054B01AD92000.so --abi 1 \
  --build-id 9C3116F0333EA157526612D17354B3755737C4F2000000000000000000000000 --min-runtime 25
mv dist/010054B01AD92000.dsmod.zip dist/010054B01AD92000-UnicornOverlord-1.0.4.dsmod.zip
```

manifest 双下屏变换脚本：`source/tools/unicorn-overlord/hk_transform.py`（从官方 manifest 生成，勿重复运行）。
汉化脚本：`source/tools/unicorn-overlord/localize_cn.py`（精确字符串字典，名词以官方简中为准）。CJK 字体脚本：`source/tools/unicorn-overlord/make_cjk_font_cn.py`（以官方 zip 内 font 为底重新生成，字集=动态名字+汉化文本，依赖 `/opt/peanuts-work/unicorn/cn-text/` 与官方包 `/opt/peanuts-work/unicorn/official/`）。旧 `make_cjk_font.py` 是 1.0.1 版，勿再用。模块打包前 strip（Android 用 NDK llvm-strip，Linux 用 strip）。

游戏本体编译（Ubuntu）：peanutduo 仓库 `scripts/peanuts-build.sh` 吃港版 XCI + 1.05 NSZ + 2 DLC NSP，`--nup` 输出目录、`--update 262144`；1725 个 shader 全译。推送用 `scripts/push-pack.py <android-pack> --game <.nup> --serial 3a83f053 --dest "/storage/9CDB-62BE/Peanut Roms/Unicorn Overlord"`。
