#!/usr/bin/env python3
"""Localize Unicorn Overlord companion (HK) to Simplified Chinese.
Terms follow official in-game CN text (MsgSheet extracts). Companion-invented
labels with no official counterpart are listed in NO_OFFICIAL at the end.
Run on Ubuntu against /opt/peanuts-work/unicorn-src (idempotent-ish: exact
English literal replacement; already-translated strings are untouched)."""
import json, os, re, sys

ROOT = "/opt/peanuts-work/unicorn-src"
CPP = f"{ROOT}/source/native/modules/010054B01AD92000.cpp"
DATA_H = f"{ROOT}/source/native/modules/uo_data.h"
MANIFEST = f"{ROOT}/source/packages/UnicornOverlord/dualscreen/manifest.json"
PACKAGE = f"{ROOT}/source/packages/UnicornOverlord/package.json"
VERSION = "1.0.2"

# ---------- manifest text / label / choices / title ----------
MANIFEST_TR = {
    "Unicorn Overlord": "圣兽之王",
    "Tactician Companion  ·  Western v1.05": "下屏助手  ·  港版 v1.05",
    "Load a save file to start live tracking.": "读取存档后开始实时追踪。",
    "Battle HUD  ·  Squad Synergy  ·  Rapport  ·  Allies  ·  Quests":
        "战斗  ·  小队编成  ·  亲密度  ·  同伴  ·  任务",
    "Open Settings": "打开设置",
    "GOLD": "金钱", "HONORS": "勋章", "RENOWN": "声望", "SHARDS": "天之碎片",
    "Settings": "设置", "Valor:": "勇气：", "VALOR": "勇气",
    "Open Live Battle HUD ->": "打开战斗界面 ->",
    "Renown & Promotion Progress": "声望与转职进度",
    "Commander Next Steps": "下一步行动",
    "Live Map": "大地图", "Battle HUD": "战斗", "Squad Synergy": "小队编成",
    "Rapport Steps": "亲密度对话",
    "Home": "首页", "Map": "地图", "Battle": "战斗", "Squads": "小队",
    "Allies": "同伴", "Rapport": "亲密度", "Quests": "任务", "Guide": "指南",
    "All": "全部", "Deliver": "交纳物资", "Towns": "村镇", "Tasks": "任务",
    "Recenter": "回到当前位置",
    "STAGE CLOCK": "关卡时间", "Live Tactical Map": "关卡地图",
    "Full Map": "大地图",
    "Counters": "克制",
    "Front Row  ·  Takes melee & shields the back": "前排  ·  承受近战并保护后排",
    "Back Row  ·  Support, Magic & Ranged": "后排  ·  支援、魔法与远程",
    "Live Battle Arrangement Advisor": "小队编成建议",
    "Class Counter Matrix  (Tap Counters to return)": "职业克制表（点“克制”返回）",
    "Cavalry": "骑兵",
    "2x vs Infantry · High road speed · Weak to Fliers (2x) & Soldiers":
        "对步兵2倍 · 道路移动快 · 弱飞行兵（2倍）与兵士",
    "Fliers": "飞行兵",
    "2x vs Cavalry · 50% ground evade · Weak to Archers (2x)":
        "对骑兵2倍 · 地面闪避50% · 弱射手（2倍）",
    "Archers": "射手",
    "2x vs Fliers · Truestrike vs Scouts · Weak to Armored":
        "对飞行兵2倍 · 对斥候必中 · 弱重装兵",
    "Armored": "重装兵",
    "Walls physical & archers · Weak to Magic & Warrior/Breaker":
        "挡物理与弓箭 · 弱魔法与战士",
    "Magic & Breakers": "魔法与战士",
    "Shreds Armored tanks · Weak to Radiant Knights & Scouts":
        "克重装兵 · 弱圣洁骑士与斥候",
    "Scouts & Thieves": "斥候与盗贼",
    "High evade & PP steal · Countered by Truestrike & Swords":
        "高闪避并夺取PP · 被必中与剑克制",
    "Healers & Support": "治疗与支援",
    "Clears debuffs & sustains squads · Always protect in Back Row":
        "解除减益并维持小队 · 务必放在后排保护",
    "Recruited": "已加入", "Bench": "未编成", "Promotable": "可转职",
    "Unrecruited": "未加入",
    "< Prev Page": "< 上一页", "Next Page >": "下一页 >",
    "< Previous Page": "< 上一页",
    "Ready Now": "可对话", "Near Next Lv": "接近下一级", "All Bonds": "全部亲密度",
    "Relationship Next-Step Guide": "亲密度下一步指南",
    "Active": "进行中", "Completed": "已完成", "By Region": "按地区",
    "Missables": "错过提醒", "Unpin": "取消固定",
    "Economy": "金钱与勋章", "Tactics": "策略", "Valor": "勇气",
    # settings
    "Auto-Switch to Battle HUD": "自动切换到战斗界面",
    "Hide Top-Screen Minimap": "隐藏上屏小地图",
    "Spoiler Shield (Hide Names & Hints)": "防剧透（隐藏名字与提示）",
    "Show Synergy & Guide Tips": "显示编成与指南提示",
    "Show Rapport Map Distances": "显示亲密度地图距离",
    "Off": "关", "On": "开", "Map Tab": "地图页", "Map + Battle": "地图+战斗",
}

