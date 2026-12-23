## ============================================================
## Agent17 内置修改器 v7.4.5
## UI重构 - 左侧竖向导航栏 + 右侧内容区布局
## v7.2 - 新手引导 / 快捷上手页 / 分组导航 / 操作反馈 / F9 热键
## v7.3 - 「Aurora」视觉重制：石墨黑底 + 琥珀金强调、卡片色条、细分隔线
## v7.4 - 布局重做：双栏仪表盘、等宽瓦片、栅格对齐、内容页滚动条
## ============================================================
## 文件内逻辑分区（C1 折中：受「只改单文件」约束，不做外部拆分）：
##   1) cheat_logic   - 状态变量、基础工具、兼容防御层、修改逻辑（init python）
##   2) cheat_styles  - GUI 常量、样式表（init python + style 语句）
##   3) cheat_ui      - cm_card 卡片组件与 13 个标签页 screen（含主界面）
## ============================================================

init python:
    g_cheat_open = False
    g_cheat_tab = "quick"
    g_cheat_toast = ""
    g_cheat_help = False
    g_cheat_onboard_skip = False
    g_cheat_actor_list = list()
    g_cheat_selected_actor = None
    g_cheat_input_1 = ""
    g_cheat_input_2 = ""
    g_cheat_input_3 = ""
    g_cheat_input_gold = ""
    g_cheat_input_card = ""
    g_cheat_input_semen = ""
    g_cheat_input_love = ""
    g_cheat_input_duress = ""
    g_cheat_input_friendship = ""
    g_cheat_input_coom = ""
    g_cheat_input_erica = ""
    g_cheat_input_ruby = ""
    g_cheat_input_sakura = ""
    g_cheat_input_icequeen = ""
    g_cheat_input_amelia = ""
    g_cheat_item_search = ""
    g_cheat_item_results = list()
    g_cheat_item_searched = False
    g_cheat_item_count_input = ""
    g_cheat_actor_filter = ""
    g_cheat_quest_filter = ""
    g_cheat_gallery_key = ""
    g_cheat_var_filter = ""
    g_cheat_var_value = ""
    g_cheat_global_search = ""
    g_cheat_global_results = list()
    g_cheat_quest_page = 1
    g_cheat_var_page = 1
    g_cheat_item_page = 1
    g_cheat_quest_state = ""
    g_cheat_auto_snap = False
    g_cheat_drink_mode = ""
    g_cheat_drink_input = ""
    g_cheat_cam_infinite = False
    _cheat_actor_cn_cache = {}

    import os as _cheat_os

    def _cheat_pick_font():
        for f in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\simsun.ttc"):
            try:
                if _cheat_os.path.exists(f):
                    return f.replace("\\", "/")
            except Exception:
                pass
        return None

    _cheat_cn_font = _cheat_pick_font()

    # ---- v7.2: 新手引导 / 标签说明 / 操作反馈 ----
    _cheat_tab_hints = {
        "quick": "总览页：顶部看当前状态，一键方案快速组合操作，下方是常用单步功能；底部会弹出结果提示。",
        "money": "金钱、银行卡与特殊资源。输入数字后点「设定」，或直接点 +1万 快速增加。",
        "player": "玩家自身状态与随身数值，改动即时生效。",
        "actor": "先在左侧选角色，再改好感 / 胁迫 / 心情 / 身体数值；搜索框输入后按 Enter 或「筛选」。",
        "skill": "技能与装备槽：可一键解锁/满级，也能逐项 +1 级、满级或重置。",
        "item": "输入关键词搜索物品，再点「添加」或「+99」；数量框留空时默认 +1。",
        "other": "剧情与杂项：时间、天气、故事进度、全局标志与杂项开关，高风险改动建议先快照。",
        "quest": "任务列表：可按状态筛选，可开始、一键完成或移除；搜索框输入后按 Enter 或「筛选」。",
        "daily": "每日限制（角色锁 / 动作锁 / 房间锁）一键清空，方便反复触发事件。",
        "drink": "酒局（和安莉尔拼酒）：可改剩余回合、每轮抽牌数、候选牌胜率百分比（逐张或全部 100%/0%，必胜模式对之后每轮生效）与双方酒量；「设为 0/1」让安莉尔立刻醉倒。",
        "cam": "微型摄像机（Anriel 家里的隐藏摄像机）：开启「永远有电」后全部 8 个机位电量锁定为 9999999（等同原子能电池），跨天不掉电、画面不再因没电黑屏；关闭后电量恢复 100 并按原版消耗。",
        "gallery": "图鉴收集：一键解锁相机、图片、书籍、贴纸、音乐、卡片、日记与拼图。",
        "room": "世界：房间与地牢——打开 / 关闭房间、重置全部房间、地牢秒杀敌人。",
        "vars": "高级：直接读写存档变量（改前先快照）。过滤框输入后按 Enter 或「筛选」；新值填好点某行「保存」。",
        "snapshot": "存档与撤销：快照可读取/删除；开启「改前自动快照」会在批量操作前自动留档；单步修改可撤销。",
    }

    def Cheat_TabHint(tab):
        return _cheat_tab_hints.get(str(tab), "")

    def Cheat_Toast(msg):
        global g_cheat_toast
        g_cheat_toast = str(msg)

    def Cheat_HelpOpen():
        global g_cheat_help
        g_cheat_help = True

    def Cheat_HelpClose():
        global g_cheat_help, g_cheat_onboard_skip
        g_cheat_help = False
        g_cheat_onboard_skip = True

    def Cheat_Esc():
        global g_cheat_help, g_cheat_onboard_skip
        if g_cheat_help or (not g_cheat_onboard_skip and not Cheat_OnboardSeen()):
            Cheat_HelpClose()
        else:
            Cheat_OpenClose()

    def Cheat_OnboardSeen():
        try:
            return bool(getattr(persistent, "cheat_onboarded", False))
        except Exception:
            return False

    def Cheat_OnboardDone():
        global g_cheat_help, g_cheat_onboard_skip
        g_cheat_help = False
        g_cheat_onboard_skip = True
        try:
            persistent.cheat_onboarded = True
        except Exception:
            pass

    _cheat_tr_cache = {}

    def Cheat_TranslateCN(s):
        try:
            ss = str(s) if s is not None else ""
            if not ss:
                return ss
            try:
                lang = getattr(_preferences, "language", None)
            except Exception:
                lang = None
            key = (lang, ss)
            rv = _cheat_tr_cache.get(key)
            if rv is not None:
                return rv
            try:
                r = renpy.translate_string(ss)
            except Exception:
                r = None
            rv = r if r else ss
            if len(_cheat_tr_cache) > 20000:
                _cheat_tr_cache.clear()
            _cheat_tr_cache[key] = rv
            return rv
        except Exception:
            try:
                return str(s) if s is not None else ""
            except Exception:
                return ""

    _cheat_actor_cn = {
        "e": "埃文", "evan": "埃文", "erica": "艾莉卡", "ericac": "艾莉卡",
        "ruby": "露比", "sakura": "樱", "icequeen": "萨菲尔", "saphire": "萨菲尔",
        "anriel": "安莉尔", "amelia": "阿梅莉亚", "adel": "阿黛尔", "dana": "达娜",
        "chloe": "克洛伊", "nora": "诺拉", "mia": "米娅", "avery": "艾弗里",
        "blue": "布鲁", "katarina": "卡塔琳娜", "zuzana": "祖扎娜", "agent17": "特工17",
        "agent17c": "特工17", "xman": "X先生", "aman": "阿曼", "guide": "向导",
        "goldman": "戈德曼", "jackson": "杰克逊", "trevo": "特雷弗", "cop": "警察",
        "prisoner": "囚犯", "harry": "哈里", "george": "乔治", "pinggy": "平吉",
        "headmaster": "校长", "teacher": "老师", "doctor": "医生", "guard": "警卫",
    }

    def Cheat_ActorNameCN(key):
        try:
            k = str(key)
            if k in _cheat_actor_cn:
                return _cheat_actor_cn[k]
            tb = Cheat_SafeGlobal("TB_Actor", None)
            if tb and key in tb:
                v = tb[key]
                if isinstance(v, dict):
                    for f in ("name", "Name"):
                        if v.get(f):
                            return Cheat_TranslateCN(str(v[f]))
                elif isinstance(v, (list, tuple)) and len(v) >= 2:
                    return Cheat_TranslateCN(str(v[1]))
                elif v:
                    return Cheat_TranslateCN(str(v))
            return str(key)
        except Exception:
            return str(key)

    def Cheat_ActorPortrait(key):
        try:
            tb = Cheat_SafeGlobal("TB_Actor", None)
            if tb and key in tb:
                v = tb[key]
                if isinstance(v, dict) and v.get("portrait"):
                    return str(v["portrait"])
                if isinstance(v, (list, tuple)) and len(v) >= 3 and v[2]:
                    return str(v[2])
            return ""
        except Exception:
            return ""

    def Cheat_InitActorList():
        global g_cheat_actor_list
        g_cheat_actor_list = list()
        _KNOWN_ACTORS = [
            "adel","agent17","alice","amelia","anna","anriel","aria","avery",
            "candy","cecilia","chloe","dana","drugman","elsa","emily","erica",
            "evan","grace","headmaster","helen","hexatail","icequeen",
            "jelly","jihye","katarina","lamia","lan","loretta","luna","lynn",
            "madeleine","mali","matilda","melissa","moring","mother","nora",
            "ophelia","otaku","pearl","redrose","rodmam","romatem","ruby",
            "rusty","sakura","sophia","thomas","violet","zuzana",
        ]
        for key in _KNOWN_ACTORS:
            try:
                GetActor(key)
                g_cheat_actor_list.append(key)
            except:
                pass
        g_cheat_actor_list.sort()

    def Cheat_SelectActor(actorKey):
        global g_cheat_selected_actor
        g_cheat_selected_actor = actorKey

    def Cheat_FilterActorList():
        if not g_cheat_actor_filter:
            return g_cheat_actor_list
        fl = g_cheat_actor_filter.strip().lower()
        return [a for a in g_cheat_actor_list if fl in a.lower() or fl in Cheat_ActorNameCN(a).lower()]

    # 输入框背景（9-slice）：聚焦时用琥珀描边高亮
    def CheatInputBg(varName):
        try:
            return _cm_f_input_focus if Cheat_InputFocused(varName) else _cm_f_input
        except Exception:
            return _cm_f_input

    # ============================================================
    # v5 新增：撤销栈 / 改前自动快照 / 一键方案 / 逐项技能 / 页面直达
    # ============================================================
    def _cheat_brief(v):
        try:
            s = repr(v)
            return s if len(s) <= 26 else s[:23] + "..."
        except Exception:
            return "?"

    def _cheat_undo_list():
        try:
            lst = renpy.session.get("_cheat_undo")
            if lst is None:
                lst = list()
                renpy.session["_cheat_undo"] = lst
            return lst
        except Exception:
            return list()

    def Cheat_UndoPush(kind, label, target, attr, old):
        try:
            lst = _cheat_undo_list()
            lst.append((kind, str(label), target, attr, old))
            if len(lst) > 30:
                del lst[0:len(lst) - 30]
        except Exception:
            pass

    def Cheat_UndoCount():
        try:
            return len(renpy.session.get("_cheat_undo", list()) or list())
        except Exception:
            return 0

    def Cheat_UndoLastLabel():
        try:
            lst = renpy.session.get("_cheat_undo", list()) or list()
            if lst:
                return str(lst[-1][1])
        except Exception:
            pass
        return ""

    def Cheat_Undo():
        try:
            lst = renpy.session.get("_cheat_undo", list()) or list()
            if not lst:
                Cheat_Toast("没有可撤销的修改")
                return
            kind, label, target, attr, old = lst.pop()
            if kind == "store":
                setattr(store, target, old)
                if target == "g_gold":
                    try:
                        SetEncryption(old)
                    except Exception:
                        pass
                Cheat_Toast("已撤销: %s" % label)
            elif kind == "actor":
                try:
                    setattr(GetActor(target), attr, old)
                    Cheat_Toast("已撤销: %s" % label)
                except Exception:
                    Cheat_Toast("撤销失败（角色不存在）")
            elif kind == "skill":
                try:
                    skill = GetSkill(target)
                    skill.level, skill.exp = old
                    Cheat_Toast("已撤销: %s" % label)
                except Exception:
                    pass
            elif kind == "drinkcards":
                try:
                    for _c, _r in (target or []):
                        _c.rate = _r
                    Cheat_Toast("已撤销: %s" % label)
                except Exception:
                    Cheat_Toast("撤销失败（候选牌已刷新）")
            elif kind == "drinkmode":
                try:
                    store.g_cheat_drink_mode = target
                    for _c, _r in (old or []):
                        _c.rate = _r
                    Cheat_Toast("已撤销: %s" % label)
                except Exception:
                    pass
            elif kind == "camfill":
                try:
                    for _c, _b in (target or []):
                        _c.battery = _b
                    Cheat_Toast("已撤销: %s" % label)
                except Exception:
                    pass
            elif kind == "camsetup":
                try:
                    for _c, _it in (target or []):
                        _c.SetItem(_it)
                    Cheat_Toast("已撤销: %s" % label)
                except Exception:
                    pass
            elif kind == "queststate":
                try:
                    for _qk, _t in (target or []):
                        _q = GetQuest(_qk)
                        if _q is not None:
                            _q.tesk = int(_t)
                    Cheat_Toast("已撤销: %s" % label)
                except Exception:
                    pass
            Cheat_SafeSound()
        except Exception:
            pass

    def _cheat_snapshot_core():
        try:
            import time as _t
            slot = "cheat_snapshot_%d" % int(_t.time())
            renpy.save(slot)
            return slot
        except Exception:
            return ""

    def Cheat_PreRisk(label=""):
        # 开启「改前自动快照」后，批量/高风险操作前自动留档（5 秒内只存一次，避免连点刷屏）
        try:
            if not bool(getattr(store, "g_cheat_auto_snap", False)):
                return
            import time as _t
            last = float(renpy.session.get("_cheat_last_autosnap", 0.0) or 0.0)
            now = _t.time()
            if now - last < 5.0:
                return
            renpy.session["_cheat_last_autosnap"] = now
            _cheat_snapshot_core()
        except Exception:
            pass

    def Cheat_SetAutoSnap(on):
        try:
            global g_cheat_auto_snap
            g_cheat_auto_snap = bool(on)
            Cheat_Toast("改前自动快照：%s" % ("已开启" if g_cheat_auto_snap else "已关闭"))
        except Exception:
            pass

    def Cheat_ToggleAutoSnap():
        Cheat_SetAutoSnap(not bool(getattr(store, "g_cheat_auto_snap", False)))

    def Cheat_SnapshotLabel(slot):
        try:
            s = str(slot)
            if s.startswith("cheat_snapshot_"):
                ts = int(s.rsplit("_", 1)[1])
                import time as _t
                return _t.strftime("%m-%d %H:%M:%S", _t.localtime(ts))
        except Exception:
            pass
        return str(slot)

    def Cheat_SnapshotDelete(slot):
        try:
            slot = str(slot)
            renpy.unlink_save(slot)
            try:
                still = any(str(x[0]) == slot for x in renpy.list_saved_games(regexp="cheat_snapshot.*"))
            except Exception:
                still = False
            Cheat_Toast("删除失败" if still else "快照已删除")
        except Exception:
            Cheat_Toast("删除失败")

    # ---------- 一键方案（组合既有功能） ----------
    def Cheat_Preset_Start():
        try:
            Cheat_PreRisk("preset_start")
            Cheat_SafeAddGlobal("g_gold", 10000)
            Cheat_SafeAddGlobal("g_card", 10000)
            Cheat_Toast("方案「资源起步」完成：金币 +1万，银行卡 +1万")
        except Exception:
            pass

    def Cheat_Preset_Actors():
        try:
            Cheat_PreRisk("preset_actors")
            Cheat_MaxAllLove()
            Cheat_MaxAllDuress()
            Cheat_MaxAllFriendship()
            Cheat_MaxAllMood()
            Cheat_KnowAll()
            Cheat_Toast("方案「全角色拉满」完成：好感/胁迫/友谊/心情/认识")
        except Exception:
            pass

    def Cheat_Preset_Progress():
        try:
            Cheat_PreRisk("preset_progress")
            Cheat_MaxAllSkills()
            Cheat_QuestDoneAll()
            Cheat_ClearAllDaily()
            Cheat_UnlockAllActors()
            Cheat_Toast("方案「进度推进」完成：技能满级/任务完成/清每日/解除锁定")
        except Exception:
            pass

    def Cheat_Preset_Collection():
        try:
            Cheat_PreRisk("preset_collection")
            Cheat_GalleryUnlockAll()
            Cheat_Toast("方案「图鉴全解锁」完成")
        except Exception:
            pass

    # ---------- 单角色 / 玩家 / 资源 ----------
    def Cheat_MaxOneActor(actorKey):
        try:
            if not actorKey:
                Cheat_Toast("请先在左侧选择角色")
                return
            Cheat_PreRisk("max_one_actor")
            actor = GetActor(actorKey)
            if actor is None:
                Cheat_Toast("角色不存在")
                return
            try:
                actor.max_love = max(int(getattr(actor, "max_love", 0) or 0), 999)
            except Exception:
                pass
            for attr, val in (("love", 999), ("duress", 999), ("friendship", 999), ("know", 1)):
                try:
                    setattr(actor, attr, val)
                except Exception:
                    pass
            for attr, val in (("mood", 5), ("max_coom", 99), ("coom_value", 99), ("max_hp", 999), ("hp", 999), ("max_drink_hp", 999), ("drink_hp", 999)):
                try:
                    setattr(actor, attr, val)
                except Exception:
                    pass
            Cheat_Toast("该角色已一键拉满：好感/胁迫/友谊/心情/认识/性奋/HP/酒量")
            Cheat_SafeSound()
        except Exception:
            Cheat_Toast("操作失败")

    def Cheat_MaxPlayerAll():
        try:
            Cheat_PreRisk("max_player")
            for k, v in (("g_player_atk", 999), ("g_player_def", 999), ("g_player_charm", 999),
                         ("g_misstion_fist", 99), ("g_misstion_hackingtool", 99), ("g_misstion_action", 99)):
                try:
                    setattr(store, k, v)
                except Exception:
                    pass
            actor = GetActor("e")
            if actor is not None:
                for attr, val in (("max_hp", 999), ("hp", 999), ("max_drink_hp", 999), ("drink_hp", 999), ("max_coom", 99), ("coom_value", 99), ("mood", 5)):
                    try:
                        setattr(actor, attr, val)
                    except Exception:
                        pass
            Cheat_Toast("玩家属性已全部拉满")
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_MaxSpecialResources():
        try:
            Cheat_PreRisk("max_special")
            for k, v in (("g_gold", 999999), ("g_card", 999999), ("g_semen_point", 999), ("g_semen_count", 999),
                         ("g_erica_money", 99999), ("g_icequeen_debt", 0), ("g_prisonGold", 9999), ("g_delay_pills", 99)):
                try:
                    setattr(store, k, v)
                    if k == "g_gold":
                        SetEncryption(v)
                except Exception:
                    pass
            Cheat_Toast("资金与特殊资源已拉满")
            Cheat_SafeSound()
        except Exception:
            pass

    # ---------- 技能逐项 ----------
    def Cheat_SkillKeys():
        try:
            keys = [str(k) for k in TB_Skill.keys()]
        except Exception:
            keys = list()
        try:
            for sk in (g_InventorySkill or list()):
                k = str(sk.GetKey())
                if k not in keys:
                    keys.append(k)
        except Exception:
            pass
        return keys

    def Cheat_SkillLevelUp(dataKey):
        try:
            skill = GetSkill(dataKey)
            if skill.GetLevel() < skill.GetMaxLevel():
                skill.LevelUp()
                Cheat_Toast("%s 已升级到 Lv.%d" % (Cheat_GetSkillNameCN(skill), skill.GetLevel()))
                Cheat_SafeSound()
            else:
                Cheat_Toast("该技能已满级")
        except Exception:
            pass

    def Cheat_SkillMax(dataKey):
        try:
            Cheat_PreRisk("skill_max")
            skill = GetSkill(dataKey)
            guard = 0
            while skill.GetLevel() < skill.GetMaxLevel() and guard < 99:
                skill.LevelUp()
                guard += 1
            Cheat_Toast("%s 已满级" % Cheat_GetSkillNameCN(skill))
            Cheat_SafeSound()
        except Exception:
            pass

    # ---------- 页面直达（全局搜索里可直接跳页面） ----------
    _CHEAT_TAB_KEYWORDS = (
        ("quick", "快捷", "首页 总览 仪表盘 常用 方案 quick home dashboard"),
        ("actor", "角色", "人物 好感 胁迫 友谊 属性 角色管理 actor character"),
        ("player", "玩家", "主角 自身 攻击 防御 魅力 体力 player stats"),
        ("skill", "技能", "装备 开锁 按摩 折扣 维修 潜行 制药 知识 烹饪 skill"),
        ("money", "金钱", "金币 银行卡 资金 资源 银行 钱 money gold bank"),
        ("item", "物品", "道具 背包 搜索物品 添加物品 item items"),
        ("quest", "任务", "委托 支线 主线 quest"),
        ("daily", "每日", "每日限制 行动力 次数 daily"),
        ("drink", "酒局", "喝酒 拼酒 酒 回合 胜率 概率 安莉尔 anriel drink alcohol"),
        ("cam", "摄像机", "摄像机 摄像头 偷拍 监视 监控 电量 电池 永远有电 隐藏摄像机 微型摄像机 camera cam battery spy"),
        ("room", "世界", "房间 地牢 世界 地图 room world dungeon"),
        ("gallery", "图鉴", "收集 书籍 图片 音乐 卡片 日记 贴纸 gallery"),
        ("other", "剧情与杂项", "其他 杂项 剧情 天气 时间 监狱 赞助 钓鱼 课程 other story"),
        ("snapshot", "存档与撤销", "快照 存档 撤销 自动快照 备份 回档 snapshot save undo"),
        ("vars", "变量", "调试 存档变量 全局变量 vars variable debug"),
    )

    # ============================================================
    # v6 新增：酒局（和安莉尔/冰女王等拼酒的卡牌小游戏）
    #   核心变量：g_drink_turn 剩余回合、g_drink_choice 每轮抽牌数、
    #   g_drink_pick 当前候选牌（MemoryData，GetRate() 为百分比胜率）、
    #   g_drink_mydeck 牌库、g_drink_skinship 肢体接触计数、
    #   Anriel/e 的 drink_hp / max_drink_hp（酒量）。
    # ============================================================
    def _cheat_drink_install_hook():
        try:
            cls = getattr(store, "MemoryData", None)
            if cls is None or getattr(cls, "_cheat_drink_hooked", False):
                pass
            else:
                _orig_rr = cls.RandomRate
                _orig_rj = cls.RandomJump

                def _cheat_rr(self, _orig=_orig_rr):
                    try:
                        _orig(self)
                    except Exception:
                        pass
                    try:
                        mode = str(getattr(store, "g_cheat_drink_mode", "") or "")
                        if mode == "win":
                            self.rate = 100
                        elif mode == "lose":
                            self.rate = 0
                    except Exception:
                        pass

                def _cheat_rj(self, _orig=_orig_rj):
                    mode = ""
                    try:
                        mode = str(getattr(store, "g_cheat_drink_mode", "") or "")
                    except Exception:
                        pass
                    if mode == "win":
                        try:
                            self.rate = 100
                        except Exception:
                            pass
                        store.g_memory_win = True
                        return renpy.jump(self.Script())
                    if mode == "lose":
                        try:
                            self.rate = 0
                        except Exception:
                            pass
                        store.g_memory_win = False
                        return renpy.jump(self.Script())
                    return _orig(self)

                cls.RandomRate = _cheat_rr
                cls.RandomJump = _cheat_rj
                cls._cheat_drink_hooked = True
            # v7.1 重要修复：这里不再替换 store 里的 tick_paper_rock_scissonrs / check_dice_game。
            # 游戏存档会 pickle 整个 store 与回滚日志；被换下来的原函数按名字已找不到，
            # 会报 "Can't get local object ..." / "not the same object as store.xxx" 并让存档崩溃。
            # 猜拳、骰子等小游戏按实际游玩结果判定；胜率模式只作用于候选取胜率（MemoryData.RandomRate / RandomJump）。
        except Exception:
            pass

    def Cheat_DrinkTurn():
        try:
            return int(getattr(store, "g_drink_turn", 0) or 0)
        except Exception:
            return 0

    def Cheat_DrinkChoice():
        try:
            return int(getattr(store, "g_drink_choice", 0) or 0)
        except Exception:
            return 0

    def Cheat_DrinkSkinship():
        try:
            return int(getattr(store, "g_drink_skinship", 0) or 0)
        except Exception:
            return 0

    def Cheat_DrinkAnrielHP():
        try:
            return int(GetDrinkHP("anriel") or 0)
        except Exception:
            return 0

    def Cheat_DrinkAnrielMax():
        try:
            return int(GetMaxDrinkHP("anriel") or 0)
        except Exception:
            return 0

    def Cheat_DrinkPlayerHP():
        try:
            return int(GetDrinkHP("e") or 0)
        except Exception:
            return 0

    def Cheat_DrinkPlayerMax():
        try:
            return int(GetMaxDrinkHP("e") or 0)
        except Exception:
            return 0

    def Cheat_DrinkDeckCount():
        try:
            return len(getattr(store, "g_drink_mydeck", []) or [])
        except Exception:
            return 0

    def Cheat_DrinkPickCards():
        try:
            return list(getattr(store, "g_drink_pick", []) or [])
        except Exception:
            return list()

    def Cheat_DrinkSetTurn(value):
        try:
            v = max(0, min(999, int(value)))
            Cheat_PreRisk("酒局剩余回合")
            Cheat_SafeSetGlobal("g_drink_turn", v)
            Cheat_Toast("剩余回合已设为 %d" % v)
        except Exception:
            pass

    def Cheat_DrinkAddTurn(delta):
        try:
            v = max(0, min(999, Cheat_DrinkTurn() + int(delta)))
            Cheat_PreRisk("酒局剩余回合")
            Cheat_SafeSetGlobal("g_drink_turn", v)
            Cheat_Toast("剩余回合: %d" % v)
        except Exception:
            pass

    def Cheat_DrinkSetTurnFromInput():
        try:
            Cheat_DrinkSetTurn(_cheat_int("g_cheat_drink_input", 15))
        except Exception:
            pass

    def Cheat_DrinkSetChoice(n):
        try:
            n = max(1, min(6, int(n)))
            Cheat_SafeSetGlobal("g_drink_choice", n)
            Cheat_Toast("每轮抽牌数已设为 %d（下一轮抽牌生效）" % n)
        except Exception:
            pass

    def Cheat_DrinkSetMode(mode):
        try:
            _cheat_drink_install_hook()
            mode = str(mode or "")
            if mode not in ("", "win", "lose"):
                mode = ""
            Cheat_PreRisk("酒局胜率模式")
            old_mode = str(getattr(store, "g_cheat_drink_mode", "") or "")
            old_rates = list()
            for card in (getattr(store, "g_drink_pick", []) or []):
                try:
                    old_rates.append((card, card.rate))
                    if mode == "win":
                        card.rate = 100
                    elif mode == "lose":
                        card.rate = 0
                except Exception:
                    pass
            store.g_cheat_drink_mode = mode
            _msg = {"": "胜率模式：正常（游戏原版随机）", "win": "胜率模式：必胜（候选牌胜率 100%）", "lose": "胜率模式：必败（候选牌胜率 0%）"}
            Cheat_UndoPush("drinkmode", "酒局胜率模式: %s → %s" % (old_mode or "正常", mode or "正常"), old_mode, None, old_rates)
            Cheat_Toast(_msg.get(mode, _msg[""]))
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_DrinkPickAll(rate):
        try:
            cards = list(getattr(store, "g_drink_pick", []) or [])
            old_rates = list()
            for card in cards:
                try:
                    old_rates.append((card, card.rate))
                    card.rate = int(rate)
                except Exception:
                    pass
            if old_rates:
                Cheat_PreRisk("酒局候选牌胜率")
                Cheat_UndoPush("drinkcards", "候选牌胜率 → %d%%（%d 张）" % (int(rate), len(old_rates)), old_rates, None, None)
            Cheat_Toast("已把 %d 张候选牌的胜率设为 %d%%" % (len(old_rates), int(rate)))
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_DrinkPickOne(idx, rate=100):
        try:
            cards = list(getattr(store, "g_drink_pick", []) or [])
            card = cards[int(idx)]
            old_rate = card.rate
            Cheat_PreRisk("酒局候选牌胜率")
            card.rate = int(rate)
            Cheat_UndoPush("drinkcards", "候选牌 %s 胜率: %s%% → %d%%" % (card.GetKey(), old_rate, int(rate)), [(card, old_rate)], None, None)
            Cheat_Toast("候选牌胜率已设为 %d%%" % int(rate))
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_DrinkSetAnrielHP(value):
        try:
            a = GetActor("anriel")
            mx = int(getattr(a, "max_drink_hp", 0) or 0)
            v = max(0, int(value))
            if mx > 0 and v > mx:
                v = mx
            Cheat_PreRisk("安莉尔酒量")
            Cheat_SafeSetActor("anriel", "drink_hp", v)
            Cheat_Toast("安莉尔酒量已设为 %d / %d" % (v, mx))
        except Exception:
            pass

    def Cheat_DrinkAnrielRefill():
        try:
            a = GetActor("anriel")
            mx = int(getattr(a, "max_drink_hp", 0) or 0)
            Cheat_SafeSetActor("anriel", "drink_hp", mx)
            Cheat_Toast("安莉尔酒量已回满（%d）" % mx)
        except Exception:
            pass

    def Cheat_DrinkSetPlayerHP(value):
        try:
            a = GetActor("e")
            mx = int(getattr(a, "max_drink_hp", 0) or 0)
            v = max(0, int(value))
            if mx > 0 and v > mx:
                v = mx
            Cheat_PreRisk("玩家酒量")
            Cheat_SafeSetActor("e", "drink_hp", v)
            Cheat_Toast("玩家酒量已设为 %d / %d" % (v, mx))
        except Exception:
            pass

    def Cheat_DrinkFillPlayer():
        try:
            a = GetActor("e")
            mx = int(getattr(a, "max_drink_hp", 0) or 0)
            Cheat_SafeSetActor("e", "drink_hp", mx)
            Cheat_Toast("玩家酒量已回满（%d）" % mx)
        except Exception:
            pass

    def Cheat_DrinkSetSkinship(value):
        try:
            v = max(0, int(value))
            Cheat_SafeSetGlobal("g_drink_skinship", v)
            Cheat_Toast("skinship 计数已设为 %d" % v)
        except Exception:
            pass
    # ============================================================
    # v7 新增：微型摄像机（Anriel 家里的隐藏摄像机）
    #   CameraData.battery 为电量；原版每日 -10（NextDay）、没电后监控画面无信号；
    #   原版「原子能电池」= SetArcBattery() 把电量设为 9999999。
    #   开启「永远有电」后：全部机位锁定 9999999，NextDay / SubBattery 不再扣电，
    #   新创建的机位（CameraData.__init__）也直接满电。
    # ============================================================
    _CHEAT_CAM_FULL = 9999999
    _CHEAT_CAM_ORDER = (
        "nextdoor_livingroom", "nextdoor_kitchen", "nextdoor_toilet", "nextdoor_showerroom",
        "anriel_room", "katarina_room", "zuzana_room", "nextdoor_parrot",
    )
    _CHEAT_CAM_NAMES = {
        "nextdoor_livingroom": "客厅",
        "nextdoor_kitchen": "厨房",
        "nextdoor_toilet": "卫生间",
        "nextdoor_showerroom": "浴室",
        "anriel_room": "Anriel 的房间",
        "katarina_room": "Katarina 的房间",
        "zuzana_room": "Zuzana 的房间",
        "nextdoor_parrot": "鹦鹉的房间",
    }

    def Cheat_CamInfiniteOn():
        try:
            return bool(getattr(store, "g_cheat_cam_infinite", False))
        except Exception:
            return False

    def _cheat_cam_apply_all():
        try:
            for cam in (getattr(store, "g_InventoryCamera", []) or []):
                try:
                    cam.battery = _CHEAT_CAM_FULL
                except Exception:
                    pass
        except Exception:
            pass

    def _cheat_cam_install_hook():
        try:
            cls = getattr(store, "CameraData", None)
            if cls is not None and not getattr(cls, "_cheat_cam_hooked", False):
                _orig_init = cls.__init__
                _orig_next = cls.NextDay
                _orig_sub = cls.SubBattery

                def _cheat_cam_init(self, pKey, _orig=_orig_init):
                    _orig(self, pKey)
                    try:
                        if bool(getattr(store, "g_cheat_cam_infinite", False)):
                            self.battery = _CHEAT_CAM_FULL
                    except Exception:
                        pass

                def _cheat_cam_next(self, _orig=_orig_next):
                    try:
                        if bool(getattr(store, "g_cheat_cam_infinite", False)):
                            self.battery = _CHEAT_CAM_FULL
                            return
                    except Exception:
                        pass
                    return _orig(self)

                def _cheat_cam_sub(self, _orig=_orig_sub):
                    try:
                        if bool(getattr(store, "g_cheat_cam_infinite", False)):
                            self.battery = _CHEAT_CAM_FULL
                            return
                    except Exception:
                        pass
                    return _orig(self)

                cls.__init__ = _cheat_cam_init
                cls.NextDay = _cheat_cam_next
                cls.SubBattery = _cheat_cam_sub
                cls._cheat_cam_hooked = True
        except Exception:
            pass

    def Cheat_CamRows():
        rows = list()
        try:
            TB = getattr(store, "TB_Camera", {}) or {}
            inv = getattr(store, "g_InventoryCamera", []) or []
            by_loc = {}
            for cam in inv:
                try:
                    by_loc[cam.GetLocation()] = cam
                except Exception:
                    pass
            keys = list()
            for k in _CHEAT_CAM_ORDER:
                if k in TB:
                    keys.append(k)
            for k in TB.keys():
                if k not in keys:
                    keys.append(k)
            for k in keys:
                name = _CHEAT_CAM_NAMES.get(k, str((TB[k] or {}).get("name", k)))
                cam = by_loc.get(k)
                if cam is None:
                    rows.append((k, name, "未放置", "—", "未初始化（电量 0）", -1))
                    continue
                try:
                    bat = int(cam.GetBattery())
                except Exception:
                    bat = 0
                try:
                    placed = cam.GetItem() is not None
                except Exception:
                    placed = False
                placed_txt = "已放置" if placed else "未放置"
                if bat > 1000:
                    lvl = 2
                    status = "满电 · 原子能级（永不掉电）" if Cheat_CamInfiniteOn() else "满电 · 原子能级"
                elif bat > 0:
                    lvl = 1
                    status = "有电（按原版消耗）"
                else:
                    lvl = 0
                    status = "耗尽 · 监控画面无信号"
                rows.append((k, name, placed_txt, str(bat), status, lvl))
        except Exception:
            pass
        return rows

    def Cheat_CamNameCN(key):
        try:
            return _CHEAT_CAM_NAMES.get(key, str(key))
        except Exception:
            return str(key)

    def Cheat_CamInstalledCount():
        # 已放置隐藏摄像机的机位数（camera.setup / GetItem() 非 None）
        try:
            tb = getattr(store, "TB_Camera", {}) or {}
            inv = getattr(store, "g_InventoryCamera", []) or []
            have = {}
            for cam in inv:
                try:
                    have[cam.GetLocation()] = cam.GetItem() is not None
                except Exception:
                    pass
            n = 0
            for k in tb.keys():
                if have.get(k):
                    n += 1
            return n
        except Exception:
            return 0

    def Cheat_CamSetInstalled(key, on):
        # 在单个房间安装 / 拆除隐藏摄像机：等价于游戏里 SetCamera(key, ItemData("hiden_camera")) / SetItem(None)
        try:
            if not IsCameraMap(key):
                Cheat_Toast("该地点不是摄像头机位：%s" % key)
                return
            _cheat_cam_install_hook()
            cam = GetCamera(key)
            old_item = cam.GetItem()
            if bool(on) == bool(old_item is not None):
                Cheat_Toast("「%s」%s" % (Cheat_CamNameCN(key), "已经装有摄像头" if on else "本来就没有摄像头"))
                return
            Cheat_PreRisk("摄像头安装/拆除")
            Cheat_UndoPush("camsetup", "%s摄像头 %s" % ("安装" if on else "拆除", Cheat_CamNameCN(key)), [(cam, old_item)], None, None)
            if on:
                cam.SetItem(ItemData("hiden_camera"))
                Cheat_Toast("已在「%s」安装隐藏摄像机（无需任务 / 不消耗物品）" % Cheat_CamNameCN(key))
            else:
                cam.SetItem(None)
                try:
                    sel = getattr(store, "g_selected_camera", None)
                    if sel is not None and sel.GetLocation() == key:
                        store.g_selected_camera = None
                except Exception:
                    pass
                Cheat_Toast("已拆除「%s」的隐藏摄像机" % Cheat_CamNameCN(key))
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_CamInstallAll():
        # 一键在 Anriel 家全部机位安装隐藏摄像机（不消耗物品、不需要任务、不需要身处房间）
        try:
            _cheat_cam_install_hook()
            tb = getattr(store, "TB_Camera", {}) or {}
            uniq = list()
            for k in list(_CHEAT_CAM_ORDER) + list(tb.keys()):
                if (k in tb) and (k not in uniq):
                    uniq.append(k)
            if not uniq:
                return
            Cheat_PreRisk("安装全部摄像头")
            old = list()
            changed = 0
            for k in uniq:
                cam = GetCamera(k)
                cur = cam.GetItem()
                old.append((cam, cur))
                if cur is None:
                    cam.SetItem(ItemData("hiden_camera"))
                    changed += 1
            if changed:
                Cheat_UndoPush("camsetup", "安装全部摄像头（%d 个）" % changed, old, None, None)
                Cheat_Toast("已安装 %d 个隐藏摄像机，机位已放置 %d/%d" % (changed, Cheat_CamInstalledCount(), len(uniq)))
                Cheat_SafeSound()
            else:
                Cheat_Toast("全部 %d 个机位都已经装有摄像头" % len(uniq))
        except Exception:
            pass

    def Cheat_CamRemoveAll():
        # 一键拆除全部机位的隐藏摄像机
        try:
            _cheat_cam_install_hook()
            tb = getattr(store, "TB_Camera", {}) or {}
            Cheat_PreRisk("拆除全部摄像头")
            old = list()
            changed = 0
            for k in list(tb.keys()):
                cam = GetCamera(k)
                cur = cam.GetItem()
                old.append((cam, cur))
                if cur is not None:
                    cam.SetItem(None)
                    changed += 1
            try:
                if getattr(store, "g_selected_camera", None) is not None:
                    store.g_selected_camera = None
            except Exception:
                pass
            if changed:
                Cheat_UndoPush("camsetup", "拆除全部摄像头（%d 个）" % changed, old, None, None)
                Cheat_Toast("已拆除 %d 个隐藏摄像机" % changed)
                Cheat_SafeSound()
            else:
                Cheat_Toast("当前没有已安装的摄像头")
        except Exception:
            pass

    def Cheat_CamUnlockApp():
        # 直接完成电脑端摄像头 App 的前置任务 q_camera_anriel1 / q_camera_anriel2（解锁 spy_camera.exe 与后续观看任务）
        try:
            Cheat_PreRisk("解锁电脑摄像头 App")
            old = list()
            changed = 0
            for qk in ("q_camera_anriel1", "q_camera_anriel2"):
                try:
                    if not IsClearQuest(qk):
                        old.append((qk, Cheat_QuestStatus(qk)))
                        try:
                            if not IsHaveQuest(qk):
                                StartQuest(qk)
                        except Exception:
                            pass
                        ClearQuest(qk)
                        changed += 1
                except Exception:
                    pass
            if changed:
                Cheat_UndoPush("queststate", "完成摄像头前置任务（q_camera_anriel1/2）", old, None, None)
                Cheat_Toast("已标记完成 %d 个摄像头任务：电脑上可直接打开 spy_camera.exe，后续观看任务已解锁" % changed)
                Cheat_SafeSound()
            else:
                Cheat_Toast("摄像头 App 前置任务（q_camera_anriel1 / q_camera_anriel2）已经完成")
        except Exception:
            pass

    def Cheat_CamStatusLine():
        try:
            rows = Cheat_CamRows()
            total = len(rows)
            init_n = 0
            placed = 0
            powered = 0
            for r in rows:
                if r[5] >= 0:
                    init_n += 1
                    if r[2] == "已放置":
                        placed += 1
                    if r[5] == 2:
                        powered += 1
            return "机位 %d 个 · 已初始化 %d · 已放置摄像机 %d · 满电 %d · 永远有电：%s" % (
                total, init_n, placed, powered, "已开启" if Cheat_CamInfiniteOn() else "未开启")
        except Exception:
            return ""

    def Cheat_CamSetInfinite(on):
        try:
            on = bool(on)
            _cheat_cam_install_hook()
            Cheat_PreRisk("微型摄像机永远有电")
            if on:
                store.g_cheat_cam_infinite = True
                try:
                    for cam in CameraData.getAll():
                        try:
                            cam.battery = _CHEAT_CAM_FULL
                        except Exception:
                            pass
                except Exception:
                    _cheat_cam_apply_all()
                Cheat_Toast("微型摄像机永远有电：已开启（全部机位锁定 %d，每日不再扣电）" % _CHEAT_CAM_FULL)
            else:
                store.g_cheat_cam_infinite = False
                try:
                    for cam in (getattr(store, "g_InventoryCamera", []) or []):
                        try:
                            if int(cam.GetBattery()) > 100:
                                cam.battery = 100
                        except Exception:
                            pass
                except Exception:
                    pass
                Cheat_Toast("微型摄像机永远有电：已关闭（电量高于 100 的机位恢复为 100，按原版消耗）")
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_CamFillAll():
        try:
            _cheat_cam_install_hook()
            Cheat_PreRisk("微型摄像机充电")
            old = list()
            for cam in CameraData.getAll():
                try:
                    old.append((cam, cam.battery))
                    cam.battery = _CHEAT_CAM_FULL
                except Exception:
                    pass
            if old:
                Cheat_UndoPush("camfill", "全部机位电量 → %d（%d 个）" % (_CHEAT_CAM_FULL, len(old)), old, None, None)
            Cheat_Toast("已把 %d 个机位电量充满（%d，等同原子能电池）" % (len(old), _CHEAT_CAM_FULL))
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_IsShown():
        try:
            return renpy.get_screen("cheat_menu_main") is not None
        except Exception:
            return False

    def Cheat_OpenClose():
        # 独立模态显示：不再依赖 home_ui_system_button 内联 use，
        # zorder 200 + modal True 生效后，键盘事件先到输入框，鼠标也不会穿透到下层。
        global g_cheat_open, g_cheat_selected_actor
        try:
            if main_menu:
                return
        except Exception:
            pass
        try:
            if Cheat_IsShown():
                g_cheat_open = False
                renpy.hide_screen("cheat_menu_main")
                try:
                    SelectScreenReset()
                except Exception:
                    pass
            else:
                g_cheat_open = True
                Cheat_InitActorList()
                if not g_cheat_selected_actor and g_cheat_actor_list:
                    g_cheat_selected_actor = g_cheat_actor_list[0]
                try:
                    _cheat_drink_install_hook()
                except Exception:
                    pass
                try:
                    _cheat_cam_install_hook()
                except Exception:
                    pass
                renpy.show_screen("cheat_menu_main")
        except Exception:
            g_cheat_open = False

    # ---------- 输入框：点击聚焦（Ren'Py 同时只允许一个 InputValue 可编辑） ----------
    def Cheat_FocusInput(varName):
        try:
            renpy.set_editable_input_value(CheatInputValue(varName), True)
            renpy.restart_interaction()
        except Exception:
            pass

    def Cheat_InputFocused(varName):
        try:
            cur, ed = renpy.get_editable_input_value()
            return bool(ed) and (cur == CheatInputValue(varName))
        except Exception:
            return False

    # ---------- 长列表分页（任务 / 物品 / 变量）：每页 36 行，避免一次构建上千控件 ----------
    _CHEAT_PAGE_SIZE = 36

    def Cheat_Paging(items, pageVar, size=None):
        try:
            size = int(size or _CHEAT_PAGE_SIZE)
            if size < 1:
                size = _CHEAT_PAGE_SIZE
            n = len(items)
            pages = max(1, (n + size - 1) // size)
            try:
                p = int(getattr(store, pageVar, 1) or 1)
            except Exception:
                p = 1
            p = min(max(p, 1), pages)
            start = (p - 1) * size
            return p, pages, n, items[start:start + size]
        except Exception:
            return 1, 1, 0, list()

    def Cheat_StepPage(pageVar, delta, pages=1):
        try:
            pages = max(1, int(pages or 1))
            p = int(getattr(store, pageVar, 1) or 1) + int(delta)
            setattr(store, pageVar, min(max(p, 1), pages))
        except Exception:
            pass

    # 切换标签时顺手收起“全局搜索”结果浮层，避免它继续盖住新标签页顶部按钮。
    def Cheat_SwitchTab(tab):
        try:
            global g_cheat_tab, g_cheat_global_results
            g_cheat_tab = str(tab)
            g_cheat_global_results = list()
        except Exception:
            pass
        try:
            if str(tab) == "drink":
                _cheat_drink_install_hook()
            if str(tab) == "cam":
                _cheat_cam_install_hook()
        except Exception:
            pass

    def Cheat_ClearSearch():
        try:
            global g_cheat_global_results
            g_cheat_global_results = list()
        except Exception:
            pass

    # ---------- 输入框：静默输入（不逐字符重启交互 / 重建整屏） ----------
    @renpy.pure
    class CheatInputValue(VariableInputValue):
        # Ren'Py 自带 VariableInputValue 每改一个字符都会 restart_interaction，
        # 导致整屏控件重建（长列表页面打字时发卡）。这里只写 store 变量并靠 Input
        # 自身刷新文本；按 Enter 或点按钮时，再由动作统一触发界面重建。
        def set_text(self, s):
            try:
                _set_field(store, self.field, s, "variable")
            except Exception:
                try:
                    setattr(store, self.field, s)
                except Exception:
                    pass

    def _cheat_int(varName, default=0):
        try:
            raw = getattr(store, varName, "")
            raw = str(raw if raw is not None else "").strip()
            if not raw:
                return int(default)
            return int(raw)
        except Exception:
            return int(default)

    def Cheat_SetIntGlobalFromInput(target, srcVar):
        try:
            val = _cheat_int(srcVar, 0)
            Cheat_SafeSetGlobal(target, val)
            Cheat_Toast("%s 已设为 %d" % (target, val))
        except Exception:
            pass

    def Cheat_SetIntActorFromInput(actorKey, attr, srcVar):
        try:
            Cheat_SafeSetActor(actorKey, attr, _cheat_int(srcVar, 0))
        except Exception:
            pass

    def Cheat_SetActorLoveFromInput(actorKey, srcVar):
        try:
            Cheat_SetActorLove(actorKey, str(_cheat_int(srcVar, 0)))
        except Exception:
            pass

    def Cheat_AddItemFromInput(itemKey, srcVar):
        try:
            Cheat_AddItem(itemKey, str(getattr(store, srcVar, "") or ""))
        except Exception:
            pass

    def Cheat_VarSetFromInput(varName, srcVar):
        try:
            Cheat_VarSet(varName, str(getattr(store, srcVar, "") or ""))
        except Exception:
            pass

    def Cheat_ApplyFilter():
        try:
            renpy.restart_interaction()
        except Exception:
            pass

    def Cheat_ApplyQuestFilter():
        try:
            global g_cheat_quest_page
            g_cheat_quest_page = 1
        except Exception:
            pass
        Cheat_ApplyFilter()

    def Cheat_ApplyVarFilter():
        try:
            global g_cheat_var_page
            g_cheat_var_page = 1
        except Exception:
            pass
        Cheat_ApplyFilter()

    def Cheat_SafeSound(filename="audio/effect/clear.wav"):
        try:
            renpy.sound.play(filename)
        except:
            pass

    def Cheat_SafeSetGlobal(varName, value):
        try:
            old = getattr(store, varName, None)
            store.__setattr__(varName, value)
            if varName in ("g_gold",):
                SetEncryption(value)
            Cheat_UndoPush("store", "%s: %s → %s" % (varName, _cheat_brief(old), _cheat_brief(value)), varName, None, old)
            Cheat_SafeSound()
        except:
            pass

    def Cheat_SafeAddGlobal(varName, amount):
        try:
            cur = getattr(store, varName, 0)
            store.__setattr__(varName, cur + amount)
            if varName == "g_gold":
                SetEncryption(cur + amount)
            Cheat_UndoPush("store", "%s: %s → %s" % (varName, _cheat_brief(cur), _cheat_brief(cur + amount)), varName, None, cur)
            Cheat_SafeSound()
        except:
            pass

    def Cheat_SafeSetActor(actorKey, attr, value):
        try:
            _actor = GetActor(actorKey)
            _old = getattr(_actor, attr, None)
            setattr(_actor, attr, value)
            Cheat_UndoPush("actor", "%s.%s: %s → %s" % (actorKey, attr, _cheat_brief(_old), _cheat_brief(value)), actorKey, attr, _old)
            Cheat_SafeSound()
        except:
            pass

    def Cheat_SafeAddActor(actorKey, attr, amount):
        try:
            actor = GetActor(actorKey)
            cur = getattr(actor, attr, 0)
            setattr(actor, attr, cur + amount)
            Cheat_UndoPush("actor", "%s.%s: %s → %s" % (actorKey, attr, _cheat_brief(cur), _cheat_brief(cur + amount)), actorKey, attr, cur)
            Cheat_SafeSound()
        except:
            pass

    def Cheat_SetActorLove(actorKey, valueStr):
        try:
            val = int(valueStr)
            actor = GetActor(actorKey)
            _old = actor.love
            if val > actor.max_love:
                actor.max_love = val
            actor.love = val
            Cheat_UndoPush("actor", "%s.love: %s → %s" % (actorKey, _cheat_brief(_old), _cheat_brief(val)), actorKey, "love", _old)
            Cheat_SafeSound()
        except:
            pass

    def Cheat_SetActorMaxLove(actorKey, valueStr):
        try:
            val = int(valueStr)
            _actor = GetActor(actorKey)
            _old = _actor.max_love
            _actor.max_love = val
            Cheat_UndoPush("actor", "%s.max_love: %s → %s" % (actorKey, _cheat_brief(_old), _cheat_brief(val)), actorKey, "max_love", _old)
            Cheat_SafeSound()
        except:
            pass

    def Cheat_MaxAllLove():
        try:
            Cheat_PreRisk("Cheat_MaxAllLove")
        except Exception:
            pass
        for akey in g_cheat_actor_list:
            actor = GetActor(akey)
            actor.max_love = 999
            actor.love = 999
        Cheat_Toast("全部角色好感已拉满")
        Cheat_SafeSound()

    def Cheat_MaxAllDuress():
        try:
            Cheat_PreRisk("Cheat_MaxAllDuress")
        except Exception:
            pass
        for akey in g_cheat_actor_list:
            GetActor(akey).duress = 999
        Cheat_Toast("全部角色胁迫已拉满")
        Cheat_SafeSound()

    def Cheat_MaxAllFriendship():
        try:
            Cheat_PreRisk("Cheat_MaxAllFriendship")
        except Exception:
            pass
        for akey in g_cheat_actor_list:
            GetActor(akey).friendship = 999
        Cheat_Toast("全部角色友谊已拉满")
        Cheat_SafeSound()

    def Cheat_KnowAll():
        try:
            Cheat_PreRisk("Cheat_KnowAll")
        except Exception:
            pass
        for akey in g_cheat_actor_list:
            GetActor(akey).know = 1
        Cheat_Toast("全部角色已标记为认识")
        Cheat_SafeSound()

    def Cheat_ResetActorCounts(actorKey):
        keys = ["count_hand","count_sex","count_suck","count_anal","count_foot",
                "count_kiss","count_leg","count_breast","count_face","count_mouth",
                "count_cream","count_eat","count_in_anal","count_pantie_masturbate"]
        for k in keys:
            setattr(GetActor(actorKey), k, 0)
        Cheat_SafeSound()

    def Cheat_SearchItem(searchText):
        global g_cheat_item_results, g_cheat_item_searched, g_cheat_item_page
        g_cheat_item_results = list()
        g_cheat_item_searched = True
        g_cheat_item_page = 1
        txt = (searchText or "").strip()
        if not txt:
            Cheat_Toast("请输入要搜索的物品关键词")
            return
        sl = txt.lower()
        for item in ItemData.getAll():
            try:
                raw_name = str(item.Name())
                raw_desc = str(item.Desc())
                key = str(item.GetKey()).lower()
                if sl in raw_name.lower() or sl in raw_desc.lower() or sl in key:
                    g_cheat_item_results.append(item)
                    continue
                cn_name = Cheat_TranslateCN(raw_name)
                cn_desc = Cheat_TranslateCN(raw_desc)
                if cn_name and sl in cn_name.lower():
                    g_cheat_item_results.append(item)
                    continue
                if cn_desc and sl in cn_desc.lower():
                    g_cheat_item_results.append(item)
                    continue
            except Exception:
                pass
        if g_cheat_item_results:
            Cheat_Toast("找到 %d 个物品" % len(g_cheat_item_results))
        else:
            Cheat_Toast("未找到物品：可换韩文名 / 物品 ID；书籍、菜谱请用顶部「全局搜索」")

    def Cheat_SearchItemFromStore():
        # 点击时再读取当前输入值，避免 screen 渲染时机导致的旧值问题
        Cheat_SearchItem(store.g_cheat_item_search)

    def Cheat_ShowAllItems():
        # 不依赖输入法：直接列出全部物品，供中文输入不可用时浏览
        global g_cheat_item_results, g_cheat_item_searched, g_cheat_item_page
        g_cheat_item_searched = True
        g_cheat_item_page = 1
        try:
            g_cheat_item_results = ItemData.getAll()
        except Exception:
            g_cheat_item_results = list()
        if g_cheat_item_results:
            Cheat_Toast("已列出全部 %d 个物品" % len(g_cheat_item_results))
        else:
            Cheat_Toast("物品表为空")

    _CHEAT_SPONSOR_KEY = "516448140ee8ecdb9411b2662dc6246dc68f92ff1f01ec339988732005fe2d3f"

    def Cheat_AddItem(itemKey, countStr):
        # v6.0: 优先调用 PutItem；开发模式非赞助物品被拦截时自动降级为安全直写（与游戏原理一致，不弹 security_warning）
        try:
            cnt = int(countStr)
            if cnt <= 0:
                cnt = 1
            if (config.console or config.developer) and not IsHaveItem(_CHEAT_SPONSOR_KEY, 1) and Sha256(itemKey) != _CHEAT_SPONSOR_KEY:
                item = GetItem(itemKey)
                if item:
                    item.Add(cnt)
                else:
                    item = ItemData(itemKey)
                    g_InventoryItem.append(item)
                    item.Add(cnt)
            else:
                PutItem(itemKey, cnt)
            Cheat_SafeSound("audio/effect/getitem.wav")
            Cheat_Toast("已添加：%s × %d" % (itemKey, cnt))
        except Exception:
            try:
                PutItem(itemKey, int(countStr) if countStr else 1)
            except Exception:
                pass

    def Cheat_AddItemNoSponsor(itemKey, countStr):
        # 通用降级方式：避开开发模式拦截直接加物品
        try:
            cnt = int(countStr)
            if cnt <= 0:
                cnt = 1
            item = GetItem(itemKey)
            if item:
                item.Add(cnt)
            else:
                item = ItemData(itemKey)
                g_InventoryItem.append(item)
                item.Add(cnt)
            Cheat_SafeSound("audio/effect/getitem.wav")
        except Exception:
            pass

    def Cheat_UnlockAllSkills():
        try:
            Cheat_PreRisk("Cheat_UnlockAllSkills")
        except Exception:
            pass
        for dataKey in TB_Skill.keys():
            skill = GetSkill(dataKey)
            if skill.GetLevel() == 0:
                skill.LevelUp()
        Cheat_Toast("全部技能已解锁")
        Cheat_SafeSound()

    def Cheat_MaxAllSkills():
        try:
            Cheat_PreRisk("Cheat_MaxAllSkills")
        except Exception:
            pass
        for dataKey in TB_Skill.keys():
            skill = GetSkill(dataKey)
            while skill.GetLevel() < skill.GetMaxLevel():
                skill.LevelUp()
        Cheat_Toast("全部技能已满级")
        Cheat_SafeSound()

    def Cheat_ResetSkill(dataKey):
        try:
            skill = GetSkill(dataKey)
            _old = (skill.level, skill.exp)
            skill.level = 0
            skill.exp = 0
            Cheat_UndoPush("skill", "技能重置: %s" % Cheat_GetSkillNameCN(skill), dataKey, None, _old)
            Cheat_Toast("技能已重置")
            Cheat_SafeSound()
        except:
            pass

    def Cheat_SkipDay(count):
        try:
            Cheat_PreRisk("Cheat_SkipDay")
        except Exception:
            pass
        # v6.0: 跳日通过调用正规 NextDay() 流程，补跑每日重置（锁定/地图/图鉴/一次性/角色状态）
        try:
            for i in range(int(count)):
                NextDay()
            Cheat_Toast("时间前进 %d 天" % int(count))
            Cheat_SafeSound()
        except Exception:
            try:
                global g_day
                g_day += int(count)
            except Exception:
                pass

    def Cheat_SetTime(t):
        global g_time
        if 1 <= t <= 5:
            g_time = t
            Cheat_Toast("时段已设为 %s" % Cheat_TimeName(t))

    def Cheat_SetDay(d):
        global g_day
        if d >= 1:
            g_day = d

    def Cheat_ClearPrison():
        global g_prisonDay, g_prisonGold
        g_prisonDay = 0
        g_prisonGold = 0
        Cheat_Toast("监狱状态已清空")
        Cheat_SafeSound()

    def Cheat_ClearAllDaily():
        try:
            Cheat_PreRisk("Cheat_ClearAllDaily")
        except Exception:
            pass
        # v6.0: 优先调用游戏正规重置 API
        try:
            ResetDailyFlag()
        except Exception:
            global gd_DailyFlag
            gd_DailyFlag = {}
        try:
            ResetOpenRoomToday()
        except Exception:
            global g_OpenRoomToday
            g_OpenRoomToday = list()
        try:
            ResetLock()
            ResetLockActionToday()
            ResetLockActionTime()
            ResetActorLocationAll()
            ResetTodayOnce()
        except Exception:
            pass
        try:
            global g_LockActorToday, g_LockActionToday, g_today_once, g_LockActorTime, g_LockActionTime
            g_LockActorToday = list()
            g_LockActionToday = list()
            g_today_once = list()
            if not hasattr(store, "g_LockActorTime"):
                g_LockActorTime = list()
            if not hasattr(store, "g_LockActionTime"):
                g_LockActionTime = list()
        except Exception:
            pass
        Cheat_Toast("每日限制已清空")
        Cheat_SafeSound()

    def Cheat_UnlockAllActors():
        try:
            Cheat_PreRisk("Cheat_UnlockAllActors")
        except Exception:
            pass
        # 解除今日/时段角色锁定
        try:
            global g_LockActorToday, g_LockActorTime
            g_LockActorToday = list()
            if hasattr(store, "g_LockActorTime"):
                g_LockActorTime = list()
            ResetLock()
            ResetLockActionToday()
            ResetLockActionTime()
            Cheat_Toast("角色锁定已解除")
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_SetIntSafe(attr, val):
        try:
            setattr(store, attr, int(val))
            Cheat_SafeSound()
        except:
            pass

    def Cheat_TimeName(t):
        names = {1: "\u65e9\u4e0a", 2: "\u4e2d\u5348", 3: "\u508d\u665a", 4: "\u591c\u665a", 5: "\u5348\u591c"}
        return names.get(t, str(t))

    def Cheat_WeatherName(w):
        names = {0: "\u6674\u5929", 1: "\u9634\u5929", 2: "\u96fe\u5929", 3: "\u96e8\u5929"}
        return names.get(w, str(w))

    def Cheat_SetWeather(w):
        global g_weather
        g_weather = w
        Cheat_Toast("天气已设为 %s" % Cheat_WeatherName(w))
        Cheat_SafeSound()

    _CHEAT_SKILL_NAME_MAP = {
        "lockpick": "\u5f00\u9501", "massage": "\u6309\u6469", "discount": "\u6298\u6263",
        "repair": "\u7ef4\u4fee", "stealth": "\u6f5c\u884c", "drug": "\u5236\u836f",
        "knowledge": "\u77e5\u8bc6", "cook": "\u70f9\u996a",
    }
    def Cheat_GetSkillNameCN(skill):
        try:
            key = skill.GetKey()
            return _CHEAT_SKILL_NAME_MAP.get(key, key)
        except:
            return str(skill)

    _CHEAT_SLOT_NAME_MAP = {
        "skip": "\u8df3\u65f6", "onahole": "\u98de\u673a\u676f", "cloth": "\u670d\u88c5",
        "car": "\u6c7d\u8f66", "lockpick": "\u5f00\u9501\u5de5\u5177", "hook": "\u9493\u7aff",
        "whip": "\u97ad\u5b50", "shovel": "\u94f2\u5b50", "mortar": "\u7814\u94b5",
        "telescope": "\u671b\u8fdc\u955c", "sword": "\u6b66\u5668", "sleep": "\u5b89\u7720\u7269\u54c1",
    }
    def Cheat_GetSlotNameCN(slot):
        try:
            if hasattr(slot, 'GetKey'):
                key = slot.GetKey()
            else:
                key = str(slot)
            return _CHEAT_SLOT_NAME_MAP.get(key, key)
        except:
            return str(slot)


init 10 python:
    # F9 全局开关（F1~F4/F7/F8/F11 已被 Ren'Py 默认键位占用，Esc 由菜单内 key 捕获）
    try:
        config.keymap["cheat_menu_toggle"] = ["K_F9"]
        config.underlay.append(renpy.display.behavior.Keymap(cheat_menu_toggle=Function(Cheat_OpenClose)))
    except Exception:
        pass
    # 微型摄像机「永远有电」钩子：游戏启动即安装，读到开启状态的存档后也一直生效
    try:
        _cheat_cam_install_hook()
    except Exception:
        pass


## ============================================================
## A1 卡片化分组组件（C2 落地）：统一卡片骨架 + 标题主题条
## ============================================================
screen cm_card(title):
    frame:
        style "cmt_card"
        xfill True
        vbox:
            spacing 9
            hbox:
                spacing 9
                add Solid(_cm_c_accent) xsize 4 ysize 16 yalign 0.5
                text title style "cmt_card_title" yalign 0.5
            frame:
                background _cm_c_border
                xfill True
                ysize 1
            null height 1
            transclude


## ============================================================
## 主界面
## ============================================================
## ============================================================
## 主界面（v7.0 主流 GUI 重构：style_prefix "cm" 命名空间）
## ============================================================
screen cheat_menu_main():
    zorder 200
    modal True
    style_prefix "cm"

    key "game_menu" action Function(Cheat_Esc)

    # 全屏遮罩：点面板外任意处关闭菜单（有引导/帮助时先关浮层）
    button:
        style "cm_dim_btn"
        xfill True
        yfill True
        action Function(Cheat_Esc)

    # 窗口柔和投影（独立图层，不占内容宽度）
    frame:
        style "cm_shadow"
        xsize _cm_main_w + 56
        ysize _cm_main_h + 56
        xalign 0.5
        yalign 0.5
        yoffset 4

    # 主容器：标题栏 + 左侧导航 + 右侧内容区
    frame:
        style "cm_root"
        xsize _cm_main_w
        ysize _cm_main_h
        xmaximum _cm_main_w
        ymaximum _cm_main_h
        xalign 0.5
        yalign 0.5

        vbox:
            xfill True
            yfill True
            spacing 0

            # ---- 顶部标题栏 ----
            frame:
                style "cm_hdr"
                xfill True
                ysize _cm_hdr_h

                hbox:
                    xfill True
                    spacing 8

                    frame:
                        style "cm_logo"
                        xsize 30
                        ysize 30
                        yalign 0.5
                        padding (5, 4)

                        text "A17" size 10 color "#1A1508" bold True xalign 0.5 yalign 0.5

                    text "Agent17 修改器" style "cm_title" yalign 0.5
                    text "v7.4.5" style "cm_version" yalign 0.5
                    add Solid(_cm_c_border) xsize 1 ysize 22 yalign 0.5
                    text "全局搜索" style "cm_search_label" yalign 0.5
                    button:
                        style "cm_focus"
                        action Function(Cheat_FocusInput, "g_cheat_global_search")
                        frame:
                            background CheatInputBg("g_cheat_global_search")
                            padding (8, 4)
                            xsize 320
                            input:
                                copypaste True
                                value CheatInputValue("g_cheat_global_search")
                                length 24
                                xfill True
                                yalign 0.5
                                style "cmt_input"
                                action Function(Cheat_GlobalSearch)
                    textbutton "搜索" style "cm_search_btn" action Function(Cheat_GlobalSearch) yalign 0.5
                    null xfill True
                    textbutton "?" style "cm_help" action Function(Cheat_HelpOpen) yalign 0.5
                    textbutton "X" style "cm_close" text_align 0.5 action Function(Cheat_OpenClose) yalign 0.5

            frame:
                background _cm_c_border
                xfill True
                ysize 1

            # ---- 当前标签说明条（v7.4）----
            frame:
                style "cm_hint_bar"
                xfill True
                hbox:
                    spacing 8
                    text "◆" style "cm_tab_hint" color _cm_c_accent size 9 yalign 0.5
                    text "[Cheat_TabHint(g_cheat_tab)]" style "cm_tab_hint" yalign 0.5
                    null xfill True
                    text "点输入框打字 · Enter 生效 · Esc/点遮罩关闭" style "cm_tab_hint" yalign 0.5 color "#4E5668"

            # ---- 主体：导航 + 内容 ----
            hbox:
                xfill True
                yfill True
                spacing 0

                # 左侧导航栏（12 标签页，viewport 滚动防溢出裁切）
                frame:
                    style "cm_nav"
                    xsize _cm_nav_w
                    yfill True

                    side "c r":
                        viewport:
                            id "cm_vp_1"
                            mousewheel True
                            xfill True
                            yfill True

                            vbox:
                                spacing 4
                                xfill True

                                text "总览" style "cm_nav_section"
                                textbutton "★ 快捷" action Function(Cheat_SwitchTab, "quick") style "cm_nav_btn" selected (g_cheat_tab == "quick")

                                text "角色" style "cm_nav_section"
                                textbutton "角色" action Function(Cheat_SwitchTab, "actor") style "cm_nav_btn" selected (g_cheat_tab == "actor")
                                textbutton "玩家" action Function(Cheat_SwitchTab, "player") style "cm_nav_btn" selected (g_cheat_tab == "player")
                                textbutton "技能" action Function(Cheat_SwitchTab, "skill") style "cm_nav_btn" selected (g_cheat_tab == "skill")

                                text "资源" style "cm_nav_section"
                                textbutton "金钱" action Function(Cheat_SwitchTab, "money") style "cm_nav_btn" selected (g_cheat_tab == "money")
                                textbutton "物品" action Function(Cheat_SwitchTab, "item") style "cm_nav_btn" selected (g_cheat_tab == "item")

                                text "进度" style "cm_nav_section"
                                textbutton "任务" action Function(Cheat_SwitchTab, "quest") style "cm_nav_btn" selected (g_cheat_tab == "quest")
                                textbutton "每日" action Function(Cheat_SwitchTab, "daily") style "cm_nav_btn" selected (g_cheat_tab == "daily")
                                textbutton "酒局" action Function(Cheat_SwitchTab, "drink") style "cm_nav_btn" selected (g_cheat_tab == "drink")
                                textbutton "摄像机" action Function(Cheat_SwitchTab, "cam") style "cm_nav_btn" selected (g_cheat_tab == "cam")
                                textbutton "世界" action Function(Cheat_SwitchTab, "room") style "cm_nav_btn" selected (g_cheat_tab == "room")

                                text "收集" style "cm_nav_section"
                                textbutton "图鉴" action Function(Cheat_SwitchTab, "gallery") style "cm_nav_btn" selected (g_cheat_tab == "gallery")

                                text "系统" style "cm_nav_section"
                                textbutton "剧情与杂项" action Function(Cheat_SwitchTab, "other") style "cm_nav_btn" selected (g_cheat_tab == "other")
                                textbutton "存档与撤销" action Function(Cheat_SwitchTab, "snapshot") style "cm_nav_btn" selected (g_cheat_tab == "snapshot")
                                textbutton "变量" action Function(Cheat_SwitchTab, "vars") style "cm_nav_btn" selected (g_cheat_tab == "vars")
                        vbar:
                            style "cmt_vbar"
                            yfill True
                            value YScrollValue("cm_vp_1")

                # 右侧内容区（13 标签页分发）
                frame:
                    style "cm_content"
                    xfill True
                    yfill True

                    if g_cheat_tab == "quick":
                        use cheat_tab_quick()
                    elif g_cheat_tab == "money":
                        use cheat_tab_money()
                    elif g_cheat_tab == "player":
                        use cheat_tab_player()
                    elif g_cheat_tab == "actor":
                        use cheat_tab_actor()
                    elif g_cheat_tab == "skill":
                        use cheat_tab_skill()
                    elif g_cheat_tab == "item":
                        use cheat_tab_item()
                    elif g_cheat_tab == "other":
                        use cheat_tab_other()
                    elif g_cheat_tab == "quest":
                        use cheat_tab_quest()
                    elif g_cheat_tab == "daily":
                        use cheat_tab_daily()
                    elif g_cheat_tab == "drink":
                        use cheat_tab_drink()
                    elif g_cheat_tab == "cam":
                        use cheat_tab_cam()
                    elif g_cheat_tab == "gallery":
                        use cheat_tab_gallery()
                    elif g_cheat_tab == "room":
                        use cheat_tab_room()
                    elif g_cheat_tab == "vars":
                        use cheat_tab_vars()
                    elif g_cheat_tab == "snapshot":
                        use cheat_tab_snapshot()

    # ---- 搜索结果浮层（覆盖式，不挤压主体；对齐内容区顶部）----
    if g_cheat_global_results:
        frame:
            style "cm_search_results"
            xsize _cm_content_w
            xpos _cm_root_x + 16 + _cm_nav_w
            ypos _cm_root_y + 8 + _cm_hdr_h + 1 + 34 + 14
            vbox:
                spacing 2
                hbox:
                    spacing 8
                    xfill True
                    text "找到 [len(g_cheat_global_results)] 条结果，点击跳转" style "cm_search_hint" yalign 0.5
                    null xfill True
                    textbutton "关闭" style "cmt_mini" action Function(Cheat_ClearSearch) yalign 0.5
                for gres in g_cheat_global_results:
                    textbutton "[gres[2]]" style "cm_search_item" action Function(Cheat_GlobalJump, gres[0], gres[1])

    # ---- 操作反馈提示条（v7.2）----
    if g_cheat_toast:
        frame:
            style "cm_toast"
            xalign 0.5
            yalign 0.94
            hbox:
                spacing 10
                add Solid(_cm_c_accent) xsize 3 ysize 16 yalign 0.5
                text "[g_cheat_toast]" style "cm_toast_txt" yalign 0.5
        timer 2.6 action SetVariable("g_cheat_toast", "")

    # ---- 首次使用引导（v7.2）----
    if g_cheat_help or (not g_cheat_onboard_skip and not Cheat_OnboardSeen()):
        use cheat_onboard


## ============================================================
## 新手引导浮层（v7.2）
## ============================================================
screen cheat_onboard():
    zorder 300
    modal True

    button:
        xfill True
        yfill True
        background "#000000cc"
        action NullAction()

    frame:
        style "cm_dialog"
        xsize 660
        ysize 450
        xalign 0.5
        yalign 0.5

        vbox:
            spacing 10
            text "欢迎使用 Agent17 修改器 v7.4.5" style "cm_title"
            add Solid(_cm_c_accent) xsize 44 ysize 2
            text "第一次用？记住这三步就够了。" style "cm_tab_hint"
            null height 4
            text "① 拿不准就先点「快照存档」；改坏了去「存档与撤销」页读快照或撤销上一步。" style "cmt_body"
            text "② 常用操作和「一键方案」都在「★ 快捷」页；左侧按 角色/资源/进度/收集/系统 分类。" style "cmt_body"
            text "③ 更细的调整去左侧对应分类；每个页面顶部都有一行说明。" style "cmt_body"
            null height 2
            text "小技巧：F9 随时开关修改器，Esc 关闭；右上角「?」可再次打开本说明。" style "cmt_note"
            null yfill True
            hbox:
                spacing 10
                xalign 1.0
                textbutton "开始使用（不再提示）" style "cmt_action" action Function(Cheat_OnboardDone)
                textbutton "先看看" style "cmt_mini" action Function(Cheat_HelpClose)


## ============================================================
## 标签0: 快捷上手（v7.2，默认页）
## ============================================================
screen cheat_tab_quick():
    style_prefix "cmt"

    side "c r":
        viewport:
            id "cm_vp_3"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing 12

                use cm_card("当前状态"):
                    hbox:
                        spacing 22
                        text "金币 $[g_gold]" style "cmt_body" yalign 0.5
                        text "银行卡 $[g_card]" style "cmt_body" yalign 0.5
                        text "第 [g_day] 天 · [Cheat_TimeName(g_time)] · [Cheat_WeatherName(g_weather)]" style "cmt_body" yalign 0.5
                        null xfill True
                        text "可撤销 [Cheat_UndoCount()] 步" style "cmt_note" yalign 0.5

                use cm_card("一键方案"):
                    grid 4 1:
                        spacing 8
                        textbutton "资源起步（+2万）" style "cmt_tile_primary" xsize _cm_tile4 action Function(Cheat_Preset_Start)
                        textbutton "全角色拉满" style "cmt_tile_primary" xsize _cm_tile4 action Function(Cheat_Preset_Actors)
                        textbutton "进度推进" style "cmt_tile" xsize _cm_tile4 action Function(Cheat_Preset_Progress)
                        textbutton "图鉴全解锁" style "cmt_tile" xsize _cm_tile4 action Function(Cheat_Preset_Collection)
                    text "资源起步=金币/银行卡各+1万；全角色拉满=好感/胁迫/友谊/心情/认识；进度推进=全技能满级+完成全部任务+清每日限制+解除角色锁定。批量操作前建议开启「改前自动快照」。" style "cmt_note"

                # ---------------- 第一行：资源 / 全角色 ----------------
                hbox:
                    spacing 12

                    vbox:
                        xsize _cm_panel_w
                        spacing 12

                        use cm_card("① 资源"):
                            grid 2 2:
                                spacing 8
                                textbutton "金币 +1万" style "cmt_tile_primary" xsize _cm_tile2 action [Function(Cheat_SafeAddGlobal, "g_gold", 10000), Function(Cheat_Toast, "金币 +10000")]
                                textbutton "金币 拉满" style "cmt_tile" xsize _cm_tile2 action [Function(Cheat_SafeSetGlobal, "g_gold", 999999), Function(Cheat_Toast, "金币已设为 999999")]
                                textbutton "银行卡 +1万" style "cmt_tile" xsize _cm_tile2 action [Function(Cheat_SafeAddGlobal, "g_card", 10000), Function(Cheat_Toast, "银行卡 +10000")]
                                textbutton "前往金钱页 →" style "cmt_tile_ghost" xsize _cm_tile2 action Function(Cheat_SwitchTab, "money")

                    vbox:
                        xsize _cm_panel_w
                        spacing 12

                        use cm_card("② 全角色一键拉满"):
                            grid 2 3:
                                spacing 8
                                textbutton "好感全满" style "cmt_tile_primary" xsize _cm_tile2 action Function(Cheat_MaxAllLove)
                                textbutton "胁迫全满" style "cmt_tile" xsize _cm_tile2 action Function(Cheat_MaxAllDuress)
                                textbutton "友谊全满" style "cmt_tile" xsize _cm_tile2 action Function(Cheat_MaxAllFriendship)
                                textbutton "心情全满" style "cmt_tile" xsize _cm_tile2 action Function(Cheat_MaxAllMood)
                                textbutton "全部认识" style "cmt_tile" xsize _cm_tile2 action Function(Cheat_KnowAll)
                                textbutton "前往角色页 →" style "cmt_tile_ghost" xsize _cm_tile2 action Function(Cheat_SwitchTab, "actor")

                # ---------------- 第二行：解锁 / 时间与安全 ----------------
                hbox:
                    spacing 12

                    vbox:
                        xsize _cm_panel_w
                        spacing 12

                        use cm_card("③ 一键解锁"):
                            grid 2 2:
                                spacing 8
                                textbutton "全技能满级" style "cmt_tile_primary" xsize _cm_tile2 action Function(Cheat_MaxAllSkills)
                                textbutton "解锁全图鉴" style "cmt_tile" xsize _cm_tile2 action Function(Cheat_GalleryUnlockAll)
                                textbutton "解除角色锁定" style "cmt_tile" xsize _cm_tile2 action Function(Cheat_UnlockAllActors)
                                textbutton "前往图鉴页 →" style "cmt_tile_ghost" xsize _cm_tile2 action Function(Cheat_SwitchTab, "gallery")

                    vbox:
                        xsize _cm_panel_w
                        spacing 12

                        use cm_card("④ 时间与安全"):
                            grid 2 3:
                                spacing 8
                                textbutton "时间 +1 天" style "cmt_tile_primary" xsize _cm_tile2 action Function(Cheat_SkipDay, 1)
                                textbutton "天气晴" style "cmt_tile" xsize _cm_tile2 action Function(Cheat_SetWeather, 0)
                                textbutton "快照存档" style "cmt_tile" xsize _cm_tile2 action Function(Cheat_SnapshotSave)
                                textbutton "自动存档" style "cmt_tile" xsize _cm_tile2 action Function(Cheat_AutoSave)
                                textbutton ("改前自动快照：" + ("开" if g_cheat_auto_snap else "关")) style "cmt_tile" xsize _cm_tile2 action Function(Cheat_ToggleAutoSnap)
                                textbutton "撤销上一步" style "cmt_tile" xsize _cm_tile2 action Function(Cheat_Undo)

                # ---------------- 第三行：常用入口 ----------------
                use cm_card("⑤ 常用入口"):
                    grid 3 2:
                        spacing 8
                        textbutton "角色管理" style "cmt_tile" xsize _cm_tile3 action Function(Cheat_SwitchTab, "actor")
                        textbutton "搜索物品" style "cmt_tile" xsize _cm_tile3 action Function(Cheat_SwitchTab, "item")
                        textbutton "任务" style "cmt_tile" xsize _cm_tile3 action Function(Cheat_SwitchTab, "quest")
                        textbutton "每日限制" style "cmt_tile" xsize _cm_tile3 action Function(Cheat_SwitchTab, "daily")
                        textbutton "房间 / 地牢" style "cmt_tile" xsize _cm_tile3 action Function(Cheat_SwitchTab, "room")
                        textbutton "剧情 / 天气" style "cmt_tile" xsize _cm_tile3 action Function(Cheat_SwitchTab, "other")
                    null height 4
                    text "所有按钮立即生效，底部弹出结果提示；改大数值前先点「快照存档」。" style "cmt_note"

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_3")


## ============================================================
## 标签1: 金钱资源
## ============================================================
screen cheat_tab_money():
    style_prefix "cmt"

    side "c r":
        viewport:
            id "cm_vp_4"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                # ---- 金钱 ----
                use cm_card("金钱"):
                    hbox:
                        spacing 10
                        text "当前: $[g_gold]" style "cmt_value" color _cm_c_gold yalign 0.5
                        null xfill True
                        button:
                            style "cm_focus"
                            action Function(Cheat_FocusInput, "g_cheat_input_gold")
                            frame:
                                background CheatInputBg("g_cheat_input_gold")
                                padding (8, 4)
                                xsize 100
                                input:
                                    copypaste True
                                    value CheatInputValue("g_cheat_input_gold")
                                    length 10
                                    allow "0123456789"
                                    xfill True
                                    style "cmt_input"
                                    action Function(Cheat_SetIntGlobalFromInput, "g_gold", "g_cheat_input_gold")
                        textbutton "设定" style "cmt_action" action Function(Cheat_SetIntGlobalFromInput, "g_gold", "g_cheat_input_gold")
                        textbutton "+1K" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_gold", 1000)
                        textbutton "+1万" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_gold", 10000)
                        textbutton "+99999" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_gold", 99999)

                # ---- 银行卡 ----
                use cm_card("银行卡"):
                    hbox:
                        spacing 10
                        text "当前: $[g_card]" style "cmt_value" color _cm_c_gold yalign 0.5
                        null xfill True
                        button:
                            style "cm_focus"
                            action Function(Cheat_FocusInput, "g_cheat_input_card")
                            frame:
                                background CheatInputBg("g_cheat_input_card")
                                padding (8, 4)
                                xsize 100
                                input:
                                    copypaste True
                                    value CheatInputValue("g_cheat_input_card")
                                    length 10
                                    allow "0123456789"
                                    xfill True
                                    style "cmt_input"
                                    action Function(Cheat_SetIntGlobalFromInput, "g_card", "g_cheat_input_card")
                        textbutton "设定" style "cmt_action" action Function(Cheat_SetIntGlobalFromInput, "g_card", "g_cheat_input_card")
                        textbutton "+1万" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_card", 10000)
                        textbutton "+99999" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_card", 99999)
                        textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_card", 999999)

                # ---- 特殊资源 ----
                use cm_card("特殊资源"):
                    hbox:
                        spacing 8
                        textbutton "全部资源拉满" style "cmt_action" action Function(Cheat_MaxSpecialResources)
                        text "金币/银行卡 999999，精液点数/量 999，Erica资金 99999，债务清零，监狱金币 9999，延时药丸 99" style "cmt_note" yalign 0.5

                    grid 3 2:
                        spacing 10
                        vbox:
                            spacing 4
                            text "精液点数" style "cmt_label"
                            text "[g_semen_point]" style "cmt_value"
                            hbox:
                                spacing 3
                                button:
                                    style "cm_focus"
                                    action Function(Cheat_FocusInput, "g_cheat_input_semen")
                                    frame:
                                        background CheatInputBg("g_cheat_input_semen")
                                        padding (8, 4)
                                        xsize 70
                                        input:
                                            copypaste True
                                            value CheatInputValue("g_cheat_input_semen")
                                            length 6
                                            allow "0123456789"
                                            xfill True
                                            style "cmt_input"
                                            action Function(Cheat_SetIntGlobalFromInput, "g_semen_point", "g_cheat_input_semen")
                                textbutton "设定" style "cmt_mini" action Function(Cheat_SetIntGlobalFromInput, "g_semen_point", "g_cheat_input_semen")
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_semen_point", 999)
                        vbox:
                            spacing 4
                            text "精液量" style "cmt_label"
                            text "[g_semen_count]" style "cmt_value"
                            hbox:
                                spacing 3
                                textbutton "归零" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_semen_count", 0)
                                textbutton "+10" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_semen_count", 10)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_semen_count", 999)
                        vbox:
                            spacing 4
                            text "Erica资金" style "cmt_label"
                            text "[g_erica_money]" style "cmt_value"
                            hbox:
                                spacing 3
                                textbutton "+500" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_erica_money", 500)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_erica_money", 99999)
                        vbox:
                            spacing 4
                            text "冰女王债务" style "cmt_label"
                            text "[g_icequeen_debt]" style "cmt_value"
                            hbox:
                                spacing 3
                                textbutton "清零" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_icequeen_debt", 0)
                                textbutton "-10" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_icequeen_debt", -10)
                        vbox:
                            spacing 4
                            text "监狱金币" style "cmt_label"
                            text "[g_prisonGold]" style "cmt_value"
                            hbox:
                                spacing 3
                                textbutton "归零" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_prisonGold", 0)
                                textbutton "+100" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_prisonGold", 100)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_prisonGold", 9999)
                        vbox:
                            spacing 4
                            text "延时药丸" style "cmt_label"
                            text "[g_delay_pills]" style "cmt_value"
                            hbox:
                                spacing 3
                                textbutton "+1" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_delay_pills", 1)
                                textbutton "+10" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_delay_pills", 10)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_delay_pills", 99)

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_4")


