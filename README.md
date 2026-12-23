# Agent17 MOD 套件（MOD 源码 + Rust 安装器 / 注入器）

仓库：<https://github.com/world28afk/agent17-mod>（公开，Release 同时发布 MOD 包与安装器，并作为自动更新源）

适用于 **Agent17 0.26.10** 的内置修改器 MOD（v7.3，含「酒局」「摄像机」「任务」页）与 Rust 图形化安装器：选择游戏目录 → 校验目录与版本 → 一键安装 / 更新 / 卸载，并支持 **GitHub 自动更新**（检测到 MOD 或安装器新版本时提示，确认后自动下载、校验、应用）。

- 界面：`eframe` / `egui` 深色 + 琥珀金主题，系统文件夹选择框用 `rfd`（Windows 原生对话框）
- 产物（`dist/`）：
  - `agent17-mod-installer.exe`：GUI 安装器（约 5.8 MB，编译期嵌入 `mod/game/` 下的全部 MOD 文件与自动更新模块）
  - `agent17-mod-cli.exe`：命令行版本（安装 / 卸载 / 检查更新 / 更新 MOD / 下载安装器 / 自更新）
  - `mod-payload.zip`：MOD 负载压缩包（`game/script/...`，供自动更新下载）
  - `manifest.json`：更新清单（安装器版本、MOD 版本、资产名、SHA-256、大小、更新说明）

## 目录结构

```
agent17-mod-installer/
├── Cargo.toml / Cargo.lock
├── build.rs                    # 扫描 mod/game/，生成 include_bytes! 负载表
├── mod/                        # ★ MOD 源码（镜像游戏目录；git 中与安装器同仓）
│   └── game/
│       └── script/
│           ├── ActorScript/
│           │   ├── cheat_menu.rpy        # 修改器主源码 v7.3（242,922 字节）
│           │   └── cheat_assets/*.png    # 28 张 UI 素材（整目录由 MOD 管理）
│           └── Menu/
│               └── homemenu.rpy          # 主界面入口（移除旧版内联 use）
├── src/
│   ├── lib.rs                  # 核心：目录/版本检测、备份、安装、卸载、清单
│   ├── update.rs               # 自动更新：manifest 解析、MOD 包校验解压、安装器自替换
│   ├── main.rs                 # GUI 安装器（windows 子系统，启动自动检查更新）
│   └── bin/
│       ├── agent17-mod-cli.rs  # CLI
│       └── agent17-mod-pack.rs # Release 打包：mod-payload.zip + manifest.json
├── scripts/release.ps1         # 一键构建 + 打包 + gh release
├── .github/workflows/release.yml  # 推送 v* 标签自动构建发布
└── dist/                       # 构建产物（.gitignore）
```

MOD 负载共 30 个文件（约 273 KB）。

## 构建

```powershell
cargo build --release
copy target\release\agent17-mod-installer.exe dist\
copy target\release\agent17-mod-cli.exe dist\
```

环境：Rust 1.81+（MSVC 工具链）。依赖：`eframe 0.31`、`rfd 0.15`、`ureq 2.12`（rustls）、`sha2`、`zip`、`serde_json`。

## 使用（GUI）

1. 双击 `agent17-mod-installer.exe`。启动时自动在安装器所在目录、当前目录、`下载 / 桌面 / 文档 / 游戏` 里名字含 `agent17` 的文件夹、常见安装路径（`C:\Agent17`、`Program Files`、Steam `steamapps\common\Agent17` 等）中寻找游戏根目录，找不到就点 **浏览…** 手动选择（含 `Agent17.exe` 的文件夹）。
2. 界面实时显示检测结果：
   - 目录结构：是否存在 `Agent17.exe` 与 `game/`
   - 游戏版本：是否为 **0.26.10**（不符合时红色提示并禁用安装按钮）
   - 脚本引擎：`game/script_version.txt`（提示项，不阻断）
   - MOD 状态：未安装 / 已安装当前负载（文件数匹配）/ 已安装其他版本或存在备份
3. 点 **安装 / 更新 MOD**：写入当前 MOD 负载（内嵌版本，或从 GitHub 更新的新版）并删除旧的 `cheat_menu.rpyc`、`homemenu.rpyc`；日志区给出逐条结果。
4. 重启 Agent17，在主界面或游戏中按 **F9** 打开修改器。
5. 点 **卸载 MOD**（需再点一次确认）：按安装备份还原到安装前的状态，并清理安装记录与旧 `.rpyc`。
6. 自动更新：启动后后台检查 GitHub Release（也可点右上角 **检查更新**）；有新版时弹出「发现新版本」窗口，列出注入器 / MOD 的新旧版本与更新说明，可点 **全部更新 / 仅更新 MOD / 仅更新注入器 / 稍后**。

### MOD 内新增页面