# ---------- module string literals (exact match, placeholders preserved) ----------
CPP_TR = {
    # region / hero / class fallback + recruit hints
    "Region 1": "地区1", "Region 2": "地区2", "Region 3": "地区3",
    "Region 4": "地区4", "Region 5": "地区5", "Overworld": "大地图",
    "Ally #%u": "同伴 #%u", "Class #%u": "职业 #%u",
    "Story recruitment in %s.": "在%s随主线加入。",
    "Side quest recruitment in %s.": "在%s完成任务后加入。",
    "Overworld encounter or town liberation in %s.": "在%s大地图相遇或解放村镇后加入。",
    "Arena / Coliseum progression in %s.": "在%s推进斗技场后加入。",
    "Missable in %s: spare or accept after battle.": "在%s可能错过：战后饶恕或接受。",
    "Missable in %s: talk with a linked ally during battle, or spare.":
        "在%s可能错过：战斗中让关联同伴对话，或饶恕。",
    "Missable in %s: recruit linked ally and deliver Divine Shards.":
        "在%s可能错过：让关联同伴加入并交纳天之碎片。",
    "Missable in %s: duel with your squad leader during the side battle, then accept.":
        "在%s可能错过：支线战斗中让队长与其单挑，然后接受。",
    "Missable in %s: spare during early quest to unlock recruitment later.":
        "在%s可能错过：前期任务中饶恕，之后才能加入。",
    "Recruitable in %s.": "可在%s加入。",
    "%s Main Entry": "%s主线入口",
    "Treasure Map %s": "藏宝图 %s",
    "Divine Shard Offering %s": "交纳天之碎片 %s",
    "Cemetery Restoration (%s)": "墓地复兴（%s）",
    "Auxiliary Sigil Trial": "自由关卡",
    "Quarry / Map Survey %s": "采掘场/地图调查 %s",
    "Town Liberation %s": "解放村镇 %s",
    "Stronghold Siege %s": "攻打据点 %s",
    "Quest %d": "任务 %d",
    # header / overview
    "Unicorn Overlord Companion": "圣兽之王下屏助手",
    "Title Screen - Load a Save": "标题界面 - 请读取存档",
    "Waiting for save to load...": "等待读取存档……",
    "Spoiler Shield Active": "防剧透已开启",
    "Spoilers: On": "剧透显示：开",
    "Spoilers: Off": "剧透显示：关",
    "Spoiler Hidden": "防剧透隐藏中",
    "Hidden Ally · %s%s": "隐藏同伴 · %s%s",
    "Day": "昼", "Night": "夜",
    "Overworld: %s  ·  %02d:%02d %s": "大地图：%s  ·  %02d:%02d %s",
    "%s  ·  %02d:%02d %s  ·  Pos (%.0f, %.0f)": "%s  ·  %02d:%02d %s  ·  位置 (%.0f, %.0f)",
    "Pos (%.0f, %.0f)  ·  %d Active Squads  ·  %d/%d Unique Allies":
        "位置 (%.0f, %.0f)  ·  出击小队 %d  ·  固有同伴 %d/%d",
    "%d Active Squads  ·  %d Total Allies (%d Unique)":
        "出击小队 %d  ·  同伴共 %d（固有 %d）",
    "Rank %s (%u/%u)  ·  %s": "声望等级 %s（%u/%u）· %s",
    "1,750 Renown unlocks promotions": "声望1750解锁转职",
    "Promote: %u Renown to Rank B (unlocks +1 AP / +1 PP).":
        "转职：还差声望 %u 到等级B（解锁AP+1/PP+1）。",
    "Promote: %d allies ready at Fort (%u Honors available).":
        "转职：%d名同伴可在堡垒转职（持有勋章 %u）。",
    "Rapport: %d conversations ready on map - open Rapport tab.":
        "亲密度：地图上有 %d 组可对话 - 打开亲密度页。",
    "Rapport: None waiting - dine at taverns or battle in squads.":
        "亲密度：暂无可对话 - 在旅店用餐或同小队战斗。",
    "All 62 Unique Allies Recruited": "62名固有同伴已全部加入",
    "Liberation Army roster complete!": "义军同伴已集齐！",
    "Roster: %d/%d Unique Allies  ·  %d Items, %d Gear Pieces":
        "同伴：固有 %d/%d  ·  物品 %d，装备 %d",
    # squads
    "Unit %d - Empty (Max %d)": "小队 %d - 空（上限 %d）",
    "Assign allies in Unit Formations to analyze synergy.":
        "在小队编成中配置同伴后分析编成。",
    "Unit %d  ·  %d/%d Allies  ·  Avg Lv %d": "小队 %d  ·  同伴 %d/%d  ·  平均Lv %d",
    "Leader: %s (%s)  ·  Squad Rapport Links: %d": "队长：%s（%s）· 小队亲密度关联 %d",
    "Empty Front": "前排空位", "Empty Back": "后排空位",
    "Lv %u  ·  %uAP/%uPP  ·  Stam %u": "Lv %u  ·  %uAP/%uPP  ·  精力 %u",
    "Guide tips hidden - enable in Settings.": "指南提示已隐藏 - 在设置中开启。",
    "Tip: Put Armored, Scout, or Lord in front; casters & healers in back.":
        "提示：重装兵、斥候或领主放前排；法师与治疗放后排。",
    "Tip: Cavalry or Flying leaders grant much higher map mobility.":
        "提示：骑兵或飞行兵队长移动力更高。",
    "Tip: Pair allies in the same squad to build Rapport together.":
        "提示：同伴编入同一小队可提升亲密度。",
    "Warn: No frontline - move a tank or dodge unit to the front row.":
        "警告：无前排 - 把重装或高闪避角色移到前排。",
    "Warn: Fragile front - try Hoplite, Fighter, Thief, or Lord.":
        "警告：前排脆弱 - 试试重装步兵、斗士、盗贼或领主。",
    "OK: Solid frontline protection and evasion.": "良好：前排防护与闪避扎实。",
    "Warn: No healer - add Cleric, Soldier, Priestess, or First Aid.":
        "警告：无治疗 - 加入牧师、兵士、女祭司或急救技能。",
    "OK: Squad has healing and sustain support.": "良好：小队有治疗与续航支援。",
    "Warn: Weak vs Armor & Fliers - add Magic/Breaker or Archer.":
        "警告：弱重装与飞行 - 加入魔法/战士或射手。",
    "Warn: Weak vs Armored - pair Wizard, Witch, Warrior, or Viking.":
        "警告：弱重装兵 - 搭配法师、魔女、战士或维京。",
    "Warn: Weak vs Fliers/Scouts - add Hunter or Truestrike.":
        "警告：弱飞行兵/斥候 - 加入猎人或必中技能。",
    "OK: Balanced coverage vs armored and flying foes.":
        "良好：对重装与飞行敌人的应对均衡。",
    "Leader: Flying - ignores terrain. Watch out for archers.":
        "队长：飞行兵 - 无视地形。小心射手。",
    "Leader: Cavalry - 2x road speed, strong vs infantry.":
        "队长：骑兵 - 道路速度2倍，克步兵。",
    "Leader: Assist - supports nearby fights with ranged or healing.":
        "队长：援助 - 以远程或治疗支援附近战斗。",
    "Tip: Swap leader to Cavalry/Flier for speed or Archer for assists.":
        "提示：换骑兵/飞行兵队长赶路，换射手队长援助。",
    # battle
    "Stage Battle - Live Telemetry": "关卡战斗 - 实时信息",
    "Gauge %u%%": "勇气槽 %u%%",
    "%d Ally  vs  %d Enemy": "我方 %d  对  敌方 %d",
    "Units %d/%d (%d)": "小队 %d/%d（%d）",
    "%u / %u HP (%d%%)": "%u / %u HP（%d%%）",
    "0 STAM - REST!": "精力0 - 休息！",
    "Stam %d/%d": "精力 %d/%d", "Stam %u": "精力 %u",
    "Deployed": "已出击", "Deployed Unit %d": "已出击小队 %d",
    "Deploy squads from your Command Post": "从根据地让小队出击",
    "Overworld - Ready Squads Preview": "大地图 - 可出击小队预览",
    "Enter a stage": "进入关卡",
    "%d Squads Ready": "可出击小队 %d",
    "Squads %d/%d": "小队 %d/%d",
    "Unit": "小队",
    "%d/%d Allies  ·  Avg Lv %d": "同伴 %d/%d  ·  平均Lv %d",
    "Counters: Cavalry > Infantry  ·  Fliers > Cavalry  ·  Archers > Fliers  ·  Magic/Breakers > Armored":
        "克制：骑兵>步兵  ·  飞行兵>骑兵  ·  射手>飞行兵  ·  魔法/战士>重装兵",
    "Valor: Royal Order (2x EXP+Gold), Hastened Call, Rescue, Heal  ·  Forts restore +2 Stam":
        "勇气：皇家号令（经验值+金钱2倍）、快速呐喊、营救、疗愈  ·  堡垒恢复精力+2",
    "Live Stage Battle  ·  Valor %u/10": "关卡战斗  ·  勇气 %u/10",
    "Stage Battle  ·  Valor %u/10 (%u%%)  ·  Time %s  ·  %d Ally vs %d Enemy":
        "关卡战斗  ·  勇气 %u/10（%u%%）· 时间 %s  ·  我方 %d 对敌方 %d",
    "Gauge %u%%  ·  Time %s  ·  Units: %d Ally vs %d Enemy":
        "勇气槽 %u%%  ·  时间 %s  ·  小队：我方 %d 对敌方 %d",
    "%ud %02u:%02u": "%d天 %02u:%02u",
    "Resting: Recovers stamina on the field, but cannot guard if hit.":
        "休息中：在战场恢复精力，但受击时无法守卫。",
}
CPP_TR.update({
    # map
    "All": "全部", "Deliveries": "交纳物资", "Towns & Forts": "村镇与堡垒",
    "Quests": "任务", "Tasks & Loot": "任务与战利品", "Rapport": "亲密度",
    "Live Stage Battle  ·  %d Ally vs %d Enemy  ·  %d Bases  ·  %d Loot":
        "关卡战斗  ·  我方 %d 对敌方 %d  ·  据点 %d  ·  战利品 %d",
    "Crown = HQ · Castle = Garrison · Amber = Tower/Wall (%d) · Sparkle = Loot (%d)":
        "王冠=根据地 · 城堡=驻扎 · 琥珀色=瞭望台/城墙（%d）· 闪光=战利品（%d）",
    "%s  ·  %s  ·  %d Need Delivery  ·  %d Quests":
        "%s  ·  %s  ·  待交纳物资 %d  ·  任务 %d",
    "Amber Box = Town/City Needs Delivery (%d shown)  ·  Drag / Pinch":
        "琥珀色方框=待交纳物资的村镇（显示 %d）· 拖动/双指缩放",
    "Amber = Needs Delivery (%d)  ·  Blue = Town (%d)  ·  Grey = Fort (%d)":
        "琥珀色=待交纳物资（%d）· 蓝色=村镇（%d）· 灰色=堡垒（%d）",
    "Gold Star = Pinned Quest (%d)  ·  Violet ! = Active Quest (%d)":
        "金星=已固定任务（%d）· 紫色！=进行中任务（%d）",
    "Cyan = Cemetery/Tasks/Shrines/Bridges (%d)  ·  Sparkle = Treasure/Loot (%d)":
        "青色=墓地/任务/祭坛/桥梁（%d）· 闪光=宝藏/战利品（%d）",
    "Green Heart = Ready Rapport (%d)  ·  Gold Beacon = You":
        "绿心=可进行亲密度对话（%d）· 金色标记=当前位置",
    "Amber = Delivery (%d) · Blue/Grey = Town/Fort (%d) · Cyan = Tasks (%d) · Heart = Rapport (%d)":
        "琥珀色=交纳物资（%d）· 蓝/灰=村镇/堡垒（%d）· 青色=任务（%d）· 心形=亲密度（%d）",
    "HERE": "当前位置",
    "NE": "东北", "NW": "西北", "SE": "东南", "SW": "西南",
    "E": "东", "S": "南", "N": "北", "W": "西",
    # allies
    "Recruited: %d Total  ·  %d/%d Unique  ·  Promotable: %d":
        "已加入：共 %d  ·  固有 %d/%d  ·  可转职 %d",
    "Page %d/%d  ·  %d Left": "第 %d/%d 页  ·  还剩 %d",
    "Page %d/%d  ·  %d Allies": "第 %d/%d 页  ·  同伴 %d",
    " (Missable)": "（可能错过）", " (MISSABLE)": "（可能错过）",
    "MISSABLE": "可能错过", "Recruitable": "可加入",
    "Tap Spoilers in the header or Settings to reveal names & recruit steps. Tip: spare defeated foes and talk to named units with your leader.":
        "点顶部或设置中的防剧透显示名字与加入方法。提示：饶恕战败敌人，并让队长与有名角色对话。",
    "Promo": "已转职", "Can Promo": "可转职", "Unique": "固有",
    "Promoted.": "已转职。", "Promote at Renown B.": "声望等级B可转职。",
    "Ready to promote at Fort.": "可在堡垒转职。",
    "Merc (%s)": "佣兵（%s）",
    "No Allies Match Filter": "没有符合筛选的同伴",
    "Bench": "未编成", "Back": "后排", "Front": "前排",
    # rapport
    "Ready Convs: %d  ·  Active Bonds: %d  ·  Lv1: 100 / Lv2: 400 / Lv3: 900":
        "可对话：%d  ·  已建立亲密度：%d  ·  Lv1：100 / Lv2：400 / Lv3：900",
    "Page %d/%d  ·  %d Pairs": "第 %d/%d 页  ·  组合 %d",
    "None yet - fight together or share tavern meals.":
        "暂无 - 一起战斗或在旅店用餐。",
    "%s + %s  ·  Lv %u (%u pts)": "%s + %s  ·  Lv %u（%u点）",
    "Watch Conv %u (%s %dm)": "观看亲密度对话 %u（%s %dm）",
    "Watch Conv %u on Map": "在地图上观看亲密度对话 %u",
    "+%u pts · %s": "还差 %u点 · %s",
    "Max Rapport (Lv 3)": "亲密度已满（Lv 3）",
    "Squad + Tavern": "同小队+旅店", "Tavern / Gift": "旅店/礼物",
    "No Rapport yet - pair in a squad or dine at a tavern. Gear %u/4, Dew +%u.":
        "暂无亲密度 - 编入同一小队或在旅店用餐。装备 %u/4，露水 +%u。",
    "Next Rapport: Watch Conv %u with %s. Dew +%u, Gear %u/4. %s":
        "下一亲密度：与%s观看亲密度对话 %u。露水 +%u，装备 %u/4。%s",
    "Top Bond: %s (Lv %u, %u pts). Dew +%u, Gear %u/4. %s":
        "最高亲密度：%s（Lv %u，%u点）。露水 +%u，装备 %u/4。%s",
    "Fastest Rapport: Share tavern meals (+60..+120 pts for the whole squad), battle in the same squad (+10..+20), or gift at guarded towns.":
        "最快提升亲密度：在旅店用餐（全小队+60～+120点）、同小队战斗（+10～+20），或在已配置守卫的村镇赠送礼物。",
    "None": "无", "None yet - fight together or share tavern meals.":
        "暂无 - 一起战斗或在旅店用餐。",
    # quests
    "Active: %d  ·  Done: %d  ·  Region: %s": "进行中：%d  ·  已完成：%d  ·  地区：%s",
    "Pinned: %s (%s)  ·  Tap any active row to switch":
        "已固定：%s（%s）· 点任意进行中任务切换",
    "Pinned Quest: None  ·  Tap any active quest below to pin in-game":
        "已固定任务：无  ·  点下方进行中任务在游戏中固定",
    "Regional Progress": "各地区进度",
    "Region %d (Unvisited)": "地区 %d（未到访）",
    "Done %d/%d  ·  Active %d": "已完成 %d/%d  ·  进行中 %d",
    "Spoiler-Free Checklist": "防剧透清单",
    "Missables Checklist": "错过提醒清单",
    "Page %d/%d  ·  %d Quests": "第 %d/%d 页  ·  任务 %d",
    "Main": "主线", "Side": "支线", "World": "大地图", "Lib": "解放", "Map": "地图",
    "PINNED": "已固定", "PINNED · %s": "已固定 · %s", "New Region": "新地区",
    "Locked Region": "未解放的地区",
    "Quests: %d Active  ·  %d Done  ·  Pinned: %s":
        "任务：进行中 %d  ·  已完成 %d  ·  已固定：%s",
    "Quests: %d Active  ·  %d Completed  ·  No Pinned Quest":
        "任务：进行中 %d  ·  已完成 %d  ·  未固定任务",
    "1. Post-Battle Choices": "1. 战后选择",
    "Spare or accept named commanders": "饶恕或接受有名指挥官",
    "2. Station Town Guards": "2. 配置守卫",
    "Rebuild towns & assign passive guards": "复兴村镇并配置守卫",
    "3. Quarry Mining": "3. 采掘场",
    "Farm treasure maps, gold, and honors": "刷藏宝图、金钱与勋章",
    "4. Divine Shards": "4. 天之碎片",
    "Trade ground shards for rare gear": "用天之碎片换稀有装备",
    "5. Timed Stage Bonuses": "5. 关卡限时奖励",
    "Save green allies before boss falls": "在头目被击破前救下绿色同伴",
    "6. Renown Rank B": "6. 声望等级B",
    "1,750 Renown unlocks promotions": "声望1750解锁转职",
    "Spare both in %s for %s": "在%s饶恕两人，之后在%s加入",
    "Recruit %s, deliver Divine Shards": "让%s加入，交纳天之碎片",
    "%s duels %s, then accept": "%s与%s单挑，然后接受",
    "%s talks to %s, then %s": "%s与%s对话，然后%s",
    "%s talks to %s in battle": "%s在战斗中与%s对话",
    "%s -> %s, then %s -> %s": "%s -> %s，然后 %s -> %s",
    # guide
    "Economy, Honors & Renown Milestones": "金钱、勋章与声望里程碑",
    "Class Counter Matrix (2x Damage)": "职业克制表（2倍伤害）",
    "Tactics & Priority Programming": "策略与优先顺序设置",
    "Valor Skills, Stamina & Town Guards": "勇气技能、精力与配置守卫",
    "Gold: %s G  ·  Honors: %u  ·  Shards: %u  ·  Coliseum: %u":
        "金钱：%s G  ·  勋章：%u  ·  天之碎片：%u  ·  斗技场：%u",
    "Inventory: %d Consumable Stacks  ·  %d Weapons & Gear":
        "持有：消耗品种类 %d  ·  武具与装备 %d",
    "Renown: %u (Rank %s) - %s": "声望：%u（等级%s）- %s",
    "Squad Slots: 3rd = 30 Honors, 4th = 50, 5th = 200 at Rank A.":
        "小队栏位：第3支=勋章30，第4支=50，第5支=等级A时200。",
    "Promotion at Rank B: 25-50 Honors grants +1 base AP & +1 base PP.":
        "等级B转职：勋章25-50，基础AP+1、PP+1。",
    "Tip: Save 200 Honors before Rank A to unlock 5-unit squads right away.":
        "提示：等级A前留勋章200，立刻解锁5人小队。",
    "Cavalry: 2x vs Infantry  ·  Weak to Fliers (2x) and Soldiers.":
        "骑兵：对步兵2倍  ·  弱飞行兵（2倍）与兵士。",
    "Fliers: 2x vs Cavalry + 50% ground evade  ·  Weak to Archers (2x).":
        "飞行兵：对骑兵2倍+地面闪避50%  ·  弱射手（2倍）。",
    "Archers: 2x vs Fliers + Truestrike vs Scouts  ·  Weak to Armor.":
        "射手：对飞行兵2倍+对斥候必中  ·  弱重装兵。",
    "Magic / Breaker: Shreds Armored tanks  ·  Weak to Radiant & Scouts.":
        "魔法/战士：克重装兵  ·  弱圣洁骑士与斥候。",
    "Armored: Walls physical & archers  ·  Weak to Magic & Breakers.":
        "重装兵：挡物理与弓箭  ·  弱魔法与战士。",
    "Scouts: Evade slow hitters + steal PP  ·  Weak to Truestrike.":
        "斥候：闪避慢速攻击并夺取PP  ·  弱必中。",
    "1. Top-to-bottom: Units run the first matching tactic they can afford.":
        "1. 从上到下：小队执行第一个符合条件且消耗得起的策略。",
    "2. Focus fire: Target Lowest HP to eliminate enemy AP early.":
        "2. 集火：优先HP最低，尽早消减敌人AP。",
    "3. Counter rules: Set Flying for Archers, Armored for Mages.":
        "3. 克制规则：射手优先飞行兵，法师优先重装兵。",
    "4. PP priority: Place Cover, Evade, and Heal above luxury buffs.":
        "4. PP优先顺序：掩护、闪避、治疗放在增益之前。",
    "5. Initiative: Let Witch, Shaman, and Thief act before main hitters.":
        "5. 先制：让魔女、萨满、盗贼在主力输出前行动。",
    "6. Battle preview: Swap front/back slots to flip close losses to wins.":
        "6. 战斗预览：交换前后排位置，把惜败变胜利。",
    "Valor (0-10): Gained from kills & bases; spend on deploys & skills.":
        "勇气（0-10）：击破敌人与解放设施获得；用于出击与勇气技能。",
    "Top skills: Royal Order (2x EXP+Gold), Hastened Call, Rescue.":
        "推荐技能：皇家号令（经验值+金钱2倍）、快速呐喊、营救。",
    "Stamina: 0 Stamina cannot initiate. Garrison forts for +2/tick.":
        "精力：精力0无法主动战斗。在堡垒驻扎定期+2。",
    "Town Guards: Station any spare ally after rebuild for free mats.":
        "配置守卫：村镇复兴后配置空闲同伴，免费获得物资。",
    "Assists: Keep an Archer, Mage, or Cleric leader nearby for support.":
        "援助：让射手、法师或牧师队长在附近支援。",
    "1 Tavern Meal": "旅店料理1次",
})