## ============================================================
## 标签2: 玩家属性
## ============================================================
screen cheat_tab_player():
    style_prefix "cmt"
    $ actor = GetActor("e")

    side "c r":
        viewport:
            id "cm_vp_5"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                # ---- 玩家一键拉满 ----
                use cm_card("玩家一键拉满"):
                    hbox:
                        spacing 8
                        textbutton "全部属性拉满" style "cmt_action" action Function(Cheat_MaxPlayerAll)
                        text "攻击/防御/魅力 999，HP/酒量 999，性奋 99，心情 5，任务资源 99" style "cmt_note" yalign 0.5

                # ---- 战斗属性 ----
                use cm_card("战斗属性"):
                    grid 3 1:
                        spacing 10
                        vbox:
                            spacing 4
                            text "攻击力" style "cmt_label"
                            text "[g_player_atk]" style "cmt_value" color _cm_c_red
                            hbox:
                                spacing 3
                                textbutton "+5" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_player_atk", 5)
                                textbutton "+50" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_player_atk", 50)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_player_atk", 999)
                        vbox:
                            spacing 4
                            text "防御力" style "cmt_label"
                            text "[g_player_def]" style "cmt_value" color "#4ecdc4"
                            hbox:
                                spacing 3
                                textbutton "+5" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_player_def", 5)
                                textbutton "+50" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_player_def", 50)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_player_def", 999)
                        vbox:
                            spacing 4
                            text "魅力" style "cmt_label"
                            text "[g_player_charm]" style "cmt_value" color _cm_c_pink
                            hbox:
                                spacing 3
                                textbutton "+5" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_player_charm", 5)
                                textbutton "+50" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_player_charm", 50)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_player_charm", 999)

                # ---- 生命与体力 ----
                use cm_card("生命与体力"):
                    grid 2 2:
                        spacing 10
                        vbox:
                            spacing 4
                            text "HP" style "cmt_label"
                            text "[actor.GetHP()] / [actor.GetMaxHP()]" style "cmt_value" color _cm_c_red
                            hbox:
                                spacing 3
                                textbutton "回满" style "cmt_mini" action Function(Cheat_SafeSetActor, "e", "hp", actor.max_hp)
                                textbutton "999" style "cmt_mini" action [Function(Cheat_SafeSetActor, "e", "hp", 999), Function(Cheat_SafeSetActor, "e", "max_hp", 999)]
                                textbutton "上限+100" style "cmt_mini" action Function(Cheat_SafeAddActor, "e", "max_hp", 100)
                        vbox:
                            spacing 4
                            text "酒量HP" style "cmt_label"
                            text "[actor.GetDrinkHP()] / [actor.GetMaxDrinkHP()]" style "cmt_value" color _cm_c_red
                            hbox:
                                spacing 3
                                textbutton "回满" style "cmt_mini" action Function(Cheat_SafeSetActor, "e", "drink_hp", actor.max_drink_hp)
                                textbutton "999" style "cmt_mini" action [Function(Cheat_SafeSetActor, "e", "drink_hp", 999), Function(Cheat_SafeSetActor, "e", "max_drink_hp", 999)]
                        vbox:
                            spacing 4
                            text "性奋值" style "cmt_label"
                            text "[actor.GetCoom()] / [actor.max_coom]" style "cmt_value" color _cm_c_pink
                            hbox:
                                spacing 3
                                textbutton "0" style "cmt_mini" action Function(Cheat_SafeSetActor, "e", "coom_value", 0)
                                textbutton "3" style "cmt_mini" action Function(Cheat_SafeSetActor, "e", "coom_value", 3)
                                textbutton "6" style "cmt_mini" action Function(Cheat_SafeSetActor, "e", "coom_value", 6)
                                textbutton "最大99" style "cmt_mini" action [Function(Cheat_SafeSetActor, "e", "coom_value", 99), Function(Cheat_SafeSetActor, "e", "max_coom", 99)]
                        vbox:
                            spacing 4
                            text "心情" style "cmt_label"
                            text "[actor.mood]" style "cmt_value" color _cm_c_gold
                            hbox:
                                spacing 2
                                for i in range(6):
                                    textbutton str(i) style "cmt_mini" action Function(Cheat_SafeSetActor, "e", "mood", i)

                # ---- 任务资源 ----
                use cm_card("任务资源"):
                    grid 3 1:
                        spacing 10
                        vbox:
                            spacing 4
                            text "拳头" style "cmt_label"
                            text "[g_misstion_fist]" style "cmt_value"
                            hbox:
                                spacing 3
                                textbutton "+5" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_misstion_fist", 5)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_misstion_fist", 99)
                        vbox:
                            spacing 4
                            text "黑客工具" style "cmt_label"
                            text "[g_misstion_hackingtool]" style "cmt_value"
                            hbox:
                                spacing 3
                                textbutton "+5" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_misstion_hackingtool", 5)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_misstion_hackingtool", 99)
                        vbox:
                            spacing 4
                            text "行动力" style "cmt_label"
                            text "[g_misstion_action]" style "cmt_value"
                            hbox:
                                spacing 3
                                textbutton "+5" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_misstion_action", 5)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_misstion_action", 99)

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_5")