- 「进度 → 酒局」：剩余回合、每轮抽牌数、候选牌胜率（逐张 / 全部 100% 或 0%、必胜 / 必败模式）、双方酒量、skinship。v7.1 起不再替换 store 里的 `tick_paper_rock_scissonrs` / `check_dice_game`（之前会让保存 / 自动存档在 pickle store 时崩溃），猜拳、骰子、猜杯子按实际游玩结果判定。
- 「进度 → 任务」（v7.2 修复）：状态筛选按 `gd_InventoryQuest[pKey].tesk` 判定——已完成（`tesk==3`）、进行中（`tesk in (1,2)` 或前置任务 `first_quest` 已完成的解锁任务）、未开始；每行显示「关联人物: 名字 / 名字」（目标人物 > 图标人物 > 移动人物 > 任务 key 中的角色名），搜索框同时匹配任务名、key 与关联人物名；顶部显示 任务总数 / 已完成 / 进行中 / 未开始。
- 「进度 → 摄像机」：Anriel 家 8 个机位（`hiden_camera` / 隐藏摄像机）的「永远有电」开关（`CameraData.battery` 锁定 9999999，等同原子能电池；`NextDay / SubBattery` 不再扣电）、关闭时恢复 100、立即充满全部机位（可撤销）。钩子在 `init 10` 安装，开关随存档保存。
  v7.3 新增「房间安装」：**一键安装全部摄像头 / 全部拆除 / 每行单独安装、拆除**（等价于游戏内 `SetCamera(room, ItemData("hiden_camera"))`，跳过任务 `q_camera_anriel1` 检查、无需身处该房间、不消耗隐藏摄像机物品；每行显示「已放置 / 未放置」与「安装 / 拆除」按钮）；**解锁电脑摄像头 App** 直接完成 `q_camera_anriel1 / q_camera_anriel2`，让电脑上的 `spy_camera.exe` 可用并解锁 `q_camera_anriel3 / katarina1 / zuzana1` 等后续任务；全部操作可撤销。

## 自动更新

更新源：`https://github.com/world28afk/agent17-mod/releases/latest/download/`（不走 GitHub API，无速率限制；环境变量 `AGENT17_UPDATE_BASE_URL` 可覆盖，用于本地测试）。

1. **检查**：拉取 `manifest.json`，与本机 `INSTALLER_VERSION`（`CARGO_PKG_VERSION`）和当前 MOD 版本（`MOD_VERSION` 或运行期已更新的版本）做数字分段比较，只对更高版本提示更新。
2. **确认**：GUI 弹窗显示新旧版本、大小、更新说明；「稍后」关闭后顶部保留「有可用更新 / 查看更新」入口。后台检查失败只写日志，不影响安装 / 卸载。
3. **更新 MOD**：下载 `mod-payload.zip` → 校验大小与 SHA-256 → 解压（条目必须以 `game/` 开头，仅允许 `game/script/ActorScript/cheat_menu.rpy`、`game/script/ActorScript/cheat_assets/*`、`game/script/Menu/homemenu.rpy`）→ 调用与普通安装相同的 `install_payload`（首次备份保留、写入、清理 `.rpyc`）。更新后界面状态立刻按新负载重新检测。
4. **更新注入器**：下载 `agent17-mod-installer.exe` 并校验 SHA-256 / 大小 / `MZ` 头 → 暂存为同目录 `agent17-mod-installer.exe.new` → 把当前 exe 重命名为 `.old`、复制新 exe 到原路径、启动新版本并关闭当前进程（若重命名失败则退回临时 cmd 脚本：等进程退出后替换并启动）；新进程启动时自动清理 `.old`。
5. **全部更新**：先更新 MOD（若游戏目录有效且为 0.26.10），再自更新注入器并重启。

`manifest.json` 示例：

```json
{
  "schema": 1,
  "notes": "更新说明",
  "installer": {"version": "1.4.0", "asset": "agent17-mod-installer.exe", "sha256": "<64 hex>", "size": 5851136},
  "mod": {"version": "7.3", "asset": "mod-payload.zip", "sha256": "<64 hex>", "size": 88674}
}
```

## 发布流程

```powershell
# 1) 更新 MOD：改 mod/game/... 并提升 src/lib.rs 里的 MOD_VERSION
# 2) 更新安装器：提升 Cargo.toml 的 version 并提交
# 3) 一键构建 + 生成 dist/mod-payload.zip、dist/manifest.json + 创建 GitHub Release（tag = v<安装器版本>）
powershell -ExecutionPolicy Bypass -File scripts\release.ps1
```

也可以推送 `v*` 标签，由 `.github/workflows/release.yml` 在 GitHub Actions 上构建并发布同一个 Release（资产：`agent17-mod-installer.exe`、`agent17-mod-cli.exe`、`mod-payload.zip`、`manifest.json`）。

## 版本判定规则

只允许在 **Agent17 0.26.10** 上安装，判定来源按优先级：

1. `game/cache/build_info.json` 的 `version` 字段（Ren'Py 构建信息，如 `"version": "0.26.10"`）
2. 找不到时退回 `log.txt`：查找 `Agent17 x.y.z` 行，或前 40 行内单独成行的版本号
3. 两处都没有 → 显示「未检测到版本信息」，禁用安装，并提示先启动一次游戏生成 `log.txt` 后重新检测