DATA_TR = {
    "HEAL": "治疗", "TANK": "重装", "FLY": "飞行", "CAV": "骑兵",
    "ARCH": "射手", "SCOUT": "斥候", "MAG": "魔法", "LEAD": "队长",
    "BRKR": "战士", "ATK": "攻击",
    "Next D (120): 3-unit squads & forts": "下一等级D（120）：3人小队与堡垒",
    "Next C (450): 4-unit squads & mercs": "下一等级C（450）：4人小队与雇佣",
    "Next B (1,750): Promotions (+1 AP/+1 PP)": "下一等级B（1,750）：转职（AP+1/PP+1）",
    "Next A (3,000): 5-unit squad expansion": "下一等级A（3,000）：扩充至5人小队",
    "Next S (5,000): Max Renown & Arena": "下一等级S（5,000）：声望上限与斗技场",
    "Max Renown Rank S reached!": "声望等级已达上限S！",
}

# Companion-invented labels with no official in-game counterpart.
# Game nouns/terms use official CN text; these are descriptive UI labels.
NO_OFFICIAL = [
    "防剧透（官方文本无此词，Gabrie 定名）",
    "下屏助手 / Tactician Companion（companion 自有名称）",
    "下一步行动 / Commander Next Steps",
    "错过提醒 / Missables（官方只有“错过”动词）",
    "实时追踪 / live tracking、实时信息 / Live Telemetry",
    "编成建议 / Arrangement Advisor、协同（Synergy）按官方“小队编成”表述",
    "露水 / Dew（官方道具说明有“神奇露水”，无单独类名）",
    "剧透显示 / Spoilers pill、首页 / Home、上一页/下一页、按地区、筛选",
    "小地图 / Minimap（官方只有大地图/世界地图）",
    "勇气槽 / Gauge、关卡时间 / Stage Clock、位置/坐标",
]

