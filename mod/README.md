# Agent17 内置修改器 MOD（v7.3）

适用于 Agent17 0.26.10（Ren'Py 8.5.2）的内置修改器源码，目录结构镜像游戏根目录：

| 文件 | 说明 |
| --- | --- |
| `game/script/ActorScript/cheat_menu.rpy` | 修改器主源码（全部 UI + 逻辑），入口 F9 全局开关 |
| `game/script/ActorScript/cheat_assets/*.png` | 28 张 9-slice / 图标 UI 素材（整目录由 MOD 管理） |
| `game/script/Menu/homemenu.rpy` | 游戏主界面入口（移除旧版内联 `use cheat_menu_main`，避免常驻 HUD 重复求值） |

## 页面

- 快捷 / 角色 / 玩家 / 技能 / 金币 / 物品 / 任务 / 每日 / 酒局 / 摄像机 / 世界 / 图鉴 / 剧情与杂项 / 存档与撤销 / 变量
- **酒局（v6 / v7.1 修复）**：Anriel 拼酒卡牌小游戏——剩余回合 `g_drink_turn`、每轮抽牌数 `g_drink_choice`、候选牌胜率百分比（逐张 / 全部 / 必胜 / 必败）、双方酒量 `drink_hp`、`g_drink_skinship`。胜率模式只包装 `MemoryData.RandomRate / RandomJump`（类属性，不进存档）；**不要往 store 里放闭包或替换 store 函数**，否则 Ren'Py 存档 pickle 会崩溃。
- **任务（v7.2 修复）**：状态筛选按 `gd_InventoryQuest[pKey].tesk`（`dict`，不是 `g_InventoryQuest` 列表）判定：已完成 = `tesk==3`；进行中 = `tesk in (1,2)` 或 `tesk==0` 且 `first_quest` 已完成（同原版 `QuestData.IsInProgress`）；其余为未开始。每个任务显示「关联人物」（`goal_type=actor/actor_coom` 的 `goal_value` → `icon_type=actor` 的 `icon` → `move_actor` → 任务 key 中的角色名，长度 ≥4 且按非字母边界匹配），搜索框可搜人物中文名/英文名。
- **摄像机（v7 / v7.3）**：Anriel 家 8 个隐藏摄像机机位（`hiden_camera`）——「永远有电」开关把 `CameraData.battery` 锁定为 9999999（等同原版原子能电池），并挂 `CameraData.__init__ / NextDay / SubBattery` 钩子；关闭时恢复 100；「立即充满全部机位」可撤销；`init 10` 即安装钩子，开关随存档保存。v7.3 新增「房间安装」：一键安装全部摄像头 / 全部拆除 / 每行单独安装、拆除（直接 `GetCamera(room).SetItem(ItemData("hiden_camera"))`，与游戏内 `SetCamera(room, ItemData("hiden_camera"))` 等价，跳过 `IsHaveQuest("q_camera_anriel1")` 检查、无需身处房间、不消耗物品），以及「解锁电脑摄像头 App」（将 `q_camera_anriel1` / `q_camera_anriel2` 标记完成，使电脑端 `spy_camera.exe` 可用并解锁后续观看任务）；撤销类型 `camsetup` / `queststate`。

## 与安装器的关系

安装器（`../`）在编译期通过 `build.rs` 把本目录的 30 个文件嵌入 exe；GitHub Release 的 `mod-payload.zip` 也由本目录打包（`agent17-mod-pack`）。修改 MOD 后请同步提升 `../src/lib.rs` 中的 `MOD_VERSION` 再发布。
