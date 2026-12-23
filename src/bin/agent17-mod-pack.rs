//! Release 打包工具：从 `mod/game` 生成 `dist/mod-payload.zip`，并计算校验值写出 `dist/manifest.json`。
//!
//! 用法（先 `cargo build --release` 生成 dist/agent17-mod-installer.exe）：
//!   cargo run --release --bin agent17-mod-pack

use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};

use agent17_mod_installer as core;

const MOD_NOTES: &str = "MOD v7.3：摄像机页新增「房间安装」——一键安装全部摄像头 / 全部拆除 / 每行单独安装、拆除（等价于游戏内 SetCamera(room, ItemData(\"hiden_camera\"))，无需任务 q_camera_anriel1、无需身处房间、不消耗物品），并新增「解锁电脑摄像头 App」（直接完成 q_camera_anriel1 / q_camera_anriel2，解锁 spy_camera.exe 与后续观看任务）；安装、拆除、解锁均可撤销。安装器 v1.4.0（沿用自动更新）。---- 修复「任务」页——进行中 / 已完成 / 未开始 状态筛选按真实数据 gd_InventoryQuest 的 tesk 判定（进行中含前置任务已解锁的后续任务，与原版 QuestData.IsInProgress 一致），并显示每个任务的关联人物（目标人物 / 图标人物 / 移动人物 / 任务名中的角色），搜索框可直接搜人物名。安装器 v1.3.0（沿用自动更新）。---- v7.1 说明：修复 v6/v7.0 在打开过「酒局」页后保存 / 自动存档时崩溃的问题（不再替换 store 里的 tick_paper_rock_scissonrs / check_dice_game，存档可正常 pickling）；保留「摄像机」页（微型摄像机永远有电：Anriel 家 8 个机位电量锁定 9999999，跨天不掉电）与「酒局」页（回合 / 抽牌数 / 候选牌胜率 / 酒量；猜拳、骰子、猜杯子按实际游玩结果判定）。安装器 v1.2.0：内置修改器 MOD 安装 / 卸载 / 备份还原 + GitHub 自动更新。";

fn collect(root: &Path, dir: &Path, out: &mut Vec<(String, PathBuf)>) {
    let mut paths: Vec<PathBuf> = fs::read_dir(dir)
        .unwrap_or_else(|e| panic!("read {}: {}", dir.display(), e))
        .filter_map(|e| e.ok().map(|e| e.path()))
        .collect();
    paths.sort();
    for p in paths {
        if p.is_dir() {
            collect(root, &p, out);
        } else if p.is_file() {
            let rel = p
                .strip_prefix(root)
                .expect("under mod/game")
                .to_string_lossy()
                .replace('\\', "/");
            out.push((rel, p));
        }
    }
}

fn main() {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let mod_game = root.join("mod").join("game");
    let dist = root.join("dist");
    fs::create_dir_all(&dist).expect("create dist dir");

    let mut entries: Vec<(String, PathBuf)> = Vec::new();
    collect(&mod_game, &mod_game, &mut entries);
    entries.sort_by(|a, b| a.0.cmp(&b.0));
    if entries.is_empty() {
        panic!("mod/game 为空");
    }

    // 1. mod-payload.zip（条目名 game/script/...，正斜杠）
    let zip_path = dist.join("mod-payload.zip");
    {
        let f = fs::File::create(&zip_path).expect("create mod-payload.zip");
        let mut w = zip::ZipWriter::new(f);
        let opts = zip::write::SimpleFileOptions::default()
            .compression_method(zip::CompressionMethod::Deflated);
        for (rel, abs) in &entries {
            let data = fs::read(abs).unwrap_or_else(|e| panic!("read {}: {}", abs.display(), e));
            w.start_file(format!("game/{}", rel), opts).expect("start zip entry");
            w.write_all(&data).expect("write zip entry");
        }
        w.finish().expect("finish zip");
    }
    let zip_bytes = fs::read(&zip_path).expect("read zip");
    drop(entries);

    // 2. 安装器 exe（需先构建 release）
    let installer_path = dist.join("agent17-mod-installer.exe");
    let installer_bytes = fs::read(&installer_path).unwrap_or_else(|e| {
        panic!(
            "缺少 {}（请先执行 cargo build --release 并复制到 dist）：{}",
            installer_path.display(),
            e
        )
    });

    // 3. manifest.json
    let manifest = serde_json::json!({
        "schema": 1,
        "notes": MOD_NOTES,
        "installer": {
            "version": core::update::INSTALLER_VERSION,
            "asset": "agent17-mod-installer.exe",
            "sha256": core::update::sha256_hex(&installer_bytes),
            "size": installer_bytes.len(),
        },
        "mod": {
            "version": core::MOD_VERSION,
            "asset": "mod-payload.zip",
            "sha256": core::update::sha256_hex(&zip_bytes),
            "size": zip_bytes.len(),
        }
    });
    let manifest_path = dist.join("manifest.json");
    fs::write(
        &manifest_path,
        serde_json::to_string_pretty(&manifest).expect("serialize manifest") + "\n",
    )
    .expect("write manifest.json");

    println!("tag: v{}", core::update::INSTALLER_VERSION);
    println!("mod version: {}", core::MOD_VERSION);
    println!("mod-payload.zip: {} bytes sha256={}", zip_bytes.len(), core::update::sha256_hex(&zip_bytes));
    println!("installer exe:   {} bytes sha256={}", installer_bytes.len(), core::update::sha256_hex(&installer_bytes));
    println!("manifest: {}", manifest_path.display());
}