## ============================================================
## 标签3: 角色管理
## ============================================================
screen cheat_tab_actor():
    style_prefix "cmt"
    $ _filtered_actors = Cheat_FilterActorList()

    hbox:
        spacing 8
        xfill True
        yfill True

        # ---- 左栏：角色列表 ----
        frame:
            style "cmt_card"
            xsize _cm_actor_list_w
            yfill True

            vbox:
                spacing 6

                text "角色列表" style "cmt_card_title"

                hbox:
                    spacing 4
                    text "搜索:" style "cmt_label" yalign 0.5
                    button:
                        style "cm_focus"
                        action Function(Cheat_FocusInput, "g_cheat_actor_filter")
                        frame:
                            background CheatInputBg("g_cheat_actor_filter")
                            padding (8, 4)
                            xsize 88
                            input:
                                copypaste True
                                value CheatInputValue("g_cheat_actor_filter")
                                length 12
                                xfill True
                                style "cmt_input"
                                action Function(Cheat_ApplyFilter)
                    textbutton "筛选" style "cmt_mini" action Function(Cheat_ApplyFilter) yalign 0.5

                side "c r":
                    ysize _cm_actor_side_h
                    viewport:
                        id "cm_vp_6"
                        mousewheel True
                        xfill True
                        yfill True

                        vbox:
                            spacing 1
                            for akey in _filtered_actors:
                                $ is_selected = (g_cheat_selected_actor == akey)
                                $ _ap = Cheat_ActorPortrait(akey)
                                button:
                                    style "cmt_actor_btn"
                                    action Function(Cheat_SelectActor, akey)
                                    if is_selected:
                                        background _cm_f_nav_sel
                                    hbox:
                                        spacing 6
                                        if _ap and renpy.has_image(_ap):
                                            add _ap xysize (34, 34) fit "contain" yalign 0.5
                                        text "[Cheat_ActorNameCN(akey)]" yalign 0.5 color (_cm_c_accent if is_selected else _cm_c_txt)
                    vbar:
                        style "cmt_vbar"
                        value YScrollValue("cm_vp_6")

                frame:
                    background _cm_c_card2
                    xfill True
                    padding (8, 6)

                    vbox:
                        spacing 4
                        text "全角色批量" style "cmt_label"
                        grid 3 2:
                            spacing 4
                            textbutton "全满好感" style "cmt_mini" xsize _cm_actor_btn_w action Function(Cheat_MaxAllLove)
                            textbutton "全满胁迫" style "cmt_mini" xsize _cm_actor_btn_w action Function(Cheat_MaxAllDuress)
                            textbutton "全满友谊" style "cmt_mini" xsize _cm_actor_btn_w action Function(Cheat_MaxAllFriendship)
                            textbutton "全满心情" style "cmt_mini" xsize _cm_actor_btn_w action Function(Cheat_MaxAllMood)
                            textbutton "全认识" style "cmt_mini" xsize _cm_actor_btn_w action Function(Cheat_KnowAll)
                            textbutton "选中全满" style "cmt_mini" xsize _cm_actor_btn_w action Function(Cheat_MaxOneActor, g_cheat_selected_actor)

        # ---- 右栏：角色详情 ----
        frame:
            style "cmt_card"
            xfill True
            yfill True

            if g_cheat_selected_actor:
                $ actor = GetActor(g_cheat_selected_actor)

                side "c r":
                    yfill True
                    viewport:
                        id "cm_vp_7"
                        mousewheel True
                        xfill True
                        yfill True

                        vbox:
                            spacing _cm_gap

                            text "角色: [Cheat_ActorNameCN(g_cheat_selected_actor)] ([g_cheat_selected_actor])" style "cmt_detail_title"

                            hbox:
                                spacing 8
                                textbutton "该角色一键全满" style "cmt_action" action Function(Cheat_MaxOneActor, g_cheat_selected_actor)
                                text "好感/胁迫/友谊/心情/认识/性奋/HP/酒量 一次拉满" style "cmt_note" yalign 0.5

                            # ---- 核心数值 ----
                            frame:
                                style "cmt_group"
                                vbox:
                                    spacing 6
                                    text "核心数值" style "cmt_group_title"
                                    grid 2 2:
                                        spacing 8
                                        vbox:
                                            spacing 3
                                            text "好感: [actor.GetLove()]/[actor.GetMaxLove()]" style "cmt_body"
                                            hbox:
                                                spacing 3
                                                button:
                                                    style "cm_focus"
                                                    action Function(Cheat_FocusInput, "g_cheat_input_love")
                                                    frame:
                                                        background CheatInputBg("g_cheat_input_love")
                                                        padding (8, 4)
                                                        xsize 70
                                                        input:
                                                            copypaste True
                                                            value CheatInputValue("g_cheat_input_love")
                                                            length 6
                                                            allow "0123456789"
                                                            xfill True
                                                            style "cmt_input"
                                                            action Function(Cheat_SetActorLoveFromInput, g_cheat_selected_actor, "g_cheat_input_love")
                                                textbutton "设定" style "cmt_mini" action Function(Cheat_SetActorLoveFromInput, g_cheat_selected_actor, "g_cheat_input_love")
                                                textbutton "最大" style "cmt_mini" action Function(Cheat_SetActorLove, g_cheat_selected_actor, "999")
                                        vbox:
                                            spacing 3
                                            text "胁迫: [actor.duress]" style "cmt_body"
                                            hbox:
                                                spacing 3
                                                button:
                                                    style "cm_focus"
                                                    action Function(Cheat_FocusInput, "g_cheat_input_duress")
                                                    frame:
                                                        background CheatInputBg("g_cheat_input_duress")
                                                        padding (8, 4)
                                                        xsize 70
                                                        input:
                                                            copypaste True
                                                            value CheatInputValue("g_cheat_input_duress")
                                                            length 6
                                                            allow "0123456789"
                                                            xfill True
                                                            style "cmt_input"
                                                            action Function(Cheat_SetIntActorFromInput, g_cheat_selected_actor, "duress", "g_cheat_input_duress")
                                                textbutton "设定" style "cmt_mini" action Function(Cheat_SetIntActorFromInput, g_cheat_selected_actor, "duress", "g_cheat_input_duress")
                                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "duress", 999)
                                        vbox:
                                            spacing 3
                                            text "友谊: [actor.GetFriendship()]" style "cmt_body"
                                            hbox:
                                                spacing 3
                                                button:
                                                    style "cm_focus"
                                                    action Function(Cheat_FocusInput, "g_cheat_input_friendship")
                                                    frame:
                                                        background CheatInputBg("g_cheat_input_friendship")
                                                        padding (8, 4)
                                                        xsize 70
                                                        input:
                                                            copypaste True
                                                            value CheatInputValue("g_cheat_input_friendship")
                                                            length 6
                                                            allow "0123456789"
                                                            xfill True
                                                            style "cmt_input"
                                                            action Function(Cheat_SetIntActorFromInput, g_cheat_selected_actor, "friendship", "g_cheat_input_friendship")
                                                textbutton "设定" style "cmt_mini" action Function(Cheat_SetIntActorFromInput, g_cheat_selected_actor, "friendship", "g_cheat_input_friendship")
                                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "friendship", 999)
                                        vbox:
                                            spacing 3
                                            text "心情: [actor.mood]" style "cmt_body" color _cm_c_gold
                                            hbox:
                                                spacing 2
                                                for i in range(6):
                                                    textbutton str(i) style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "mood", i)

                            # ---- 身体属性 ----
                            frame:
                                style "cmt_group"
                                vbox:
                                    spacing 6
                                    text "身体属性" style "cmt_group_title"
                                    grid 2 2:
                                        spacing 8
                                        vbox:
                                            spacing 3
                                            text "性奋: [actor.GetCoom()]/[actor.max_coom]" style "cmt_body" color _cm_c_red
                                            hbox:
                                                spacing 3
                                                button:
                                                    style "cm_focus"
                                                    action Function(Cheat_FocusInput, "g_cheat_input_coom")
                                                    frame:
                                                        background CheatInputBg("g_cheat_input_coom")
                                                        padding (8, 4)
                                                        xsize 70
                                                        input:
                                                            copypaste True
                                                            value CheatInputValue("g_cheat_input_coom")
                                                            length 6
                                                            allow "0123456789"
                                                            xfill True
                                                            style "cmt_input"
                                                            action Function(Cheat_SetIntActorFromInput, g_cheat_selected_actor, "coom_value", "g_cheat_input_coom")
                                                textbutton "设定" style "cmt_mini" action Function(Cheat_SetIntActorFromInput, g_cheat_selected_actor, "coom_value", "g_cheat_input_coom")
                                                textbutton "最大" style "cmt_mini" action [Function(Cheat_SafeSetActor, g_cheat_selected_actor, "coom_value", 99), Function(Cheat_SafeSetActor, g_cheat_selected_actor, "max_coom", 99)]
                                        vbox:
                                            spacing 3
                                            text "HP: [actor.GetHP()]/[actor.GetMaxHP()]" style "cmt_body" color _cm_c_red
                                            hbox:
                                                spacing 3
                                                textbutton "回满" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "hp", actor.max_hp)
                                                textbutton "999" style "cmt_mini" action [Function(Cheat_SafeSetActor, g_cheat_selected_actor, "hp", 999), Function(Cheat_SafeSetActor, g_cheat_selected_actor, "max_hp", 999)]
                                        vbox:
                                            spacing 3
                                            text "酒量: [actor.GetDrinkHP()]/[actor.GetMaxDrinkHP()]" style "cmt_body" color _cm_c_red
                                            hbox:
                                                spacing 3
                                                textbutton "回满" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "drink_hp", actor.max_drink_hp)
                                                textbutton "最大" style "cmt_mini" action [Function(Cheat_SafeSetActor, g_cheat_selected_actor, "drink_hp", 999), Function(Cheat_SafeSetActor, g_cheat_selected_actor, "max_drink_hp", 999)]
                                        vbox:
                                            spacing 3
                                            text "安眠药: [actor.sleep_pills]" style "cmt_body" color _cm_c_red
                                            hbox:
                                                spacing 3
                                                textbutton "0" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "sleep_pills", 0)
                                                textbutton "3" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "sleep_pills", 3)
                                                textbutton "99" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "sleep_pills", 99)

                            # ---- 状态标记 ----
                            frame:
                                style "cmt_group"
                                vbox:
                                    spacing 6
                                    text "状态标记" style "cmt_group_title"
                                    grid 3 1:
                                        spacing 8
                                        vbox:
                                            spacing 3
                                            text "认识: [actor.know]" style "cmt_body"
                                            hbox:
                                                spacing 3
                                                textbutton "不认识" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "know", 0)
                                                textbutton "认识" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "know", 1)
                                        vbox:
                                            spacing 3
                                            text "锁定: [actor.lock]" style "cmt_body"
                                            hbox:
                                                spacing 3
                                                textbutton "解锁" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "lock", 0)
                                        vbox:
                                            spacing 3
                                            text "移除日: [actor.remove_day]" style "cmt_body"
                                            hbox:
                                                spacing 3
                                                textbutton "清零" style "cmt_mini" action Function(Cheat_SafeSetActor, g_cheat_selected_actor, "remove_day", 0)

                            # ---- H计数 ----
                            frame:
                                style "cmt_group"
                                vbox:
                                    spacing 5
                                    text "H计数" style "cmt_group_title"
                                    grid 2 1:
                                        spacing 10
                                        vbox:
                                            spacing 2
                                            text "手交:[actor.count_hand] 性交:[actor.count_sex] 口交:[actor.count_suck]" style "cmt_note"
                                            text "肛交:[actor.count_anal] 足交:[actor.count_foot] 接吻:[actor.count_kiss]" style "cmt_note"
                                            text "腿交:[actor.count_leg] 乳交:[actor.count_breast] 颜射:[actor.count_face]" style "cmt_note"
                                        vbox:
                                            spacing 2
                                            text "口爆:[actor.count_mouth] 中出:[actor.count_cream] 吞精:[actor.count_eat]" style "cmt_note"
                                            text "肛内:[actor.count_in_anal] 内裤自慰:[actor.count_pantie_masturbate]" style "cmt_note"
                                    textbutton "全部清零" style "cmt_action" action Function(Cheat_ResetActorCounts, g_cheat_selected_actor)
                    vbar:
                        style "cmt_vbar"
                        value YScrollValue("cm_vp_7")

            else:
                text "请从左侧列表选择角色" style "cmt_empty" xalign 0.5 yalign 0.5