def replace_literals(path, table):
    src = open(path, encoding="utf-8").read()
    orig = src
    hits = {}
    for en, zh in table.items():
        old = '"' + en.replace("\\", "\\\\").replace('"', '\\"') + '"'
        new = '"' + zh.replace("\\", "\\\\").replace('"', '\\"') + '"'
        n = src.count(old)
        if n:
            hits[en] = n
            src = src.replace(old, new)
    if src != orig:
        open(path, "w", encoding="utf-8").write(src)
    return hits

def main():
    check_only = "--check" in sys.argv
    # manifest
    m = json.load(open(MANIFEST, encoding="utf-8"))
    assert m["canvas"] == [1280, 960], m["canvas"]
    assert m["canvas_alt"] == {"w": 1240, "h": 1080, "when": "narrow"}, m["canvas_alt"]
    untranslated = []
    def walk(o, key=None):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("text", "label", "title") and isinstance(v, str) and v:
                    if v in MANIFEST_TR:
                        o[k] = MANIFEST_TR[v]
                    elif re.search(r"[A-Za-z]{2}", v):
                        untranslated.append((k, v))
                elif k == "choices" and isinstance(v, list):
                    o[k] = [MANIFEST_TR.get(c, c) for c in v]
                    for c in o[k]:
                        if re.search(r"[A-Za-z]{2}", c):
                            untranslated.append((k, c))
                else:
                    walk(v, k)
        elif isinstance(o, list):
            for v in o:
                walk(v, key)
    walk(m)
    print("manifest untranslated:", untranslated)
    if not check_only:
        # compact, same as delivered 1.0.1
        open(MANIFEST, "w", encoding="utf-8").write(
            json.dumps(m, ensure_ascii=False, separators=(",", ":")))
        p = json.load(open(PACKAGE, encoding="utf-8"))
        p["version"] = VERSION
        open(PACKAGE, "w", encoding="utf-8").write(json.dumps(p, indent=1) + "\n")
        hits = replace_literals(CPP, CPP_TR)
        print(f"cpp replaced {len(hits)}/{len(CPP_TR)} distinct, {sum(hits.values())} sites")
        missing = [k for k in CPP_TR if k not in hits]
        print("cpp dict entries not found (already translated?):", missing)
        hits2 = replace_literals(DATA_H, DATA_TR)
        print(f"data_h replaced {len(hits2)}/{len(DATA_TR)} distinct")
        print("data_h not found:", [k for k in DATA_TR if k not in hits2])
    # audit remaining visible-looking literals
    for path in (CPP, DATA_H):
        src = open(path, encoding="utf-8").read()
        lits = sorted(set(re.findall(r'"((?:[^"\\]|\\.)*)"', src)))
        print(f"== remaining literals with letters in {os.path.basename(path)}: {len(lits)}")
        for s in lits:
            if re.search(r"[A-Za-z]{3}", s):
                print("  ", repr(s))

if __name__ == "__main__":
    main()