版本明确不是 `0.26.10` 时直接阻止安装；卸载只要求目录有效（即使游戏已更新，也能卸掉 MOD 并还原备份）。目录名里的版本号（如 `Agent17-0.26.10-pc`）只作为未知版本时的提示，不作为放行依据。

## 安装 / 卸载细节

- **安装**：
  1. 首次安装时把将被覆盖的文件与 `cheat_assets` 目录备份到 `<游戏目录>\.agent17_mod\backup\`，并写入 `<游戏目录>\.agent17_mod\manifest.txt`（记录每个文件的相对路径、安装前是否存在、MOD 版本）。
  2. 之后重复安装只更新文件并保留首次备份，不覆盖原始备份。
  3. 清空并重建 `game/script/ActorScript/cheat_assets/`，然后写入全部负载文件。
  4. 删除 `game/script/ActorScript/cheat_menu.rpyc`、`game/script/Menu/homemenu.rpyc`，由游戏下次启动自动重新编译。
- **卸载**：
  1. 有清单：按清单把 `cheat_assets` 目录和各文件还原为安装前的版本；安装前不存在的文件则删除；删除旧 `.rpyc`；移除 `.agent17_mod/`。
  2. 无清单（例如手动复制过旧版）：只删除与本 MOD 内容完全一致的文件及空目录，内容不同的文件保留并在日志中列出。
- 安装与卸载都不修改 `game/saves/`、`game/archive.rpa` 或 `game/cache/`。

## CLI

```text
agent17-mod-cli payload
agent17-mod-cli check     <游戏目录>
agent17-mod-cli install   <游戏目录>
agent17-mod-cli uninstall <游戏目录>
agent17-mod-cli check-update
agent17-mod-cli update-mod <游戏目录>
agent17-mod-cli download-installer <输出路径>
agent17-mod-cli self-update
```

- `check`：只读检测；目录有效且版本为 0.26.10 时退出码 0，否则 1
- `check-update`：拉取 `manifest.json`，打印本地 / 远端版本与是否有更新
- `update-mod <dir>`：有新版 MOD 时下载校验并安装到游戏目录
- `download-installer <out>`：下载新版安装器到指定路径（校验 SHA-256）
- `self-update`：下载并替换当前安装器，自动启动新版本
- 输出为中文文本，编码 UTF-8

## 测试

```powershell
cargo test
```

单元测试覆盖：路径沙箱、版本号提取、`build_info.json` 字段解析、负载完整性（30 个文件）、版本比较、SHA-256、`manifest.json` 解析、MOD 压缩包路径 / 必需文件校验。

另用临时夹具目录与本地 HTTP 更新源做过端到端验证（不修改真实游戏目录）：

| 场景 | 结果 |
| --- | --- |
| 干净 0.26.10 | 检测通过；安装写入 30 个文件且与负载逐字节一致；重复安装幂等；卸载后文件与 `.agent17_mod` 全部清除 |
| 已装旧版 v7.4.5 修改器 | 检测为旧版；安装前备份旧文件与目录；卸载后旧文件逐字节还原 |
| 版本 0.25.0 | 检测报版本不匹配；安装被阻止且不写任何文件 |
| 无 `build_info.json`、仅 `log.txt` | 从 `log.txt` 识别 0.26.10，可安装 / 卸载 |
| 无任何版本信息 | 阻止安装并提示先启动一次游戏 |
| 删除 `.agent17_mod` 后卸载 | 删除内容一致的文件，保留被改动过的 `homemenu.rpy` |
| GitHub Release `check-update` | 与最新发布一致时报告已是最新 |
| 任务页（v7.2） | 708 个任务：全部 708 / 已完成 7 / 进行中 8 / 未开始 693；点三种筛选后逐条符合分类；搜索 Erica 得 14 条且再叠「已完成」得 3 条（q_erica_1..3）；`q_anriel_16` → `Anriel / 鹦鹉`、`card_nora_save` → `Nora / Adele`、`q_money_1` → 空；开始 `q_money_2` 后进行中 8→9 且筛选可见，一键完成后已完成 7→8 且筛选可见 |
| 摄像机房间安装（v7.3） | 一键安装全部 → `installed=8` 且 8 个机位 `GetItem()` 为 `ItemData("hiden_camera")`；单拆卫生间 8→7→撤销回 8；全部拆除 8→0→撤销回 8；单装 Anriel 的房间 0→1→撤销回 0；解锁电脑 App 后 `q_camera_anriel1/2` 均 `tesk=3`、`q_camera_anriel3/katarina1/zuzana1` 的 `IsHaveQuest=True`，撤销回 0；以上两种状态下 store pickle 均 `err=None` |
| 存档 pickle（v7.1） | 安装「酒局」胜率 hook + 摄像机永远有电后，`dump((roots, log))`（与 `renpy.save` 同一序列化路径）成功；v7.0 会报 `Can't get local object ..._cheat_tick` 导致存档崩溃 |
| 本地清单模拟新版本 | 检测到注入器 / MOD 更新；`update-mod` 下载校验并安装新版 MOD；`download-installer` 校验并保存新版 exe；SHA-256 不匹配时拒绝 |