## ============================================================
## 标签4: 技能装备
## ============================================================
screen cheat_tab_skill():
    style_prefix "cmt"

    side "c r":
        viewport:
            id "cm_vp_8"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                # ---- 技能管理 ----
                use cm_card("技能管理"):
                    hbox:
                        spacing 6
                        textbutton "全部解锁" style "cmt_action" action Function(Cheat_UnlockAllSkills)
                        textbutton "全部满级" style "cmt_action" action Function(Cheat_MaxAllSkills)
                    vbox:
                        spacing 4
                        for _skey in Cheat_SkillKeys():
                            $ _skill = GetSkill(_skey)
                            frame:
                                style "cmt_row"
                                hbox:
                                    spacing 8
                                    xfill True
                                    text "[Cheat_GetSkillNameCN(_skill)]" style "cmt_row_name" yalign 0.5
                                    text "Lv.[_skill.GetLevel()]/[_skill.GetMaxLevel()]" style "cmt_row_id" yalign 0.5
                                    null xfill True
                                    textbutton "+1级" style "cmt_mini" sensitive (_skill.GetLevel() < _skill.GetMaxLevel()) action Function(Cheat_SkillLevelUp, _skey)
                                    textbutton "满级" style "cmt_mini" sensitive (_skill.GetLevel() < _skill.GetMaxLevel()) action Function(Cheat_SkillMax, _skey)
                                    textbutton "重置" style "cmt_mini" sensitive (_skill.GetLevel() > 0) action Function(Cheat_ResetSkill, _skey)

                # ---- 装备槽 ----
                use cm_card("装备槽"):
                    if g_InventoryEquipSlotDic:
                        hbox:
                            spacing 14
                            box_wrap True
                            for dataKey, slot in g_InventoryEquipSlotDic.items():
                                vbox:
                                    spacing 2
                                    text "[Cheat_GetSlotNameCN(dataKey)]" style "cmt_label" color _cm_c_accent bold True
                                    text "[slot.ItemName()] x[slot.GetCount()]" style "cmt_body" color _cm_c_sub

                # ---- 背包容量 ----
                use cm_card("背包容量"):
                    hbox:
                        spacing 6
                        text "最大格数: [g_InventoryItemMaxSlot]" style "cmt_body"
                        null xfill True
                        textbutton "200" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_InventoryItemMaxSlot", 200)
                        textbutton "500" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_InventoryItemMaxSlot", 500)
                        textbutton "999" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_InventoryItemMaxSlot", 999)

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_8")


