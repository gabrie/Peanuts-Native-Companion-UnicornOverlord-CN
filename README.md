# Unicorn Overlord — Peanuts Native Companion (HK, 简体中文) 1.0.4

《圣兽之王》港版下屏 companion 汉化版：港版编号与双下屏尺寸适配（1.0.1）之上，界面与模块文本全部简体中文。

- 游戏：Unicorn Overlord 港版/亚洲版，TitleID `010054B01AD92000`，更新 1.05（v262144），main build `9C3116F0333EA157…`
- Companion 版本：1.0.4（官方欧美版 1.0.0 适配港版 + 汉化）
- 宿主：Peanuts Native / peanutduo，runtime 25 或更新（canvas_alt 识别下屏需要）；companion 不打进 APK，单独安装 zip
- 下屏识别：默认 canvas 1280×960（4:3，如 Lite+）；`canvas_alt` 1240×1080 + `when:"narrow"`，Thor 8:7 下屏自动切回官方原布局（rect_alt 为官方原 rect，默认 rect 为 1240×1080→1280×960 缩放）
- 动态名字（角色/职业/任务/地区）读游戏 `Unicorn_CN.CPK` 的 MsgSheet 简中文本；界面名词术语以游戏官方简中文本为准（金钱/勋章/声望/天之碎片/勇气/精力/亲密度/小队编成/转职/交纳物资/配置守卫/斗技场/皇家号令/快速呐喊/营救/疗愈等，均核自 MsgSheet 抽取文本）。
- 字体图集在官方 Inter 基础上补 CJK 字形，字集 = 动态名字 + 全部汉化界面文本（760 字），界面中文覆盖校验无缺字。

## 安装

把 zip 放到设备 `Download/Companion/`，在 Peanuts 里用 Install from file 安装。文件名不要改：

`010054B01AD92000-UnicornOverlord-1.0.4.dsmod.zip`

zip 大小 1,398,888 字节，SHA-256 `250de56b88db107825e887cac75918879a8bd777f7e73fbb4554751a669eb82f`。仓库根目录有该 zip 的 base64 分片（`.b64.part*`），`cat *.b64.part* | base64 -d > 010054B01AD92000-UnicornOverlord-1.0.4.dsmod.zip` 还原后校验 SHA-256。

**触摸写存档提醒**：任务页点任务行或“取消固定”会写存档里的固定任务（SAVE_BUF+0x4231A0），下次游戏存档时生效。先备份存档。隐藏上屏小地图默认关、不写存档。

## 没有官方对应的词（保留原文或描述性译法）

- 防剧透：官方文本无此词，Gabrie 定名（设置项与提示中）。
- 下屏助手（Tactician Companion）、下一步行动（Commander Next Steps）、错过提醒（Missables，官方只有“错过”动词）、实时追踪/实时信息、编成建议、露水（Dew，官方道具说明有“神奇露水”无单独类名）、剧透显示、首页、上一页/下一页、按地区、筛选、小地图（官方只有大地图/世界地图）、勇气槽、关卡时间、位置/坐标：companion 自有界面词，按官方名词组合描述性翻译。

## 遇到的问题与解决

- **官方 companion 只对欧美版**（010069401ADB8000，main C841FFE2…）：港版 TitleID/build-id 不同，模块 `supports_build`、manifest、package.json、数据文件名全部换港版实测值。港版 main 从更新 1.05 exefs 实测 build-id `9C3116F0333EA157526612D17354B3755737C4F2…`。
- **偏移核实**：港版 main 逐字节+重定位表实证：角色定义表基址 0x276DD68（游戏代码 5 处引用），头像 CharaImg 指针在条目+0x30（nid2=ALN、12=HOD、172=RNO、176=ILE、194=ALC 全部对上）；1.0.3 误改基址读+0 导致头像全没，1.0.4 改读+0x30。Z0 专用条目（nid 177-180 等）+0x30 是占位符无头像，1.0.4 按同名条目回退（鲁诺→RNO、霍德里克→HOD、加里→GRY、阿尔奇娜→ALC2，模拟五人全对）。
- **语言包**：官方模块只找 Unicorn_US/FR/DE/ES/IT.CPK，港版只有 CN/TW/KO，改为 CN 优先、TW/KO 兜底。
- **双下屏**：官方布局是 Thor 1240×1080。默认 canvas 改 1280×960 并缩放全部 rect/wrap_width，原 rect 存 rect_alt/wrap_width_alt，canvas_alt 声明 1240×1080 narrow，runtime 25 按下屏比例自动切换；min_runtime 升到 25。汉化未动布局，Thor 判定保留。
- **中文字体**：官方 font.mfnt 只有拉丁（225 字形）。MFNT 是连续码位记录，在官方图集下方追加 CJK 字形行（Noto Sans CJK Bold，advance 56/bearing_y 58）。1.0.1 字集只有动态名字 486 字；1.0.2 以官方图集为底重新生成，字集扩到动态名字+全部汉化文本 760 字，覆盖校验无缺字（U+3000 全角空格给 1×1 记录+advance 56）。
- **汉化截断警告**：Linux 构建 `-Werror=format-truncation` 因“佣兵（职业）”中文字节数超 `LiveChar.name[48]` 估算报错，扩到 64 解决；Android/Linux 双模块编译与模块测试均通过。
- **汉化脚本**：`source/tools/unicorn-overlord/localize_cn.py` 精确字符串字典替换 manifest 与模块文本（占位符保留），`make_cjk_font_cn.py` 重新生成字体图集。

## 源码

`source/` 是完整源码（官方 igawa6/eden-duo-companions 最新版为底加港版与汉化改动）：`native/`、`tools/`、`packages/UnicornOverlord/`、`docs/`。构建命令见 BUILD.md。2026-12-31 Gabrie 实机确认基本可用后全代码上传本仓库；从源码重编的包与交付包字节一致性不保证。

- **1.0.3 修复**：Spoiler Shield 改「防剧透」；字体短字形 bearing_y 逐字修正（一/顿号/句号等不再浮高，根源是生成脚本把所有字 bearing_y 写死 58，短字形浮高）；同伴页亲密度文案 %s/%u 参数传反（汉化调换占位符顺序参数没跟上）导致老存档进同伴页 crash，已换回并给 pub_sf 加 format 编译检查全模块扫描无同类错位。
- **1.0.4 修复**：头像表读条目+0x30 并同名回退，见偏移核实。1.0.3 误改基址读+0 导致头像全没，实证后修正，模拟五人头像文件名全对才打包。
- **设置页英文**：SETTINGS/BACK 是 peanutduo 运行时写死，不在 companion 包里，已在 peanutduo 引擎改设置/返回（随 peanutduo 新版生效）。

## 许可

GPL-3.0，见 LICENSE。基于 igawa6/eden-duo-companions 官方包修改，上游项目同为 GPL-3.0。