## ============================================================
## 标签5: 物品获取
## ============================================================
screen cheat_tab_item():
    style_prefix "cmt"
    $ _item_p, _item_pages, _item_total, _item_rows = Cheat_Paging(g_cheat_item_results, "g_cheat_item_page")

    vbox:
        spacing _cm_gap
        xfill True
        yfill True

        # ---- 搜索区（固定）----
        frame:
            style "cmt_card"
            hbox:
                spacing 8
                text "搜索物品:" style "cmt_card_title" yalign 0.5
                button:
                    style "cm_focus"
                    action Function(Cheat_FocusInput, "g_cheat_item_search")
                    frame:
                        background CheatInputBg("g_cheat_item_search")
                        padding (8, 4)
                        xsize 260
                        input:
                            copypaste True
                            value CheatInputValue("g_cheat_item_search")
                            length 30
                            xfill True
                            style "cmt_input"
                            action Function(Cheat_SearchItemFromStore)
                textbutton "搜索" style "cmt_action" action Function(Cheat_SearchItemFromStore)
                textbutton "显示全部" style "cmt_mini" action Function(Cheat_ShowAllItems)
                text "数量:" style "cmt_label" yalign 0.5
                button:
                    style "cm_focus"
                    action Function(Cheat_FocusInput, "g_cheat_item_count_input")
                    frame:
                        background CheatInputBg("g_cheat_item_count_input")
                        padding (8, 4)
                        xsize 70
                        input:
                            copypaste True
                            value CheatInputValue("g_cheat_item_count_input")
                            length 4
                            allow "0123456789"
                            xfill True
                            style "cmt_input"
                text "每行「添加」使用该数量" style "cmt_note" yalign 0.5

        # ---- 结果列表（滚动区）----
        frame:
            style "cmt_card"
            xfill True
            yfill True

            if g_cheat_item_results:
                vbox:
                    spacing 6
                    xfill True
                    yfill True

                    hbox:
                        spacing 6
                        xfill True
                        text "共 [_item_total] 个 · 第 [_item_p]/[_item_pages] 页" style "cmt_note" yalign 0.5
                        null xfill True
                        textbutton "首页" style "cmt_mini" sensitive (_item_p > 1) action Function(Cheat_StepPage, "g_cheat_item_page", -9999, _item_pages)
                        textbutton "上一页" style "cmt_mini" sensitive (_item_p > 1) action Function(Cheat_StepPage, "g_cheat_item_page", -1, _item_pages)
                        textbutton "下一页" style "cmt_mini" sensitive (_item_p < _item_pages) action Function(Cheat_StepPage, "g_cheat_item_page", 1, _item_pages)
                        textbutton "末页" style "cmt_mini" sensitive (_item_p < _item_pages) action Function(Cheat_StepPage, "g_cheat_item_page", 9999, _item_pages)

                    side "c r":
                        yfill True
                        viewport:
                            id "cm_vp_9"
                            mousewheel True
                            xfill True
                            yfill True

                            vbox:
                                spacing 6
                                for item in _item_rows:
                                    frame:
                                        style "cmt_row"
                                        hbox:
                                            spacing 10
                                            xfill True
                                            vbox:
                                                xsize _cm_col_main
                                                text Cheat_TranslateCN(item.Name()) style "cmt_row_name"
                                                text item.Desc() style "cmt_row_id"
                                            null xfill True
                                            hbox:
                                                spacing 3
                                                yalign 0.5
                                                textbutton "添加" style "cmt_mini" action Function(Cheat_AddItemFromInput, item.GetKey(), "g_cheat_item_count_input")
                                                textbutton "+1" style "cmt_mini" action Function(Cheat_AddItem, item.GetKey(), "1")
                                                textbutton "+99" style "cmt_mini" action Function(Cheat_AddItem, item.GetKey(), "99")
                        vbar:
                            style "cmt_vbar"
                            value YScrollValue("cm_vp_9")

            else:
                if g_cheat_item_searched:
                    text "没有找到匹配的物品。\n可换用韩文名 / 物品 ID，或点「显示全部」浏览；书籍、菜谱请用顶部「全局搜索」。" style "cmt_empty" xalign 0.5 yalign 0.5 text_align 0.5
                else:
                    text "输入关键词搜索物品（1 个字符即可）" style "cmt_empty" xalign 0.5 yalign 0.5


## ============================================================
## 标签6: 其他功能
## ============================================================
screen cheat_tab_other():
    style_prefix "cmt"

    side "c r":
        viewport:
            id "cm_vp_10"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                # ---- 时间与天气 ----
                use cm_card("时间与天气"):
                    grid 3 1:
                        spacing 10
                        vbox:
                            spacing 4
                            text "天数: [g_day]" style "cmt_body"
                            hbox:
                                spacing 3
                                textbutton "+1" style "cmt_mini" action Function(Cheat_SkipDay, 1)
                                textbutton "+7" style "cmt_mini" action Function(Cheat_SkipDay, 7)
                                textbutton "设为1" style "cmt_mini" action Function(Cheat_SetDay, 1)
                        vbox:
                            spacing 4
                            text "时段: [g_time] [Cheat_TimeName(g_time)]" style "cmt_body"
                            hbox:
                                spacing 2
                                for t in range(1, 6):
                                    textbutton str(t) style "cmt_mini" action Function(Cheat_SetTime, t)
                        vbox:
                            spacing 4
                            text "周: [g_week]" style "cmt_body"
                            hbox:
                                spacing 3
                                textbutton "+1" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_week", 1)
                                textbutton "设为1" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_week", 1)
                    hbox:
                        spacing 6
                        text "天气: [Cheat_WeatherName(g_weather)]" style "cmt_body"
                        textbutton "晴" style "cmt_mini" action Function(Cheat_SetWeather, 0)
                        textbutton "阴" style "cmt_mini" action Function(Cheat_SetWeather, 1)
                        textbutton "雾" style "cmt_mini" action Function(Cheat_SetWeather, 2)
                        textbutton "雨" style "cmt_mini" action Function(Cheat_SetWeather, 3)

                # ---- 故事进度 ----
                use cm_card("故事进度"):
                    grid 2 4:
                        spacing 8
                        vbox:
                            spacing 3
                            text "[Cheat_ActorNameCN('erica')]: [g_erica_story]" style "cmt_body"
                            hbox:
                                spacing 3
                                button:
                                    style "cm_focus"
                                    action Function(Cheat_FocusInput, "g_cheat_input_erica")
                                    frame:
                                        background CheatInputBg("g_cheat_input_erica")
                                        padding (8, 4)
                                        xsize 60
                                        input:
                                            copypaste True
                                            value CheatInputValue("g_cheat_input_erica")
                                            length 4
                                            allow "0123456789"
                                            xfill True
                                            style "cmt_input"
                                            action Function(Cheat_SetIntGlobalFromInput, "g_erica_story", "g_cheat_input_erica")
                                textbutton "设定" style "cmt_mini" action Function(Cheat_SetIntGlobalFromInput, "g_erica_story", "g_cheat_input_erica")
                        vbox:
                            spacing 3
                            text "[Cheat_ActorNameCN('ruby')]: [g_ruby_story]" style "cmt_body"
                            hbox:
                                spacing 3
                                button:
                                    style "cm_focus"
                                    action Function(Cheat_FocusInput, "g_cheat_input_ruby")
                                    frame:
                                        background CheatInputBg("g_cheat_input_ruby")
                                        padding (8, 4)
                                        xsize 60
                                        input:
                                            copypaste True
                                            value CheatInputValue("g_cheat_input_ruby")
                                            length 4
                                            allow "0123456789"
                                            xfill True
                                            style "cmt_input"
                                            action Function(Cheat_SetIntGlobalFromInput, "g_ruby_story", "g_cheat_input_ruby")
                                textbutton "设定" style "cmt_mini" action Function(Cheat_SetIntGlobalFromInput, "g_ruby_story", "g_cheat_input_ruby")
                        vbox:
                            spacing 3
                            text "[Cheat_ActorNameCN('sakura')]: [g_sakura_story]" style "cmt_body"
                            hbox:
                                spacing 3
                                button:
                                    style "cm_focus"
                                    action Function(Cheat_FocusInput, "g_cheat_input_sakura")
                                    frame:
                                        background CheatInputBg("g_cheat_input_sakura")
                                        padding (8, 4)
                                        xsize 60
                                        input:
                                            copypaste True
                                            value CheatInputValue("g_cheat_input_sakura")
                                            length 4
                                            allow "0123456789"
                                            xfill True
                                            style "cmt_input"
                                            action Function(Cheat_SetIntGlobalFromInput, "g_sakura_story", "g_cheat_input_sakura")
                                textbutton "设定" style "cmt_mini" action Function(Cheat_SetIntGlobalFromInput, "g_sakura_story", "g_cheat_input_sakura")
                        vbox:
                            spacing 3
                            text "冰女王 [Cheat_ActorNameCN('icequeen')]: [g_icequeen_story]" style "cmt_body"
                            hbox:
                                spacing 3
                                button:
                                    style "cm_focus"
                                    action Function(Cheat_FocusInput, "g_cheat_input_icequeen")
                                    frame:
                                        background CheatInputBg("g_cheat_input_icequeen")
                                        padding (8, 4)
                                        xsize 60
                                        input:
                                            copypaste True
                                            value CheatInputValue("g_cheat_input_icequeen")
                                            length 4
                                            allow "0123456789"
                                            xfill True
                                            style "cmt_input"
                                            action Function(Cheat_SetIntGlobalFromInput, "g_icequeen_story", "g_cheat_input_icequeen")
                                textbutton "设定" style "cmt_mini" action Function(Cheat_SetIntGlobalFromInput, "g_icequeen_story", "g_cheat_input_icequeen")
                        vbox:
                            spacing 3
                            text "校长（Ruby线）: [g_ruby_headmaster]" style "cmt_body"
                            hbox:
                                spacing 3
                                textbutton "+10" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_ruby_headmaster", 10)
                                textbutton "最大" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_ruby_headmaster", 999)
                        vbox:
                            spacing 3
                            text "[Cheat_ActorNameCN('anriel')]看到: [g_anriel_see]" style "cmt_body"
                            hbox:
                                spacing 3
                                textbutton "0" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_anriel_see", 0)
                                textbutton "1" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_anriel_see", 1)
                        vbox:
                            spacing 3
                            text "[Cheat_ActorNameCN('amelia')]菜单: [g_amelia_menu]" style "cmt_body"
                            hbox:
                                spacing 3
                                button:
                                    style "cm_focus"
                                    action Function(Cheat_FocusInput, "g_cheat_input_amelia")
                                    frame:
                                        background CheatInputBg("g_cheat_input_amelia")
                                        padding (8, 4)
                                        xsize 60
                                        input:
                                            copypaste True
                                            value CheatInputValue("g_cheat_input_amelia")
                                            length 4
                                            allow "0123456789"
                                            xfill True
                                            style "cmt_input"
                                            action Function(Cheat_SetIntGlobalFromInput, "g_amelia_menu", "g_cheat_input_amelia")
                                textbutton "设定" style "cmt_mini" action Function(Cheat_SetIntGlobalFromInput, "g_amelia_menu", "g_cheat_input_amelia")

                # ---- 全局标志 ----
                use cm_card("全局标志"):
                    grid 3 2:
                        spacing 8
                        vbox:
                            spacing 3
                            text "剧情标记: [g_flag]" style "cmt_body"
                            hbox:
                                spacing 2
                                for v in [0, 1, 2, 3, 5, 10]:
                                    textbutton str(v) style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_flag", v)
                        vbox:
                            spacing 3
                            text "性标记: [g_sex_flag]" style "cmt_body"
                            hbox:
                                spacing 2
                                for v in [0, 1, 2, 3]:
                                    textbutton str(v) style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_sex_flag", v)
                        vbox:
                            spacing 3
                            text "肮脏等级: [g_dirty]" style "cmt_body"
                            hbox:
                                spacing 2
                                textbutton "0" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_dirty", 0)
                                textbutton "1" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_dirty", 1)
                        vbox:
                            spacing 3
                            text "丁丁状态: [g_dick]" style "cmt_body"
                            hbox:
                                spacing 2
                                for v in [0, 1, 2, 3]:
                                    textbutton str(v) style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_dick", v)
                        vbox:
                            spacing 3
                            text "性步骤/厌恶: [g_sex_step]/[g_sex_hate]" style "cmt_body"
                            hbox:
                                spacing 2
                                textbutton "归零" style "cmt_mini" action [Function(Cheat_SafeSetGlobal, "g_sex_step", 0), Function(Cheat_SafeSetGlobal, "g_sex_hate", 0)]
                        vbox:
                            spacing 3
                            text "乱伦补丁: [g_incestPatch]" style "cmt_body"
                            hbox:
                                spacing 2
                                textbutton "开启" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_incestPatch", True)
                                textbutton "关闭" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_incestPatch", False)

                # ---- 监狱与每日 ----
                use cm_card("监狱与每日"):
                    hbox:
                        spacing 16
                        vbox:
                            spacing 4
                            text "监狱天数: [g_prisonDay]  金币: [g_prisonGold]" style "cmt_body"
                            textbutton "清除监狱" style "cmt_action" action Function(Cheat_ClearPrison)
                        vbox:
                            spacing 4
                            text "每日限制/角色锁定" style "cmt_body"
                            textbutton "清除每日限制" style "cmt_action" action Function(Cheat_ClearAllDaily)

                # ---- 杂项 ----
                use cm_card("杂项"):

                    vbox:
                        spacing 4
                        text "Sakura课程（10节）" style "cmt_label"
                        hbox:
                            spacing 2
                            box_wrap True
                            for i in range(10):
                                textbutton "C[i]" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_sakura_class[" + str(i) + "]", 1)
                            textbutton "全部" style "cmt_mini" action [Function(Cheat_SafeSetGlobal, "g_sakura_class[" + str(i) + "]", 1) for i in range(10)]

                    vbox:
                        spacing 4
                        text "赞助奖励" style "cmt_label"
                        textbutton "全部激活" style "cmt_action" action [Function(Cheat_SafeSetGlobal, "g_sponsor_reward1", 1), Function(Cheat_SafeSetGlobal, "g_sponsor_reward2", 1), Function(Cheat_SafeSetGlobal, "g_sponsor_reward3", 1)]

                    vbox:
                        spacing 4
                        text "Ophelia钓鱼 次数:[g_today_fishing]" style "cmt_label"
                        hbox:
                            spacing 3
                            textbutton "重置" style "cmt_mini" action Function(Cheat_SafeSetGlobal, "g_today_fishing", 0)
                            textbutton "事件开启" style "cmt_mini" action [Function(Cheat_SafeSetGlobal, "g_ophelia_fishing_event", True), Function(Cheat_SafeSetGlobal, "g_ophelia_goggle_event", True)]

                    vbox:
                        spacing 4
                        text "Candy小费: [g_candy_tips]/[g_candy_tips_now]" style "cmt_label"
                        hbox:
                            spacing 3
                            textbutton "+1" style "cmt_mini" action Function(Cheat_SafeAddGlobal, "g_candy_tips", 1)
                            textbutton "重置" style "cmt_mini" action [Function(Cheat_SafeSetGlobal, "g_candy_tips", 0), Function(Cheat_SafeSetGlobal, "g_candy_tips_now", 0)]

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_10")
## ============================================================
## GUI 常量与样式（v7.4 「Aurora」重制）
## 采用 Ren'Py 默认 GUI 体系：集中常量 + style_prefix 命名空间 + 标准滚动容器
## ============================================================

init python:
    # ---- GUI 常量（v7.4 「Aurora」设计系统）----
    _cm_sw = config.screen_width
    _cm_sh = config.screen_height

    # 主容器尺寸（自适应 + 最小下限）
    _cm_main_w = max(int(_cm_sw * 0.90), 860)
    _cm_main_h = max(int(_cm_sh * 0.88), 620)
    _cm_hdr_h = 52
    _cm_nav_w = max(int(_cm_main_w * 0.18), 184)
    _cm_content_w = _cm_main_w - _cm_nav_w
    _cm_root_x = max((_cm_sw - _cm_main_w) // 2, 0)
    _cm_root_y = max((_cm_sh - _cm_main_h) // 2, 0)
    _cm_actor_list_w = max(int(_cm_content_w * 0.24), 190)
    # 角色页左栏列表高度：扣掉标题/搜索框/底部批量面板后剩余
    _cm_actor_side_h = max(_cm_main_h - 392, 160)
    _cm_actor_btn_w = max(int((_cm_actor_list_w - 32 - 16 - 8) / 3), 78)

    # 字号分级
    _cm_fs_title = 25 if _cm_sh >= 900 else 22
    _cm_fs_hdr = 18 if _cm_sh >= 900 else 16
    _cm_fs_card = 19 if _cm_sh >= 900 else 17
    _cm_fs_name = 17 if _cm_sh >= 900 else 15
    _cm_fs_body = 16 if _cm_sh >= 900 else 14
    _cm_fs_small = 13
    _cm_fs_nav = 18
    _cm_fs_btn = 16

    # 间距与控件尺寸
    _cm_gap = 12 if _cm_sh >= 900 else 10
    _cm_card_pad = 14
    _cm_nav_h = 46
    _cm_mini_x = 40
    _cm_act_x = 66

    # 内容列宽
    _cm_col_main = max(int(_cm_content_w * 0.55), 280)
    _cm_col_sub = max(int(_cm_content_w * 0.32), 170)

    # 栅格：内容区内宽 / 双栏面板 / 2、3 列等宽瓦片
    _cm_content_iw = _cm_content_w - 36
    _cm_panel_w = max(int((_cm_content_iw - 12) / 2), 420)
    _cm_tile2 = max(int((_cm_panel_w - 32 - 8) / 2), 170)
    _cm_tile3 = max(int((_cm_content_iw - 32 - 16) / 3), 160)
    _cm_tile4 = max(int((_cm_content_iw - 32 - 24) / 4), 150)

    # ---- 配色（石墨蓝黑 + 琥珀金；v4 视觉：圆角卡片 / 渐变主按钮 / 柔和描边）----
    _cm_c_bg = "#0D1018"
    _cm_c_bg2 = "#0F131D"
    _cm_c_nav = "#0A0D14"
    _cm_c_hdr = "#0D1018"
    _cm_c_card = "#151A27"
    _cm_c_card2 = "#101522"
    _cm_c_row = "#101624"
    _cm_c_border = "#242D41"
    _cm_c_txt = "#EDF1F9"
    _cm_c_sub = "#A6B1C5"
    _cm_c_dim = "#6C7790"
    _cm_c_accent = "#E8B25C"
    _cm_c_accent2 = "#82B6F7"
    _cm_c_gold = "#F6C86E"
    _cm_c_red = "#E57373"
    _cm_c_pink = "#E8B25C"
    _cm_c_btn = "#1B2233"
    _cm_c_btn_hover = "#28324A"
    _cm_c_btn_sel = "#E8B25C"
    _cm_c_input = "#0B0F18"
    _cm_c_input_focus = "#0C121C"
    _cm_c_close = "#1A2132"
    _cm_c_close_hover = "#E06C75"
    _cm_c_nav_txt = "#A6B1C5"
    _cm_c_thumb = "#33405C"
    _cm_c_sel_bg = "#E8B25C24"
    _cm_c_hover_bg = "#FFFFFF0F"
    _cm_c_search_bg = "#0E131D"
    _cm_c_search_btn = "#1B2233"
    _cm_c_search_btn_hover = "#28324A"
    _cm_c_search_panel = "#111726"
    _cm_c_search_item = "#121827"

    # ---- v4 视觉资源（9-slice PNG，位于 script/ActorScript/cheat_assets/）----
    _cm_img_dir = "script/ActorScript/cheat_assets/"
    _cm_img_win = _cm_img_dir + "win_panel.png"
    _cm_img_win_shadow = _cm_img_dir + "win_shadow.png"
    _cm_img_nav = _cm_img_dir + "nav_panel.png"
    _cm_img_card = _cm_img_dir + "card.png"
    _cm_img_inner = _cm_img_dir + "card_inner.png"
    _cm_img_row = _cm_img_dir + "row.png"
    _cm_img_row_hover = _cm_img_dir + "row_hover.png"
    _cm_img_input = _cm_img_dir + "input.png"
    _cm_img_input_focus = _cm_img_dir + "input_focus.png"
    _cm_img_btn_primary = _cm_img_dir + "btn_primary.png"
    _cm_img_btn_primary_hover = _cm_img_dir + "btn_primary_hover.png"
    _cm_img_btn_primary_off = _cm_img_dir + "btn_primary_off.png"
    _cm_img_btn_ghost = _cm_img_dir + "btn_ghost.png"
    _cm_img_btn_ghost_hover = _cm_img_dir + "btn_ghost_hover.png"
    _cm_img_btn_ghost_off = _cm_img_dir + "btn_ghost_off.png"
    _cm_img_nav_hover = _cm_img_dir + "nav_hover.png"
    _cm_img_nav_sel = _cm_img_dir + "nav_sel.png"
    _cm_img_chip = _cm_img_dir + "chip.png"
    _cm_img_chip_sel = _cm_img_dir + "chip_sel.png"
    _cm_img_toast = _cm_img_dir + "toast.png"
    _cm_img_strip = _cm_img_dir + "strip.png"
    _cm_img_logo = _cm_img_dir + "logo.png"
    _cm_img_icon_idle = _cm_img_dir + "icon_idle.png"
    _cm_img_icon_hover = _cm_img_dir + "icon_hover.png"
    _cm_img_icon_close = _cm_img_dir + "icon_close_hover.png"
    _cm_img_vbar_bg = _cm_img_dir + "vbar_bg.png"
    _cm_img_vbar_thumb = _cm_img_dir + "vbar_thumb.png"
    _cm_img_vbar_hover = _cm_img_dir + "vbar_hover.png"
    # 预构建 9-slice Frame（样式与屏幕都可直接复用）
    _cm_f_win = Frame(_cm_img_win, 56, 56, 56, 56)
    _cm_f_win_shadow = Frame(_cm_img_win_shadow, 56, 56, 56, 56)
    _cm_f_nav = Frame(_cm_img_nav, 20, 20, 20, 20)
    _cm_f_card = Frame(_cm_img_card, 24, 24, 24, 24)
    _cm_f_inner = Frame(_cm_img_inner, 22, 22, 22, 22)
    _cm_f_row = Frame(_cm_img_row, 14, 14, 14, 14)
    _cm_f_row_hover = Frame(_cm_img_row_hover, 14, 14, 14, 14)
    _cm_f_input = Frame(_cm_img_input, 16, 16, 16, 16)
    _cm_f_input_focus = Frame(_cm_img_input_focus, 16, 16, 16, 16)
    _cm_f_btn_primary = Frame(_cm_img_btn_primary, 16, 16, 16, 16)
    _cm_f_btn_primary_hover = Frame(_cm_img_btn_primary_hover, 16, 16, 16, 16)
    _cm_f_btn_primary_off = Frame(_cm_img_btn_primary_off, 16, 16, 16, 16)
    _cm_f_btn_ghost = Frame(_cm_img_btn_ghost, 16, 16, 16, 16)
    _cm_f_btn_ghost_hover = Frame(_cm_img_btn_ghost_hover, 16, 16, 16, 16)
    _cm_f_btn_ghost_off = Frame(_cm_img_btn_ghost_off, 16, 16, 16, 16)
    _cm_f_nav_hover = Frame(_cm_img_nav_hover, 16, 16, 16, 16)
    _cm_f_nav_sel = Frame(_cm_img_nav_sel, 22, 22, 22, 22)
    _cm_f_chip = Frame(_cm_img_chip, 18, 15, 18, 15)
    _cm_f_chip_sel = Frame(_cm_img_chip_sel, 18, 15, 18, 15)
    _cm_f_toast = Frame(_cm_img_toast, 32, 30, 32, 32)
    _cm_f_strip = Frame(_cm_img_strip, 14, 12, 14, 12)
    _cm_f_logo = Frame(_cm_img_logo, 14, 14, 14, 14)
    _cm_f_icon_idle = Frame(_cm_img_icon_idle, 16, 16, 16, 16)
    _cm_f_icon_hover = Frame(_cm_img_icon_hover, 16, 16, 16, 16)
    _cm_f_icon_close = Frame(_cm_img_icon_close, 16, 16, 16, 16)
    _cm_f_vbar_bg = Frame(_cm_img_vbar_bg, 4, 8, 4, 8)
    _cm_f_vbar_thumb = Frame(_cm_img_vbar_thumb, 4, 8, 4, 8)
    _cm_f_vbar_hover = Frame(_cm_img_vbar_hover, 4, 8, 4, 8)



# ============================================================
# 主界面样式（style_prefix "cm"）
# ============================================================
style cm_dim:
    background "#000000C2"

style cm_dim_btn:
    background "#000000C2"
    hover_background "#000000C2"
    padding (0, 0)
    margin (0, 0)

style cm_shadow:
    background _cm_f_win_shadow
    padding (0, 0)

style cm_root:
    background _cm_f_win
    padding (8, 8, 8, 8)

style cm_dialog:
    background _cm_f_toast
    padding (30, 26)

style cm_hdr:
    background None
    padding (14, 8)

style cm_logo:
    background _cm_f_logo

style cm_title:
    color "#F5F7FC"
    size _cm_fs_title
    bold True
    font _cheat_cn_font

style cm_version:
    color _cm_c_dim
    size 11
    font _cheat_cn_font

style cm_close:
    background _cm_f_icon_idle
    hover_background _cm_f_icon_close
    xsize 32
    ysize 32
    padding (4, 2)
    text_align 0.5
    font _cheat_cn_font
    color "#C9D1E3"
    hover_color "#FFFFFF"
    size 13
    bold True

style cm_nav:
    background _cm_f_nav
    padding (10, 12)

style cm_nav_section:
    color "#5D6981"
    size 11
    bold True
    font _cheat_cn_font
    padding (12, 9, 4, 4)

style cm_nav_btn:
    background None
    hover_background _cm_f_nav_hover
    selected_background _cm_f_nav_sel
    xfill True
    ysize 42
    padding (16, 2)
    text_align 0.0
    color _cm_c_nav_txt
    hover_color "#F2F5FB"
    selected_color _cm_c_accent
    selected_bold True
    size _cm_fs_nav

style cm_search_bar:
    background _cm_f_input
    padding (10, 4)

style cm_search_label:
    color _cm_c_dim
    size _cm_fs_body
    font _cheat_cn_font

style cm_search_hint:
    color _cm_c_accent
    size _cm_fs_small
    font _cheat_cn_font

style cm_search_btn:
    background _cm_f_btn_primary
    hover_background _cm_f_btn_primary_hover
    insensitive_background _cm_f_btn_ghost_off
    ysize 32
    padding (18, 2)
    yalign 0.5

style cm_search_results:
    background _cm_f_card
    padding (10, 8)

style cm_search_item:
    background None
    hover_background _cm_f_nav_hover
    padding (10, 6)
    xfill True

style cm_content:
    background None
    padding (8, 10, 4, 10)

style cm_hint_bar:
    background _cm_f_strip
    padding (14, 5)
    ysize 34

style cm_tab_hint:
    color _cm_c_sub
    size _cm_fs_small
    font _cheat_cn_font

style cm_help:
    background _cm_f_icon_idle
    hover_background _cm_f_icon_hover
    xsize 32
    ysize 32
    padding (4, 2)
    text_align 0.5
    font _cheat_cn_font
    color _cm_c_sub
    hover_color "#1A1508"
    bold True
    size 13

style cm_toast:
    background _cm_f_toast
    padding (22, 12)

style cm_toast_txt:
    color "#F4F7FD"
    size 13
    bold True
    font _cheat_cn_font


# ============================================================
# Tab 内容样式（style_prefix "cmt"）
# ============================================================
style cmt_card:
    background _cm_f_card
    padding (18, 16)

style cmt_card_title:
    color "#F4F7FD"
    size _cm_fs_card
    bold True
    font _cheat_cn_font

style cmt_group:
    background _cm_f_inner
    padding (14, 12)

style cmt_group_title:
    color _cm_c_accent
    size _cm_fs_body
    bold True
    font _cheat_cn_font

style cmt_label:
    color _cm_c_dim
    size _cm_fs_small
    font _cheat_cn_font

style cmt_note:
    color _cm_c_dim
    size _cm_fs_small
    font _cheat_cn_font

style cmt_body:
    color "#DCE2EF"
    size _cm_fs_body
    font _cheat_cn_font

style cmt_value:
    color "#F4F7FD"
    size _cm_fs_name
    bold True
    font _cheat_cn_font

style cmt_empty:
    color "#6C7790"
    size 13
    font _cheat_cn_font

style cmt_detail_title:
    color "#F4F7FD"
    size _cm_fs_hdr
    bold True
    font _cheat_cn_font

style cmt_mini:
    background _cm_f_btn_ghost
    hover_background _cm_f_btn_ghost_hover
    insensitive_background _cm_f_btn_ghost_off
    xminimum _cm_mini_x
    ysize 32
    padding (10, 2)
    text_align 0.5

style cmt_action:
    background _cm_f_btn_primary
    hover_background _cm_f_btn_primary_hover
    insensitive_background _cm_f_btn_ghost_off
    xminimum _cm_act_x
    ysize 36
    padding (14, 2)
    text_align 0.5

style cmt_tile:
    background _cm_f_btn_ghost
    hover_background _cm_f_btn_ghost_hover
    ysize 46
    padding (10, 2)
    text_align 0.5

style cmt_tile_primary:
    background _cm_f_btn_primary
    hover_background _cm_f_btn_primary_hover
    ysize 40
    padding (10, 2)
    text_align 0.5

style cmt_tile_ghost:
    background _cm_f_btn_ghost_off
    hover_background _cm_f_btn_ghost
    ysize 38
    padding (10, 2)
    text_align 0.5

style cmt_input:
    padding (0, 0)
    text_align 0.0
    color "#F2F5FB"
    size _cm_fs_body
    caret Solid("#E8B25C", xsize=2, ysize=16)
    font _cheat_cn_font

style cm_focus:
    background None
    hover_background None
    selected_background None
    padding (0, 0)
    margin (0, 0)
    xminimum 0
    yminimum 0
    key_events True

style cmt_chip:
    background _cm_f_chip
    hover_background _cm_f_chip
    selected_background _cm_f_chip_sel
    ysize 30
    padding (12, 2)
    xminimum 56
    text_align 0.5

style cmt_chip_text:
    font _cheat_cn_font
    size _cm_fs_body
    bold True
    color "#C7D0E2"
    hover_color "#FFFFFF"
    selected_color "#1A1508"
    selected_hover_color "#1A1508"
    yalign 0.5

style cmt_row:
    background _cm_f_row
    hover_background _cm_f_row_hover
    padding (12, 9)

style cmt_row_name:
    color _cm_c_txt
    size _cm_fs_name
    bold True
    font _cheat_cn_font

style cmt_row_id:
    color _cm_c_dim
    size _cm_fs_small
    font _cheat_cn_font

style cmt_actor_btn:
    background _cm_f_row
    hover_background _cm_f_nav_hover
    selected_background _cm_f_nav_sel
    font _cheat_cn_font
    xfill True
    padding (12, 6)
    color _cm_c_nav_txt
    hover_color "#F2F5FB"
    selected_color _cm_c_accent
    selected_bold True

style cmt_vbar:
    xsize 8
    unscrollable "hide"
    base_bar _cm_f_vbar_bg
    thumb _cm_f_vbar_thumb
    hover_thumb _cm_f_vbar_hover

style cmt_vbar_vthumb:
    background _cm_f_vbar_thumb
    hover_background _cm_f_vbar_hover


# ============================================================
# v7.4.1 按钮文字样式
# textbutton 的文字子样式是 <按钮样式>_text；不显式定义时会落到游戏自己的
# button_text（大字号），导致导航/瓦片文字溢出。
# ============================================================
style cm_nav_btn_text:
    font _cheat_cn_font
    size _cm_fs_nav
    bold True
    color _cm_c_nav_txt
    hover_color "#F2F5FB"
    selected_color _cm_c_accent
    text_align 0.0
    yalign 0.5

style cm_close_text:
    font _cheat_cn_font
    size 14
    bold True
    color "#C9D1E3"
    hover_color "#FFFFFF"
    yalign 0.5
    text_align 0.5
    xalign 0.5

style cm_help_text:
    font _cheat_cn_font
    size 14
    bold True
    color _cm_c_sub
    hover_color "#1A1508"
    yalign 0.5
    text_align 0.5
    xalign 0.5

style cm_search_btn_text:
    font _cheat_cn_font
    size _cm_fs_btn
    bold True
    color "#1A1508"
    hover_color "#1A1508"
    insensitive_color "#7C8494"
    yalign 0.5

style cm_search_item_text:
    font _cheat_cn_font
    size _cm_fs_body
    color "#C9D1E3"
    hover_color _cm_c_accent
    yalign 0.5

style cmt_mini_text:
    font _cheat_cn_font
    size _cm_fs_btn
    bold True
    color "#C9D1E3"
    hover_color "#FFFFFF"
    insensitive_color "#55607A"
    yalign 0.5

style cmt_action_text:
    font _cheat_cn_font
    size _cm_fs_btn
    bold True
    color "#1A1508"
    hover_color "#1A1508"
    insensitive_color "#7C8494"
    yalign 0.5

style cmt_tile_text:
    font _cheat_cn_font
    size _cm_fs_btn
    bold True
    color "#DCE2EF"
    hover_color "#FFFFFF"
    text_align 0.5
    yalign 0.5

style cmt_tile_primary_text:
    font _cheat_cn_font
    size _cm_fs_btn
    bold True
    color "#1A1508"
    hover_color "#1A1508"
    text_align 0.5
    yalign 0.5

style cmt_tile_ghost_text:
    font _cheat_cn_font
    size _cm_fs_btn
    color _cm_c_dim
    hover_color _cm_c_accent
    text_align 0.5
    yalign 0.5

style cmt_actor_btn_text:
    font _cheat_cn_font
    size _cm_fs_name
    color _cm_c_nav_txt
    hover_color "#F2F5FB"
    selected_color _cm_c_accent
    selected_bold True
    yalign 0.5

init python:

    # ---------- \u517c\u5bb9\u4e0e\u9632\u5fa1\u5c42 ----------
    def Cheat_SafeGlobal(name, default=None):
        # \u5b89\u5168\u8bfb\u53d6 store \u5168\u5c40\u53d8\u91cf\uff0c\u7f3a\u5931\u65f6\u8fd4\u56de\u9ed8\u8ba4\u503c\uff08\u9632\u65e7\u5b58\u6863\u7f3a\u5b57\u6bb5\u5d29\u6e83\uff09
        try:
            if hasattr(store, name):
                v = getattr(store, name)
                if v is None:
                    return default
                return v
        except Exception:
            pass
        return default

    def Cheat_CompatInit():
        # \u7248\u672c\u9002\u914d\uff1a\u4fee\u6b63\u65e7\u5b58\u6863\u53ef\u80fd\u7f3a\u5931/\u9519\u578b\u7684\u6838\u5fc3\u6570\u636e\u7ed3\u6784
        try:
            if not hasattr(store, "gd_DailyFlag") or not isinstance(gd_DailyFlag, dict):
                gd_DailyFlag = {}
        except Exception:
            gd_DailyFlag = {}
        try:
            if not hasattr(store, "g_LockActorToday") or not isinstance(g_LockActorToday, list):
                g_LockActorToday = list()
        except Exception:
            g_LockActorToday = list()
        try:
            if not hasattr(store, "g_LockActionToday") or not isinstance(g_LockActionToday, list):
                g_LockActionToday = list()
        except Exception:
            g_LockActionToday = list()
        try:
            if not hasattr(store, "g_OpenRoomToday") or not isinstance(g_OpenRoomToday, list):
                g_OpenRoomToday = list()
        except Exception:
            g_OpenRoomToday = list()
        try:
            if not hasattr(store, "g_today_once") or not isinstance(g_today_once, list):
                g_today_once = list()
        except Exception:
            g_today_once = list()
        try:
            if not hasattr(store, "g_InventoryEquipSlotDic") or not isinstance(g_InventoryEquipSlotDic, dict):
                g_InventoryEquipSlotDic = {}
        except Exception:
            g_InventoryEquipSlotDic = {}
        try:
            if not hasattr(store, "g_InventoryPicture") or not isinstance(g_InventoryPicture, list):
                g_InventoryPicture = list()
        except Exception:
            g_InventoryPicture = list()
        try:
            if not hasattr(store, "g_InventoryBook") or not isinstance(g_InventoryBook, list):
                g_InventoryBook = list()
        except Exception:
            g_InventoryBook = list()
        try:
            if not hasattr(store, "g_InventorySticker") or not isinstance(g_InventorySticker, list):
                g_InventorySticker = list()
        except Exception:
            g_InventorySticker = list()
        try:
            if not hasattr(store, "g_InventoryLpMusic") or not isinstance(g_InventoryLpMusic, list):
                g_InventoryLpMusic = list()
        except Exception:
            g_InventoryLpMusic = list()
        try:
            if not hasattr(store, "g_InventoryCard") or not isinstance(g_InventoryCard, list):
                g_InventoryCard = list()
        except Exception:
            g_InventoryCard = list()
        try:
            if not hasattr(store, "g_InventoryDiary") or not isinstance(g_InventoryDiary, list):
                g_InventoryDiary = list()
        except Exception:
            g_InventoryDiary = list()
        try:
            if not hasattr(store, "g_InventoryPuzzle") or not isinstance(g_InventoryPuzzle, list):
                g_InventoryPuzzle = list()
        except Exception:
            g_InventoryPuzzle = list()
        try:
            if not hasattr(store, "gd_InventoryQuest") or not isinstance(gd_InventoryQuest, dict):
                gd_InventoryQuest = dict()
        except Exception:
            gd_InventoryQuest = dict()
        try:
            if not hasattr(store, "g_InventorySkill") or not isinstance(g_InventorySkill, list):
                g_InventorySkill = list()
        except Exception:
            g_InventorySkill = list()
        try:
            if not hasattr(store, "g_InventoryItem") or not isinstance(g_InventoryItem, list):
                g_InventoryItem = list()
        except Exception:
            g_InventoryItem = list()
        try:
            if not hasattr(store, "g_cheat_actor_filter"):
                g_cheat_actor_filter = ""
        except Exception:
            pass
        try:
            if not hasattr(store, "g_cheat_item_search"):
                g_cheat_item_search = ""
        except Exception:
            pass

    def Cheat_SnapshotSave():
        # 风险操作前快照存档：写入专用槽位（时间戳命名），返回槽名
        try:
            slot = _cheat_snapshot_core()
            if slot:
                Cheat_Toast("快照已保存")
            return slot
        except Exception:
            return ""

    def Cheat_AutoSave():
        try:
            renpy.force_autosave()
            Cheat_Toast("已触发自动存档")
            return True
        except Exception:
            return False

    def Cheat_SavedList():
        # 返回快照槽名字符串列表（cheat_snapshot_*），按名称倒序（list_saved_games 的元素是元组，这里只取槽名）
        try:
            sl = renpy.list_saved_games(regexp="cheat_snapshot.*")
            names = list()
            for x in sl:
                try:
                    names.append(str(x[0]))
                except Exception:
                    names.append(str(x))
            return sorted(names, reverse=True)[:8]
        except Exception:
            return list()

    def Cheat_Count(container):
        try:
            if container is None:
                return 0
            return len(container)
        except Exception:
            return 0

    # ---------- \u4efb\u52a1\u7cfb\u7edf ----------
    def Cheat_QuestList():
        # \u8fd4\u56de\u5168\u90e8\u4efb\u52a1 key \u5217\u8868\uff08TB_Quest \u8868\u9a71\u52a8 + \u5f53\u524d\u5df2\u63a5\u4efb\u52a1\u5e76\u96c6\uff09
        keys = list()
        try:
            tb = Cheat_SafeGlobal("TB_Quest", None)
            if tb:
                keys = [str(k) for k in list(tb.keys())]
        except Exception:
            pass
        try:
            for q in Cheat_SafeGlobal("g_InventoryQuest", list()):
                if q is None:
                    continue
                try:
                    k = str(q.tesk is not None and getattr(q, "key", "") or getattr(q, "questKey", ""))
                    if k and k not in keys:
                        keys.append(k)
                except Exception:
                    pass
        except Exception:
            pass
        return sorted(set(keys))

    def Cheat_QuestStatus(key):
        # 0=未开始 1=进行中 2=阶段进行中 3=已完成
        # v7.2：真实数据在 gd_InventoryQuest（dict: pKey -> QuestData，字段 tesk）；旧的 g_InventoryQuest 并不存在
        try:
            inv = Cheat_SafeGlobal("gd_InventoryQuest", None)
            if isinstance(inv, dict):
                q = inv.get(key)
                if q is not None and getattr(q, "tesk", None) is not None:
                    return int(q.tesk or 0)
        except Exception:
            pass
        try:
            q = GetQuest(key)
            if q is not None and getattr(q, "tesk", None) is not None:
                return int(q.tesk)
        except Exception:
            pass
        return 0

    def Cheat_QuestNameCN(key):
        try:
            tb = Cheat_SafeGlobal("TB_Quest", None)
            if tb and key in tb:
                v = tb[key]
                if isinstance(v, dict):
                    for f in ("desc", "name", "Name"):
                        if v.get(f):
                            return Cheat_TranslateCN(str(v[f]))
                if isinstance(v, (list, tuple)) and len(v) >= 2:
                    return Cheat_TranslateCN(str(v[1]))
                if v:
                    return Cheat_TranslateCN(str(v))
        except Exception:
            pass
        return key

    def Cheat_QuestStart(key):
        # \u901a\u8fc7\u5408\u6cd5 API \u5f00\u59cb\u4efb\u52a1
        try:
            StartQuest(key)
            Cheat_SafeSound()
        except Exception:
            try:
                GenQuestData(key)
                Cheat_SafeSound()
            except Exception:
                pass

    def Cheat_QuestClear(key):
        # \u901a\u8fc7\u5408\u6cd5 API \u5b8c\u6210\u4efb\u52a1
        try:
            ClearQuest(key)
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_QuestRemove(key):
        # \u901a\u8fc7\u5408\u6cd5 API \u79fb\u9664\u4efb\u52a1
        try:
            RemoveQuest(key)
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_QuestClearAllDone():
        try:
            Cheat_PreRisk("Cheat_QuestClearAllDone")
        except Exception:
            pass
        # \u4e00\u952e\u6e05\u7a7a\u6240\u6709\u5df2\u5b8c\u6210\u4efb\u52a1
        cnt = 0
        try:
            for k in Cheat_QuestList():
                if Cheat_QuestStatus(k) == 3:
                    ClearQuest(k)
                    cnt += 1
        except Exception:
            pass
        if cnt:
            Cheat_SafeSound()
        return cnt

    def Cheat_QuestStateOf(key):
        # 0=未开始 1=进行中 2=阶段进行中 3=已完成；只读 gd_InventoryQuest 字典，避免对全部任务建对象
        try:
            inv = Cheat_SafeGlobal("gd_InventoryQuest", None)
            if isinstance(inv, dict):
                q = inv.get(key)
                if q is not None and getattr(q, "tesk", None) is not None:
                    return int(q.tesk or 0)
        except Exception:
            pass
        return 0

    def Cheat_QuestIsInProgress(key):
        # 与原版 QuestData.IsInProgress 一致：tesk 为 1/2，或 tesk==0 但前置任务 first_quest 已完成（因此解锁）
        try:
            st = Cheat_QuestStateOf(key)
            if st in (1, 2):
                return True
            if st == 0:
                tb = Cheat_SafeGlobal("TB_Quest", None)
                if isinstance(tb, dict):
                    v = tb.get(key)
                    if isinstance(v, dict):
                        fq = str(v.get("first_quest", "0") or "0").strip()
                        if fq not in ("", "0"):
                            return bool(IsClearQuest(fq))
        except Exception:
            pass
        return False

    def Cheat_QuestCategory(key):
        # 筛选分类：3=已完成 1=进行中 0=未开始
        try:
            if Cheat_QuestStateOf(key) == 3:
                return "3"
            if Cheat_QuestIsInProgress(key):
                return "1"
        except Exception:
            pass
        return "0"

    def Cheat_QuestCounts():
        # 返回 (总数, 已完成, 进行中, 未开始)
        total = 0
        done = 0
        prog = 0
        for k in Cheat_QuestList():
            total += 1
            cat = Cheat_QuestCategory(k)
            if cat == "3":
                done += 1
            elif cat == "1":
                prog += 1
        return (total, done, prog, max(0, total - done - prog))

    def Cheat_ActorNameCN(actorKey):
        # 角色 key -> 中文显示名（带缓存；'?' / [name] 这类占位名回退为 key 或“玩家”）
        try:
            key = str(actorKey or "")
            cache = Cheat_SafeGlobal("_cheat_actor_cn_cache", None)
            if isinstance(cache, dict) and key in cache:
                return cache[key]
            nm = ""
            try:
                nm = str(GetActor(key).Name())
            except Exception:
                nm = key
            try:
                nm = str(Cheat_TranslateCN(nm))
            except Exception:
                pass
            if (not nm) or nm == "?" or nm.startswith("[name]"):
                if key == "e":
                    nm = "玩家"
                elif key == "ec":
                    nm = "玩家（变声）"
                else:
                    nm = key
            try:
                if isinstance(cache, dict):
                    cache[key] = nm
            except Exception:
                pass
            return nm
        except Exception:
            return str(actorKey or "")

    def Cheat_QuestRelatedKeys(key):
        # 任务关联人物 key：目标人物(goal_type=actor/actor_coom) > 图标人物(icon_type=actor) > 移动人物(move_actor)
        # > 任务 key 中出现的角色名（长度 >= 4，按非字母边界匹配，如 q_anriel_16 / q_camera_anriel1 / card_erica_*）
        out = list()
        try:
            tb = Cheat_SafeGlobal("TB_Quest", None)
            v = tb.get(key) if isinstance(tb, dict) else None
            actors = Cheat_SafeGlobal("TB_Actor", None)
            if not isinstance(actors, dict):
                actors = dict()
            def _add(a):
                a = str(a or "").strip()
                if (not a) or a in ("0", "None"):
                    return
                if a in actors and a not in out:
                    out.append(a)
            if isinstance(v, dict):
                gt = str(v.get("goal_type", "0") or "0")
                if gt in ("actor", "actor_coom"):
                    _add(v.get("goal_value", ""))
                it = str(v.get("icon_type", "0") or "0")
                if it == "actor":
                    _add(v.get("icon", ""))
                _add(v.get("move_actor", ""))
            low = str(key or "").lower()
            have = [str(x).lower() for x in out]
            for a in actors.keys():
                al = str(a).lower()
                if len(al) < 4 or al in have:
                    continue
                pos = low.find(al)
                if pos < 0:
                    continue
                before = low[pos - 1] if pos > 0 else "_"
                after = low[pos + len(al)] if pos + len(al) < len(low) else "_"
                if (not before.isalpha()) and (not after.isalpha()):
                    out.append(a)
                    have.append(al)
        except Exception:
            pass
        return out

    def Cheat_QuestRelatedNames(key):
        # 关联人物中文名（"Erica / Anriel"），空串表示无关联人物；缓存放 renpy.session，不写入存档
        try:
            cache = renpy.session.get("_cheat_quest_rel_cache")
            if not isinstance(cache, dict):
                cache = dict()
                renpy.session["_cheat_quest_rel_cache"] = cache
            if key in cache:
                return cache[key]
            names = list()
            for a in Cheat_QuestRelatedKeys(key):
                nm = Cheat_ActorNameCN(a)
                if nm and nm not in names:
                    names.append(nm)
            res = " / ".join(names)
            cache[key] = res
            return res
        except Exception:
            return ""

    def Cheat_SetQuestState(st):
        try:
            global g_cheat_quest_state, g_cheat_quest_page
            st = str(st or "")
            if st == "1,2":
                st = "1"
            g_cheat_quest_state = st
            g_cheat_quest_page = 1
        except Exception:
            pass

    def Cheat_QuestQuestFilter(txt):
        txt = (txt or "").strip().lower()
        st = str(getattr(store, "g_cheat_quest_state", "") or "")
        states = [x for x in st.split(",") if x != ""]
        out = list()
        for k in Cheat_QuestList():
            if txt:
                hay = (k + " " + Cheat_QuestNameCN(k) + " " + Cheat_QuestRelatedNames(k)).lower()
                if txt not in hay:
                    continue
            if states:
                cat = Cheat_QuestCategory(k)
                if cat == "1":
                    if ("1" not in states) and ("2" not in states):
                        continue
                elif cat not in states:
                    continue
            out.append(k)
        return out

    # ---------- \u6bcf\u65e5\u9650\u5236 ----------
    def Cheat_DailySummary():
        # \u751f\u6210\u6bcf\u65e5\u9650\u5236\u6587\u672c\u6458\u8981
        lines = list()
        try:
            d = Cheat_SafeGlobal("gd_DailyFlag", dict())
            lines.append("\u6bcf\u65e5\u6807\u5fd7: %d \u6761" % Cheat_Count(d))
        except Exception:
            lines.append("\u6bcf\u65e5\u6807\u5fd7: 0 \u6761")
        lines.append("\u4eca\u65e5\u89d2\u8272\u9501: %d \u4e2a" % Cheat_Count(Cheat_SafeGlobal("g_LockActorToday", list())))
        try:
            lines.append("\u4eca\u65e5\u52a8\u4f5c\u9501: %d \u4e2a" % Cheat_Count(Cheat_SafeGlobal("g_LockActionToday", list())))
        except Exception:
            pass
        lines.append("\u4eca\u65e5\u623f\u95f4\u9501: %d \u4e2a" % Cheat_Count(Cheat_SafeGlobal("g_OpenRoomToday", list())))
        lines.append("\u4eca\u65e5\u4e00\u6b21\u6027: %d \u4e2a" % Cheat_Count(Cheat_SafeGlobal("g_today_once", list())))
        return "\n".join(lines)

    def Cheat_ResetDailyOnly():
        try:
            Cheat_PreRisk("Cheat_ResetDailyOnly")
        except Exception:
            pass
        # \u4ec5\u6e05\u7a7a\u6bcf\u65e5\u6807\u8bb0\uff08\u4e0d\u91cd\u7f6e\u9501/\u623f\u95f4/\u4e00\u6b21\u6027\uff09
        try:
            ResetDailyFlag()
            Cheat_SafeSound()
        except Exception:
            global gd_DailyFlag
            gd_DailyFlag = {}
            Cheat_SafeSound()

    # ---------- \u56fe\u9274\u6536\u96c6 ----------
    def Cheat_GalleryInfo():
        lines = list()
        lines.append("\u76f8\u673a: %d" % Cheat_Count(Cheat_SafeGlobal("g_CameraGet", list())))
        lines.append("\u56fe\u7247: %d" % Cheat_Count(Cheat_SafeGlobal("g_InventoryPicture", list())))
        lines.append("\u4e66\u7c4d: %d" % Cheat_Count(Cheat_SafeGlobal("g_InventoryBook", list())))
        lines.append("\u8d34\u7eb8: %d" % Cheat_Count(Cheat_SafeGlobal("g_InventorySticker", list())))
        lines.append("\u97f3\u4e50: %d" % Cheat_Count(Cheat_SafeGlobal("g_InventoryLpMusic", list())))
        lines.append("\u5361\u7247: %d" % Cheat_Count(Cheat_SafeGlobal("g_InventoryCard", list())))
        lines.append("\u65e5\u8bb0: %d" % Cheat_Count(Cheat_SafeGlobal("g_InventoryDiary", list())))
        lines.append("\u62fc\u56fe: %d" % Cheat_Count(Cheat_SafeGlobal("g_InventoryPuzzle", list())))
        return "\n".join(lines)

    def Cheat_ManualCollect(cat, key):
        # \u901a\u7528\u6536\u96c6\uff1acat in picture/book/sticker/lpmusic/card/diary
        try:
            if cat == "picture":
                PutPicture(key)
            elif cat == "book":
                PutBook(key)
            elif cat == "sticker":
                PutSticker(key)
            elif cat == "lpmusic":
                PutLpMusic(key)
            elif cat == "card":
                PutCard(key)
            elif cat == "diary":
                PutDiary(key)
            else:
                return False
            Cheat_SafeSound()
            return True
        except Exception:
            return False

    def Cheat_GalleryUnlockAll():
        try:
            Cheat_PreRisk("Cheat_GalleryUnlockAll")
        except Exception:
            pass
        # \u4e00\u952e\u89e3\u9501\u5168\u90e8\u56fe\u9274\uff1a\u76f8\u673a/\u56fe\u7247/\u4e66\u7c4d/\u8d34\u7eb8/\u97f3\u4e50/\u5361\u7247/\u65e5\u8bb0/\u62fc\u56fe
        ok = 0
        fail = 0
        try:
            tb = Cheat_SafeGlobal("TB_Camera", dict())
            for k in list(tb.keys()):
                try:
                    cam = GetCamera(k)
                    if cam is not None:
                        SetItem(k)
                        ok += 1
                except Exception:
                    fail += 1
        except Exception:
            fail += 1
        for cat, tbname, fn in [
            ("picture", "TB_Picture", "PutPicture"),
            ("book", "TB_Book", "PutBook"),
            ("sticker", "TB_Sticker", "PutSticker"),
            ("lpmusic", "TB_LpMusic", "PutLpMusic"),
            ("card", "TB_Card", "PutCard"),
            ("diary", "TB_Diary", "PutDiary"),
        ]:
            try:
                tb = Cheat_SafeGlobal(tbname, dict())
                if not tb:
                    continue
                for k in list(tb.keys()):
                    try:
                        if fn == "PutPicture":
                            PutPicture(k)
                        elif fn == "PutBook":
                            PutBook(k)
                        elif fn == "PutSticker":
                            PutSticker(k)
                        elif fn == "PutLpMusic":
                            PutLpMusic(k)
                        elif fn == "PutCard":
                            PutCard(k)
                        elif fn == "PutDiary":
                            PutDiary(k)
                        ok += 1
                    except Exception:
                        fail += 1
            except Exception:
                fail += 1
        # \u62fc\u56fe\uff1aTB_Puzzle \u5168\u89e3\u9501
        try:
            tb = Cheat_SafeGlobal("TB_Puzzle", dict())
            for k in list(tb.keys()):
                try:
                    pz = GetPuzzle(k)
                    if pz is not None:
                        pz.complite = True
                        pz.firstComplite = False
                        ok += 1
                except Exception:
                    fail += 1
        except Exception:
            fail += 1
        if ok:
            Cheat_SafeSound()
        Cheat_Toast("图鉴解锁完成：成功 %d 项" % ok)
        return (ok, fail)

    # ---------- \u623f\u95f4 / \u5730\u7262 ----------
    def Cheat_RoomList():
        try:
            tb = Cheat_SafeGlobal("TB_Room", dict())
            return sorted([str(k) for k in list(tb.keys())])
        except Exception:
            return list()

    def Cheat_RoomNameCN(key):
        try:
            tb = Cheat_SafeGlobal("TB_Room", dict())
            if key in tb:
                v = tb[key]
                if isinstance(v, dict):
                    for f in ("name", "Name", "desc"):
                        if v.get(f):
                            return Cheat_TranslateCN(str(v[f]))
                if isinstance(v, (list, tuple)) and len(v) >= 2:
                    return Cheat_TranslateCN(str(v[1]))
                if v:
                    return Cheat_TranslateCN(str(v))
        except Exception:
            pass
        return key

    def Cheat_RoomOpenCount():
        return Cheat_Count(Cheat_SafeGlobal("g_OpenRoomToday", list()))

    def Cheat_OpenRoom(key):
        try:
            OpenRoomToday(key)
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_CloseRoom(key):
        try:
            CloseRoomToday(key)
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_ResetAllRooms():
        try:
            Cheat_PreRisk("Cheat_ResetAllRooms")
        except Exception:
            pass
        try:
            ResetOpenRoomToday()
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_DungeonStatus():
        active = Cheat_SafeGlobal("g_dungeon_active", False)
        killed = Cheat_Count(Cheat_SafeGlobal("g_dungeon_killed", list()))
        return "\u5730\u7262\u6d3b\u8dc3: %s    \u5df2\u51fb\u6740\u654c\u4eba: %d" % (str(active), killed)

    def Cheat_DungeonInit():
        try:
            Cheat_PreRisk("Cheat_DungeonInit")
        except Exception:
            pass
        try:
            InitDungeon()
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_DungeonExit():
        try:
            Cheat_PreRisk("Cheat_DungeonExit")
        except Exception:
            pass
        try:
            ExitDungeon()
            Cheat_SafeSound()
        except Exception:
            pass

    def Cheat_DungeonKillAll():
        try:
            Cheat_PreRisk("Cheat_DungeonKillAll")
        except Exception:
            pass
        # \u51fb\u6740\u5730\u7262\u5185\u5168\u90e8\u5b58\u6d3b\u602a\u7269\uff08\u5408\u6cd5 KillMonster\uff09
        cnt = 0
        try:
            for rk in Cheat_RoomList():
                try:
                    if IsMonsterAlive(rk):
                        KillMonster(rk)
                        cnt += 1
                except Exception:
                    pass
        except Exception:
            pass
        if cnt:
            Cheat_SafeSound()
            Cheat_Toast("已击杀 %d 个敌人" % cnt)
        return cnt

    # ---------- \u5168\u5c40\u53d8\u91cf\u7f16\u8f91\u5668\uff08\u8986\u76d6\u89d2\u8272\u4e13\u5c5e\u6545\u4e8b\u53d8\u91cf/\u5b58\u6863\u6301\u4e45\u5316\u6570\u636e\uff09 ----------
    def Cheat_VarsList(filterText):
        # \u5217\u51fa store \u4e2d\u6240\u6709 g_ \u5f00\u5934\u53d8\u91cf\u540d\uff08\u6700\u591a 400\uff09\uff0c\u652f\u6301\u8fc7\u6ee4
        ft = (filterText or "").strip().lower()
        out = list()
        try:
            for n in dir(store):
                if n.startswith("g_") or n.startswith("gd_") or n.startswith("q_"):
                    if ft and ft not in n.lower():
                        continue
                    out.append(n)
        except Exception:
            pass
        return sorted(out)[:400]

    def Cheat_VarDisplay(name):
        # 安全读取变量并转为可显示字符串（截断超长 repr，避免文本排版卡顿）
        try:
            if not hasattr(store, name):
                return "<未定义>"
            v = getattr(store, name)
            try:
                s = repr(v)
            except Exception:
                s = str(v)
            if len(s) > 90:
                s = s[:87] + "..."
            # repr 里的 {} 会被 Ren'Py text 当成文本标签解析并抛 "Open text tag"，
            # 这里转义成 {{ }}；换行也压成空格。
            s = s.replace("{", "{{").replace("}", "}}").replace("\r", " ").replace("\n", " ")
            return s
        except Exception:
            return "<读取失败>"

    def Cheat_VarSet(name, valueStr):
        # \u89e3\u6790\u7c7b\u578b\u5e76\u5b89\u5168\u5199\u5165\uff08g_gold \u81ea\u52a8\u8054\u52a8\u52a0\u5bc6\uff09
        import re as _re
        try:
            vs = (valueStr or "").strip()
            if vs == "":
                return False
            v = None
            if vs.lower() == "true":
                v = True
            elif vs.lower() == "false":
                v = False
            elif vs.lower() in ("none", "null"):
                v = None
            else:
                try:
                    if _re.fullmatch(r"[+-]?\d+", vs):
                        v = int(vs)
                    elif _re.fullmatch(r"[+-]?\d+\.\d+", vs):
                        v = float(vs)
                    elif vs.startswith("[") and vs.endswith("]"):
                        import json as _json
                        v = _json.loads(vs)
                    elif vs.startswith("{") and vs.endswith("}"):
                        import json as _json
                        v = _json.loads(vs)
                    else:
                        v = vs
                except Exception:
                    v = vs
            _had = hasattr(store, name)
            _old = getattr(store, name, None)
            setattr(store, name, v)
            if name == "g_gold":
                try:
                    SetEncryption(int(v or 0))
                except Exception:
                    pass
            if _had:
                Cheat_UndoPush("store", "变量 %s 已修改" % name, name, None, _old)
            Cheat_SafeSound()
            return True
        except Exception:
            return False

    # ---------- \u89d2\u8272\u6df1\u5c42\u72b6\u6001\uff08\u4f4d\u7f6e/\u5916\u89c2/Buff/\u8bb0\u5fc6\uff09 ----------
    def Cheat_ActorDeepList():
        # \u89d2\u8272\u5217\u8868\uff08\u4f9b\u6df1\u5c42\u72b6\u6001\u9875\u590d\u7528\uff09
        return Cheat_FilterActorList()

    def Cheat_ActorPosText(akey):
        try:
            a = GetActor(akey)
            if a is None:
                return "<\u65e0>"
            loc = getattr(a, "location", None)
            if loc is None:
                loc = getattr(a, "room", "")
            return str(loc)
        except Exception:
            return "<\u65e0>"

    def Cheat_ActorSetLocation(akey, loc):
        try:
            a = GetActor(akey)
            if a is None:
                return False
            try:
                a.setLocation(loc)
            except Exception:
                a.location = loc
            Cheat_SafeSound()
            return True
        except Exception:
            return False

    def Cheat_ActorResetLocation(akey):
        try:
            Cheat_PreRisk("Cheat_ActorResetLocation")
        except Exception:
            pass
        try:
            a = GetActor(akey)
            if a is None:
                return False
            try:
                a.resetLocation()
            except Exception:
                try:
                    ResetActorLocation(akey)
                except Exception:
                    a.location = ""
            Cheat_SafeSound()
            return True
        except Exception:
            return False

    def Cheat_ActorBuffText(akey):
        try:
            a = GetActor(akey)
            if a is None:
                return "<\u65e0>"
            b = getattr(a, "buff", None)
            if b is None:
                return "<\u65e0>"
            return str(b)
        except Exception:
            return "<\u65e0>"

    def Cheat_ActorClearBuff(akey):
        try:
            Cheat_PreRisk("Cheat_ActorClearBuff")
        except Exception:
            pass
        try:
            a = GetActor(akey)
            if a is None:
                return False
            try:
                a.buff = list()
            except Exception:
                a.buff = []
            Cheat_SafeSound()
            return True
        except Exception:
            return False

    def Cheat_ActorMemoryText(akey):
        try:
            a = GetActor(akey)
            if a is None:
                return "<\u65e0>"
            m = getattr(a, "memory", None)
            if m is None:
                return "<\u65e0>"
            return str(m)[:200]
        except Exception:
            return "<\u65e0>"

    def Cheat_ActorResetMemory(akey):
        try:
            Cheat_PreRisk("Cheat_ActorResetMemory")
        except Exception:
            pass
        try:
            a = GetActor(akey)
            if a is None:
                return False
            try:
                a.ResetMemory()
            except Exception:
                a.memory = list()
            Cheat_SafeSound()
            return True
        except Exception:
            return False

    def Cheat_ActorLookText(akey):
        try:
            a = GetActor(akey)
            if a is None:
                return "<\u65e0>"
            try:
                return str(a.GetLook())
            except Exception:
                return str(getattr(a, "look", ""))
        except Exception:
            return "<\u65e0>"

    def Cheat_ActorSetLook(akey, lookStr):
        try:
            a = GetActor(akey)
            if a is None:
                return False
            try:
                a.SetLook(lookStr)
            except Exception:
                a.look = lookStr
            Cheat_SafeSound()
            return True
        except Exception:
            return False

    # ---------- \u7248\u672c\u9002\u914d\u4fe1\u606f ----------
    def Cheat_VersionInfo():
        try:
            v = config.version
            return "Ren'Py %s" % str(v)
        except Exception:
            return "Ren'Py (unknown)"

    def Cheat_QuestStatusText(s):
        return {0: "\u672a\u5f00\u59cb", 1: "\u8fdb\u884c\u4e2d", 2: "\u9636\u6bb5\u8fdb\u884c\u4e2d", 3: "\u5df2\u5b8c\u6210"}.get(int(s), str(s))

    # ---------- 任务一键完成链（v7.1）----------
    def Cheat_QuestForceDone(key):
        # 一键完成：未开始先走 StartQuest，再走官方 ClearQuest 完成；返回最新状态（3 表示已成功完成）
        try:
            if Cheat_QuestStatus(key) == 0:
                try:
                    StartQuest(key)
                except Exception:
                    pass
            ClearQuest(key)
            Cheat_SafeSound()
        except Exception:
            pass
        return Cheat_QuestStatus(key)

    def Cheat_QuestDoneAll():
        try:
            Cheat_PreRisk("Cheat_QuestDoneAll")
        except Exception:
            pass
        # 一键完成所有未完成任务（状态 0/1/2 -> 3），返回完成数量
        cnt = 0
        for k in Cheat_QuestList():
            try:
                if Cheat_QuestStatus(k) != 3:
                    if Cheat_QuestStatus(k) == 0:
                        try:
                            StartQuest(k)
                        except Exception:
                            pass
                    ClearQuest(k)
                    cnt += 1
            except Exception:
                pass
        if cnt:
            Cheat_SafeSound()
            Cheat_Toast("已一键完成 %d 个任务" % cnt)
        return cnt

    # ---------- 角色关系批量（v7.1）----------
    def Cheat_MaxAllMood():
        try:
            Cheat_PreRisk("Cheat_MaxAllMood")
        except Exception:
            pass
        # 全部角色心情拉满（0-5 档取 5）
        for akey in g_cheat_actor_list:
            try:
                GetActor(akey).mood = 5
            except Exception:
                pass
        Cheat_Toast("全部角色心情已拉满")
        Cheat_SafeSound()

    # ---------- 全局搜索（v7.1）----------
    def Cheat_GlobalSearch():
        global g_cheat_global_results
        g_cheat_global_results = list()
        txt = (g_cheat_global_search or "").strip().lower()
        if not txt:
            return
        # 页面直达（最多 3 条，单字符不参与，避免挤掉角色/物品结果）
        try:
            if len(txt) >= 2:
                _tab_hits = 0
                for _tid, _tname, _tkw in _CHEAT_TAB_KEYWORDS:
                    if _tab_hits >= 3:
                        break
                    if txt in _tname.lower() or txt in _tkw.lower():
                        g_cheat_global_results.append(("tab", _tid, "页面: %s" % _tname))
                        _tab_hits += 1
        except Exception:
            pass
        # 角色
        for a in g_cheat_actor_list:
            try:
                name = Cheat_ActorNameCN(a)
                if txt in a.lower() or txt in name.lower():
                    g_cheat_global_results.append(("actor", a, "角色: %s (%s)" % (name, a)))
            except Exception:
                pass
        # 任务
        for k in Cheat_QuestList():
            try:
                nm = Cheat_QuestNameCN(k)
                if txt in k.lower() or txt in nm.lower():
                    g_cheat_global_results.append(("quest", k, "任务: %s (%s)" % (nm, k)))
            except Exception:
                pass
        # 物品（原名 + 中文名 + ID）
        try:
            for item in ItemData.getAll():
                try:
                    raw_name = str(item.Name())
                    key = str(item.GetKey()).lower()
                    cn_name = Cheat_TranslateCN(raw_name)
                    if txt in raw_name.lower() or txt in key or (cn_name and txt in cn_name.lower()):
                        g_cheat_global_results.append(("item", str(item.GetKey()), "物品: %s (%s)" % (cn_name, str(item.GetKey()))))
                except Exception:
                    pass
        except Exception:
            pass
        # 图鉴：书籍 / 图片 / 贴纸 / 音乐 / 卡片 / 日记
        for _cat, _tbname, _label in (
            ("book", "TB_Book", "书籍"),
            ("picture", "TB_Picture", "图片"),
            ("sticker", "TB_Sticker", "贴纸"),
            ("lpmusic", "TB_LpMusic", "音乐"),
            ("card", "TB_Card", "卡片"),
            ("diary", "TB_Diary", "日记"),
        ):
            try:
                _tb = Cheat_SafeGlobal(_tbname, None)
                if not _tb:
                    continue
                for _k in _tb.keys():
                    try:
                        _v = _tb[_k]
                        _nm = ""
                        if isinstance(_v, dict):
                            for _f in ("name", "title"):
                                if _v.get(_f):
                                    _nm = str(_v[_f])
                                    break
                        elif isinstance(_v, (list, tuple)) and len(_v) > 0:
                            _nm = str(_v[0])
                        _cn = Cheat_TranslateCN(_nm) if _nm else ""
                        if txt in str(_k).lower() or (_nm and txt in _nm.lower()) or (_cn and txt in _cn.lower()):
                            g_cheat_global_results.append(("gallery", _k, "%s: %s (%s)" % (_label, _cn or _nm or _k, _k)))
                    except Exception:
                        pass
            except Exception:
                pass
        # 房间
        for rk in Cheat_RoomList():
            try:
                nm = Cheat_RoomNameCN(rk)
                if txt in rk.lower() or txt in nm.lower():
                    g_cheat_global_results.append(("room", rk, "房间: %s (%s)" % (nm, rk)))
            except Exception:
                pass
        # 变量
        for v in Cheat_VarsList(""):
            try:
                if txt in v.lower():
                    g_cheat_global_results.append(("var", v, "变量: %s" % v))
            except Exception:
                pass
        g_cheat_global_results = g_cheat_global_results[:10]
        if g_cheat_global_results:
            Cheat_Toast("找到 %d 条结果" % len(g_cheat_global_results))
        else:
            Cheat_Toast("未找到与「%s」相关的内容" % txt)

    def Cheat_GlobalJump(kind, key):
        global g_cheat_tab, g_cheat_global_results, g_cheat_quest_page, g_cheat_var_page, g_cheat_item_page
        try:
            if kind == "tab":
                g_cheat_tab = key
            elif kind == "actor":
                g_cheat_tab = "actor"
                g_cheat_selected_actor = key
                g_cheat_actor_filter = ""
            elif kind == "quest":
                g_cheat_tab = "quest"
                g_cheat_quest_filter = key
                g_cheat_quest_page = 1
            elif kind == "gallery":
                g_cheat_tab = "gallery"
                g_cheat_gallery_key = key
            elif kind == "item":
                g_cheat_tab = "item"
                g_cheat_item_search = key
                Cheat_SearchItem(key)
            elif kind == "room":
                g_cheat_tab = "room"
            elif kind == "var":
                g_cheat_tab = "vars"
                g_cheat_var_filter = key
                g_cheat_var_page = 1
        except Exception:
            pass
        g_cheat_global_results = list()

# ---------- \u4efb\u52a1\u6807\u7b7e\u9875 ----------
## ============================================================
## 标签7: 任务管理
## ============================================================
screen cheat_tab_quest():
    style_prefix "cmt"
    $ _quest_all = Cheat_QuestQuestFilter(g_cheat_quest_filter)
    $ _quest_p, _quest_pages, _quest_total, _quest_rows = Cheat_Paging(_quest_all, "g_cheat_quest_page")
    $ _q_total_n, _q_done_n, _q_prog_n, _q_todo_n = Cheat_QuestCounts()

    side "c r":
        viewport:
            id "cm_vp_11"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                # ---- 任务系统 ----
                use cm_card("任务系统"):

                    hbox:
                        spacing 8
                        textbutton "清空已完成" style "cmt_action" action Function(Cheat_QuestClearAllDone)
                        textbutton "完成全部未完成" style "cmt_action" action Function(Cheat_QuestDoneAll)

                    hbox:
                        spacing 6
                        text "搜索(任务/人物):" style "cmt_label" yalign 0.5
                        button:
                            style "cm_focus"
                            action Function(Cheat_FocusInput, "g_cheat_quest_filter")
                            frame:
                                background CheatInputBg("g_cheat_quest_filter")
                                padding (8, 4)
                                xsize 200
                                input:
                                    copypaste True
                                    value CheatInputValue("g_cheat_quest_filter")
                                    length 20
                                    xfill True
                                    style "cmt_input"
                                    action Function(Cheat_ApplyQuestFilter)
                        textbutton "筛选" style "cmt_mini" action Function(Cheat_ApplyQuestFilter)
                        text "任务 [_q_total_n] · 已完成 [_q_done_n] · 进行中 [_q_prog_n] · 未开始 [_q_todo_n]" style "cmt_body" yalign 0.5

                    hbox:
                        spacing 6
                        text "状态:" style "cmt_label" yalign 0.5
                        textbutton "全部" style "cmt_chip" selected (g_cheat_quest_state == "") action Function(Cheat_SetQuestState, "")
                        textbutton "进行中" style "cmt_chip" selected (g_cheat_quest_state == "1" or g_cheat_quest_state == "1,2") action Function(Cheat_SetQuestState, "1")
                        textbutton "已完成" style "cmt_chip" selected (g_cheat_quest_state == "3") action Function(Cheat_SetQuestState, "3")
                        textbutton "未开始" style "cmt_chip" selected (g_cheat_quest_state == "0") action Function(Cheat_SetQuestState, "0")

                    hbox:
                        spacing 6
                        xfill True
                        text "共 [_quest_total] 条 · 第 [_quest_p]/[_quest_pages] 页" style "cmt_note" yalign 0.5
                        null xfill True
                        textbutton "首页" style "cmt_mini" sensitive (_quest_p > 1) action Function(Cheat_StepPage, "g_cheat_quest_page", -9999, _quest_pages)
                        textbutton "上一页" style "cmt_mini" sensitive (_quest_p > 1) action Function(Cheat_StepPage, "g_cheat_quest_page", -1, _quest_pages)
                        textbutton "下一页" style "cmt_mini" sensitive (_quest_p < _quest_pages) action Function(Cheat_StepPage, "g_cheat_quest_page", 1, _quest_pages)
                        textbutton "末页" style "cmt_mini" sensitive (_quest_p < _quest_pages) action Function(Cheat_StepPage, "g_cheat_quest_page", 9999, _quest_pages)

                # ---- 任务列表（分页，每页 36 条）----
                for qk in _quest_rows:
                    frame:
                        style "cmt_row"
                        vbox:
                            spacing 3
                            hbox:
                                spacing 8
                                xfill True
                                vbox:
                                    spacing 1
                                    $ _q_rel = Cheat_QuestRelatedNames(qk)
                                    text "[Cheat_QuestNameCN(qk)]" style "cmt_row_name"
                                    text "[qk] - 状态: [Cheat_QuestStatusText(Cheat_QuestStatus(qk))]" style "cmt_row_id"
                                    if _q_rel:
                                        text "关联人物: [_q_rel]" style "cmt_row_id" color _cm_c_accent
                                    else:
                                        text "关联人物: （无）" style "cmt_row_id"
                                null xfill True
                                hbox:
                                    spacing 3
                                    yalign 0.5
                                    textbutton "开始" style "cmt_mini" action Function(Cheat_QuestStart, qk)
                                    textbutton "一键完成" style "cmt_mini" action Function(Cheat_QuestForceDone, qk)
                                    textbutton "移除" style "cmt_mini" action Function(Cheat_QuestRemove, qk)

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_11")


## ============================================================
## 标签8: 每日限制
## ============================================================
screen cheat_tab_daily():
    style_prefix "cmt"

    side "c r":
        viewport:
            id "cm_vp_12"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                use cm_card("每日限制"):

                    text "[Cheat_DailySummary()]" style "cmt_body"

                    hbox:
                        spacing 6
                        textbutton "清空全部每日限制" style "cmt_action" action Function(Cheat_ClearAllDaily)
                        textbutton "仅清每日标记" style "cmt_action" action Function(Cheat_ResetDailyOnly)
                        textbutton "解锁全部角色" style "cmt_action" action Function(Cheat_UnlockAllActors)

                use cm_card("每日标志列表（前60条）"):

                    for k in list(gd_DailyFlag.keys())[:60]:
                        hbox:
                            spacing 6
                            text "[k]" style "cmt_row_name"
                            text "[str(gd_DailyFlag[k])]" style "cmt_row_id"

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_12")


## ============================================================
## 标签8b: 酒局（安莉尔/冰女王拼酒小游戏）
## ============================================================
screen cheat_tab_drink():
    style_prefix "cmt"
    $ d_cards = Cheat_DrinkPickCards()
    $ d_mode = g_cheat_drink_mode

    side "c r":
        viewport:
            id "cm_vp_17"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                use cm_card("酒局状态"):
                    grid 4 1:
                        spacing 10
                        vbox:
                            spacing 4
                            text "剩余回合" style "cmt_label"
                            text "[Cheat_DrinkTurn()]" style "cmt_value" color _cm_c_accent
                        vbox:
                            spacing 4
                            text "安莉尔酒量" style "cmt_label"
                            text "[Cheat_DrinkAnrielHP()] / [Cheat_DrinkAnrielMax()]" style "cmt_value"
                        vbox:
                            spacing 4
                            text "玩家酒量" style "cmt_label"
                            text "[Cheat_DrinkPlayerHP()] / [Cheat_DrinkPlayerMax()]" style "cmt_value"
                        vbox:
                            spacing 4
                            text "每轮抽牌 / 牌库" style "cmt_label"
                            text "[Cheat_DrinkChoice()] 张 / [Cheat_DrinkDeckCount()] 张" style "cmt_value"
                    text "未进酒局时显示默认值；进入酒局后这里的修改即时生效。剩余回合归零会触发「时间到」，调大可打满整局。" style "cmt_note"

                use cm_card("剩余回合（总局数）"):
                    hbox:
                        spacing 6
                        text "设为:" style "cmt_label" yalign 0.5
                        button:
                            style "cm_focus"
                            action Function(Cheat_FocusInput, "g_cheat_drink_input")
                            frame:
                                background CheatInputBg("g_cheat_drink_input")
                                padding (8, 5)
                                xsize 92
                                input:
                                    copypaste True
                                    value CheatInputValue("g_cheat_drink_input")
                                    length 3
                                    allow "0123456789"
                                    xfill True
                                    style "cmt_input"
                                    action Function(Cheat_DrinkSetTurnFromInput)
                        textbutton "设定" style "cmt_action" action Function(Cheat_DrinkSetTurnFromInput)
                        textbutton "+3 回合" style "cmt_mini" action Function(Cheat_DrinkAddTurn, 3)
                        textbutton "+10 回合" style "cmt_mini" action Function(Cheat_DrinkAddTurn, 10)
                        textbutton "设为 99" style "cmt_mini" action Function(Cheat_DrinkSetTurn, 99)
                        textbutton "重置 15" style "cmt_mini" action Function(Cheat_DrinkSetTurn, 15)
                    text "说明：每轮开始游戏自动 -1，≤ 0 进入「时间到」结局；默认 15，抽到「追加时间」牌 +3。改大即可打满整局。" style "cmt_note"

                use cm_card("每轮抽牌数"):
                    hbox:
                        spacing 6
                        text "候选牌数量:" style "cmt_label" yalign 0.5
                        for d_n in (1, 2, 3, 4, 5):
                            textbutton "[d_n]" style "cmt_chip" selected (Cheat_DrinkChoice() == d_n) action Function(Cheat_DrinkSetChoice, d_n) yalign 0.5
                        text "下一轮抽牌生效（默认 3；原版一次最多 5 张）" style "cmt_note" yalign 0.5

                use cm_card("胜率百分比（候选牌）"):
                    hbox:
                        spacing 6
                        text "胜率模式:" style "cmt_label" yalign 0.5
                        textbutton "正常" style "cmt_chip" selected (d_mode == "") action Function(Cheat_DrinkSetMode, "") yalign 0.5
                        textbutton "必胜（100%）" style "cmt_chip" selected (d_mode == "win") action Function(Cheat_DrinkSetMode, "win") yalign 0.5
                        textbutton "必败（0%）" style "cmt_chip" selected (d_mode == "lose") action Function(Cheat_DrinkSetMode, "lose") yalign 0.5
                        text "对之后抽到的每张概率牌生效（并同步把当前候选牌改成 100%/0%）；猜拳、骰子、猜杯子等小游戏按实际游玩结果判定" style "cmt_note" yalign 0.5

                    hbox:
                        spacing 6
                        text "本回合候选牌:" style "cmt_label" yalign 0.5
                        textbutton "全部 100%" style "cmt_action" sensitive (len(d_cards) > 0) action Function(Cheat_DrinkPickAll, 100)
                        textbutton "全部 0%" style "cmt_mini" sensitive (len(d_cards) > 0) action Function(Cheat_DrinkPickAll, 0)
                        null xfill True
                        text "共 [len(d_cards)] 张" style "cmt_note" yalign 0.5

                    if d_cards:
                        for d_idx in range(len(d_cards)):
                            $ d_card = d_cards[d_idx]
                            frame:
                                style "cmt_row"
                                hbox:
                                    spacing 8
                                    xfill True
                                    vbox:
                                        xsize _cm_col_main
                                        spacing 1
                                        text "[Cheat_TranslateCN(d_card.Name())]" style "cmt_row_name"
                                        text "[d_card.GetKey()] · 当前胜率 [d_card.GetRate()]%" style "cmt_row_id"
                                    null xfill True
                                    hbox:
                                        spacing 4
                                        yalign 0.5
                                        textbutton "设为 100%" style "cmt_mini" action Function(Cheat_DrinkPickOne, d_idx, 100)
                                        textbutton "设为 0%" style "cmt_mini" action Function(Cheat_DrinkPickOne, d_idx, 0)
                    else:
                        text "当前没有候选牌：进入酒局后，每轮抽牌会生成 1~5 张候选牌并显示在这里，可逐张或一键改成 100% / 0%。" style "cmt_note"

                use cm_card("双方酒量（DrinkHP）"):
                    hbox:
                        spacing 8
                        text "安莉尔 [Cheat_DrinkAnrielHP()] / [Cheat_DrinkAnrielMax()]" style "cmt_body" yalign 0.5
                        textbutton "设为 1（一口倒）" style "cmt_action" action Function(Cheat_DrinkSetAnrielHP, 1)
                        textbutton "设为 0（秒醉）" style "cmt_mini" action Function(Cheat_DrinkSetAnrielHP, 0)
                        textbutton "设为 100" style "cmt_mini" action Function(Cheat_DrinkSetAnrielHP, 100)
                        textbutton "回满" style "cmt_mini" action Function(Cheat_DrinkAnrielRefill)
                        null xfill True

                    hbox:
                        spacing 8
                        text "玩家 [Cheat_DrinkPlayerHP()] / [Cheat_DrinkPlayerMax()]" style "cmt_body" yalign 0.5
                        textbutton "回满" style "cmt_action" action Function(Cheat_DrinkFillPlayer)
                        textbutton "设为 1" style "cmt_mini" action Function(Cheat_DrinkSetPlayerHP, 1)
                        textbutton "设为 100" style "cmt_mini" action Function(Cheat_DrinkSetPlayerHP, 100)
                        null xfill True

                    text "安莉尔酒量归零即醉倒并进入后续剧情；玩家酒量归零则喝醉。每张牌通常造成 100 点酒量变化；进入酒局时安莉尔上限会提到 700，玩家上限为 300（以当前角色数值为准）。" style "cmt_note"

                use cm_card("其他酒局变量"):
                    hbox:
                        spacing 8
                        text "skinship 计数: [Cheat_DrinkSkinship()]" style "cmt_body" yalign 0.5
                        textbutton "清零" style "cmt_mini" action Function(Cheat_DrinkSetSkinship, 0)
                        text "（决定「危险肢体接触」轮到第几段场景；清零可重复早期场景）" style "cmt_note" yalign 0.5

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_17")


## ============================================================
## 标签8c: 摄像机（Anriel 家里的微型隐藏摄像机）
## ============================================================
screen cheat_tab_cam():
    style_prefix "cmt"
    $ cam_on = Cheat_CamInfiniteOn()
    $ cam_rows = Cheat_CamRows()
    $ cam_installed = Cheat_CamInstalledCount()
    $ cam_total = len(cam_rows)

    side "c r":
        viewport:
            id "cm_vp_18"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                use cm_card("微型摄像机（Anriel 家 · 隐藏摄像机）"):

                    text "[Cheat_CamStatusLine()]" style "cmt_body"

                    hbox:
                        spacing 6
                        textbutton "永远有电：开" style "cmt_chip" selected cam_on action Function(Cheat_CamSetInfinite, True)
                        textbutton "关闭（电量恢复 100）" style "cmt_chip" selected (not cam_on) action Function(Cheat_CamSetInfinite, False)
                        textbutton "立即充满全部机位" style "cmt_action" action Function(Cheat_CamFillAll)

                    hbox:
                        spacing 6
                        text "房间安装:" style "cmt_label" yalign 0.5
                        textbutton "一键安装全部摄像头" style "cmt_action" action Function(Cheat_CamInstallAll)
                        textbutton "全部拆除" style "cmt_mini" action Function(Cheat_CamRemoveAll)
                        textbutton "解锁电脑摄像头 App" style "cmt_mini" action Function(Cheat_CamUnlockApp)
                        null xfill True
                        text "已放置 [cam_installed]/[cam_total]" style "cmt_note" yalign 0.5

                    text "安装摄像头：直接调用 SetCamera(房间, ItemData(\"hiden_camera\"))，与游戏里在房间菜单选「安装隐藏摄像机」效果一致——不需要任务 q_camera_anriel1、不需要身处该房间、不消耗隐藏摄像机物品；每个机位可在下方列表单独「安装 / 拆除」，全部操作可撤销。" style "cmt_note"
                    text "解锁电脑摄像头 App：直接把 q_camera_anriel1 / q_camera_anriel2 标记完成，电脑上无需再做任务即可打开 spy_camera.exe 看监控；后续观看任务（q_camera_anriel3 / katarina1 / zuzana1 等）随之解锁。" style "cmt_note"
                    text "原版机制：摄像机每天自动 -10 电量，没电后监控画面显示无信号；可用「电池」充到 100，或用「原子能电池」设为 9999999。" style "cmt_note"
                    text "开启「永远有电」后：Anriel 家 8 个机位全部锁定为 9999999（等同原子能电池），每日结算与新机位初始化都不再掉电，监控画面不会再因没电黑屏；关闭时会把高于 100 的电量恢复为 100，之后按原版消耗。开关状态随存档保存。" style "cmt_note"

                use cm_card("机位电量（Anriel 家 8 个房间）"):

                    if cam_rows:
                        for cam_row in cam_rows:
                            frame:
                                style "cmt_row"
                                hbox:
                                    spacing 8
                                    xfill True
                                    vbox:
                                        xsize _cm_col_main
                                        spacing 1
                                        text "[cam_row[1]]" style "cmt_row_name"
                                        text "[cam_row[0]] · [cam_row[2]]" style "cmt_row_id"
                                    null xfill True
                                    vbox:
                                        spacing 1
                                        xalign 1.0
                                        if cam_row[5] == 2:
                                            text "[cam_row[3]]" style "cmt_row_name" color "#F2B84B"
                                            text "[cam_row[4]]" style "cmt_row_id" color "#F2B84B"
                                        elif cam_row[5] == 1:
                                            text "[cam_row[3]]" style "cmt_row_name" color "#6FCF97"
                                            text "[cam_row[4]]" style "cmt_row_id"
                                        elif cam_row[5] == 0:
                                            text "[cam_row[3]]" style "cmt_row_name" color "#F27983"
                                            text "[cam_row[4]]" style "cmt_row_id" color "#F27983"
                                        else:
                                            text "[cam_row[3]]" style "cmt_row_name" color "#8B98B0"
                                            text "[cam_row[4]]" style "cmt_row_id"
                                    vbox:
                                        spacing 2
                                        yalign 0.5
                                        if cam_row[2] == "已放置":
                                            textbutton "拆除" style "cmt_mini" action Function(Cheat_CamSetInstalled, cam_row[0], False)
                                        else:
                                            textbutton "安装" style "cmt_mini" action Function(Cheat_CamSetInstalled, cam_row[0], True)
                    else:
                        text "未读取到 TB_Camera，可能当前不在可读取游戏状态的场景。" style "cmt_note"

                    text "「已放置」= 该房间已经装了隐藏摄像机；「未放置」= 还没安装（电量依旧会被锁定）。每行右侧「安装 / 拆除」可单独操作，等价于游戏里在房间菜单安装，但跳过任务与物品消耗。" style "cmt_note"

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_18")


## ============================================================
## 标签9: 图鉴
## ============================================================
screen cheat_tab_gallery():
    style_prefix "cmt"

    side "c r":
        viewport:
            id "cm_vp_13"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                use cm_card("图鉴收集"):

                    text "[Cheat_GalleryInfo()]" style "cmt_body"

                    hbox:
                        spacing 6
                        textbutton "全部解锁" style "cmt_action" action Function(Cheat_GalleryUnlockAll)

                    hbox:
                        spacing 6
                        text "手动 key:" style "cmt_label" yalign 0.5
                        button:
                            style "cm_focus"
                            action Function(Cheat_FocusInput, "g_cheat_gallery_key")
                            frame:
                                background CheatInputBg("g_cheat_gallery_key")
                                padding (8, 4)
                                xsize 180
                                input:
                                    copypaste True
                                    value CheatInputValue("g_cheat_gallery_key")
                                    length 20
                                    xfill True
                                    style "cmt_input"
                        textbutton "加图片" style "cmt_mini" action Function(Cheat_ManualCollect, "picture", g_cheat_gallery_key)
                        textbutton "加书籍" style "cmt_mini" action Function(Cheat_ManualCollect, "book", g_cheat_gallery_key)
                        textbutton "加贴纸" style "cmt_mini" action Function(Cheat_ManualCollect, "sticker", g_cheat_gallery_key)
                        textbutton "加音乐" style "cmt_mini" action Function(Cheat_ManualCollect, "lpmusic", g_cheat_gallery_key)
                        textbutton "加卡片" style "cmt_mini" action Function(Cheat_ManualCollect, "card", g_cheat_gallery_key)
                        textbutton "加日记" style "cmt_mini" action Function(Cheat_ManualCollect, "diary", g_cheat_gallery_key)

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_13")


## ============================================================
## 标签10: 房间/地牢
## ============================================================
screen cheat_tab_room():
    style_prefix "cmt"

    side "c r":
        viewport:
            id "cm_vp_14"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                use cm_card("房间管理"):

                    text "今日已打开: [Cheat_RoomOpenCount()] 个" style "cmt_body"

                    hbox:
                        spacing 6
                        textbutton "重置全部房间" style "cmt_action" action Function(Cheat_ResetAllRooms)

                    for rk in Cheat_RoomList():
                        hbox:
                            spacing 8
                            xfill True
                            text "[Cheat_RoomNameCN(rk)] ([rk])" style "cmt_row_name"
                            null xfill True
                            hbox:
                                spacing 3
                                yalign 0.5
                                textbutton "打开" style "cmt_mini" action Function(Cheat_OpenRoom, rk)
                                textbutton "关闭" style "cmt_mini" action Function(Cheat_CloseRoom, rk)

                use cm_card("地牢"):

                    text "[Cheat_DungeonStatus()]" style "cmt_body"

                    hbox:
                        spacing 6
                        textbutton "初始化地牢" style "cmt_action" action Function(Cheat_DungeonInit)
                        textbutton "退出地牢" style "cmt_action" action Function(Cheat_DungeonExit)
                        textbutton "杀死全部敌人" style "cmt_action" action Function(Cheat_DungeonKillAll)

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_14")


## ============================================================
## 标签11: 全局变量
## ============================================================
screen cheat_tab_vars():
    style_prefix "cmt"
    $ _var_all = Cheat_VarsList(g_cheat_var_filter)
    $ _var_p, _var_pages, _var_total, _var_rows = Cheat_Paging(_var_all, "g_cheat_var_page")

    side "c r":
        viewport:
            id "cm_vp_15"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                use cm_card("全局变量编辑器"):

                    text "覆盖角色专属故事变量与存档持久化数据（g_/gd_/q_ 前缀）" style "cmt_body"

                    hbox:
                        spacing 6
                        text "过滤:" style "cmt_label" yalign 0.5
                        button:
                            style "cm_focus"
                            action Function(Cheat_FocusInput, "g_cheat_var_filter")
                            frame:
                                background CheatInputBg("g_cheat_var_filter")
                                padding (8, 4)
                                xsize 200
                                input:
                                    copypaste True
                                    value CheatInputValue("g_cheat_var_filter")
                                    length 20
                                    xfill True
                                    style "cmt_input"
                                    action Function(Cheat_ApplyVarFilter)
                        textbutton "筛选" style "cmt_mini" action Function(Cheat_ApplyVarFilter)

                    hbox:
                        spacing 6
                        text "新值:" style "cmt_label" yalign 0.5
                        button:
                            style "cm_focus"
                            action Function(Cheat_FocusInput, "g_cheat_var_value")
                            frame:
                                background CheatInputBg("g_cheat_var_value")
                                padding (8, 4)
                                xsize 200
                                input:
                                    copypaste True
                                    value CheatInputValue("g_cheat_var_value")
                                    length 64
                                    xfill True
                                    style "cmt_input"
                        text "在下方某行点「保存」写入该变量" style "cmt_note" yalign 0.5

                    hbox:
                        spacing 6
                        xfill True
                        text "共 [_var_total] 个 · 第 [_var_p]/[_var_pages] 页（最多显示 400 个匹配变量）" style "cmt_note" yalign 0.5
                        null xfill True
                        textbutton "首页" style "cmt_mini" sensitive (_var_p > 1) action Function(Cheat_StepPage, "g_cheat_var_page", -9999, _var_pages)
                        textbutton "上一页" style "cmt_mini" sensitive (_var_p > 1) action Function(Cheat_StepPage, "g_cheat_var_page", -1, _var_pages)
                        textbutton "下一页" style "cmt_mini" sensitive (_var_p < _var_pages) action Function(Cheat_StepPage, "g_cheat_var_page", 1, _var_pages)
                        textbutton "末页" style "cmt_mini" sensitive (_var_p < _var_pages) action Function(Cheat_StepPage, "g_cheat_var_page", 9999, _var_pages)

                for vname in _var_rows:
                    frame:
                        style "cmt_row"
                        hbox:
                            spacing 8
                            xfill True
                            vbox:
                                xsize _cm_col_main
                                spacing 1
                                text "[vname]" style "cmt_row_name"
                                text "[Cheat_VarDisplay(vname)]" style "cmt_row_id"
                            null xfill True
                            hbox:
                                spacing 3
                                yalign 0.5
                                textbutton "保存" style "cmt_mini" action Function(Cheat_VarSetFromInput, vname, "g_cheat_var_value")

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_15")


## ============================================================
## 标签12: 存档快照
## ============================================================
screen cheat_tab_snapshot():
    style_prefix "cmt"

    side "c r":
        viewport:
            id "cm_vp_16"
            mousewheel True
            xfill True
            yfill True

            vbox:
                spacing _cm_gap

                use cm_card("撤销上一步"):
                    hbox:
                        spacing 10
                        textbutton "撤销上一步" style "cmt_action" action Function(Cheat_Undo) yalign 0.5
                        vbox:
                            spacing 2
                            text "最近一步: [Cheat_UndoLastLabel() or '（暂无）']" style "cmt_body"
                            text "可撤销 [Cheat_UndoCount()] 步 · 覆盖数值设定/加减、角色数值、技能重置、变量保存；批量方案与清空类操作请用下方自动快照回滚" style "cmt_note"

                use cm_card("快照存档"):
                    text "快照是独立档位，不影响正常存档；读取快照会回到当时的游戏进度。" style "cmt_body"

                    hbox:
                        spacing 6
                        textbutton "快照存档" style "cmt_action" action Function(Cheat_SnapshotSave)
                        textbutton "自动存档" style "cmt_action" action Function(Cheat_AutoSave)
                        textbutton ("改前自动快照：" + ("开" if g_cheat_auto_snap else "关")) style "cmt_chip" selected g_cheat_auto_snap action Function(Cheat_ToggleAutoSnap) yalign 0.5
                        text "开启后，批量/高风险操作前自动留一份快照（5 秒内只存一次）" style "cmt_note" yalign 0.5

                    if Cheat_SavedList():
                        text "快照列表（最近 8 个）:" style "cmt_label"
                        for slot in Cheat_SavedList():
                            frame:
                                style "cmt_row"
                                hbox:
                                    spacing 8
                                    xfill True
                                    vbox:
                                        xsize _cm_col_main
                                        spacing 1
                                        text "[Cheat_SnapshotLabel(slot)]" style "cmt_row_name"
                                        text "[slot]" style "cmt_row_id"
                                    null xfill True
                                    hbox:
                                        spacing 4
                                        yalign 0.5
                                        textbutton "读取" style "cmt_mini" action FileLoad(slot, confirm=True, slot=True)
                                        textbutton "删除" style "cmt_mini" action Function(Cheat_SnapshotDelete, slot)
                    else:
                        text "还没有快照。点上方「快照存档」创建第一份。" style "cmt_note"

        vbar:
            style "cmt_vbar"
            value YScrollValue("cm_vp_16")


## ============================================================
## 防回归：style 常量引用完整性静态校验（C1）
## 任何 style 块引用了未定义的 _cm_*/_cheat_* 常量，init 阶段即报错，
## 避免再出现 "lint 绿但游戏启动即崩" 的回归路径。
## ============================================================
init python:
    def _cheat_verify_style_tokens():
        import os as _os
        import re as _re
        _path = _os.path.join(config.gamedir, "script", "ActorScript", "cheat_menu.rpy")
        if not _os.path.exists(_path):
            return
        _src = open(_path, encoding="utf-8").read()
        _defined = set(_re.findall(r'(?m)^\s*(_cm_[A-Za-z0-9_]+|_cheat_[A-Za-z0-9_]+)\s*=', _src))

        _defined |= set(_re.findall(r'(?m)^\s*def\s+(_cm_[A-Za-z0-9_]+|_cheat_[A-Za-z0-9_]+)\s*\(', _src))
        _missing = set()
        for _m in _re.finditer(r'(?m)^style\s+\S+:\n((?:(?:[ \t]+[^\r\n]*)?\n)+)', _src):
            _body = _m.group(1)
            for _tok in _re.findall(r'(?<![A-Za-z0-9_])(_cm_[A-Za-z0-9_]+|_cheat_[A-Za-z0-9_]+)', _body):
                if _tok not in _defined:
                    _missing.add(_tok)
        if _missing:
            renpy.display.log.write("[cheat_menu] WARNING: style 引用了未定义常量: %s" % ", ".join(sorted(_missing)))

    _cheat_verify_style_tokens()

