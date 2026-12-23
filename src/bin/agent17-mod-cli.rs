use std::path::PathBuf;
use std::process::ExitCode;

use agent17_mod_installer as core;
use agent17_mod_installer::update;

fn usage() {
    println!(
        "Agent17 MOD 安装器 CLI（安装器 v{}，MOD v{}，目标游戏 {}）",
        update::INSTALLER_VERSION,
        core::MOD_VERSION,
        core::TARGET_GAME_VERSION
    );
    println!();
    println!("用法:");
    println!("  agent17-mod-cli payload");
    println!("  agent17-mod-cli check     <游戏目录>");
    println!("  agent17-mod-cli install   <游戏目录>");
    println!("  agent17-mod-cli uninstall <游戏目录>");
    println!("  agent17-mod-cli check-update");
    println!("  agent17-mod-cli update-mod        <游戏目录>");
    println!("  agent17-mod-cli download-installer <输出路径>");
    println!("  agent17-mod-cli self-update");
    println!();
    println!("说明:");
    println!("  check        只读检测目录结构、游戏版本（需为 {}）与 MOD 状态", core::TARGET_GAME_VERSION);
    println!("  install      校验版本后把内置 MOD 写入游戏目录（首次安装会备份原文件到 .agent17_mod/）");
    println!("  uninstall    按安装备份还原到安装前状态；无备份时只删除与本 MOD 内容一致的文件");
    println!("  check-update 从 GitHub Release 拉取 manifest.json，比较安装器与 MOD 版本");
    println!("  update-mod   检测到新版 MOD 时下载 mod-payload.zip（SHA-256 校验）并安装到游戏目录");
    println!("  download-installer 把新版安装器下载到指定路径（校验 SHA-256）");
    println!("  self-update  下载并替换当前安装器（自动重启新版本）");
    println!();
    println!("更新源: {}", update::base_url());
    println!("可用环境变量 AGENT17_UPDATE_BASE_URL 覆盖更新源（本地测试用）。");
}

fn print_info(info: &core::DetectInfo) {
    println!("== 检测 ==");
    println!("目录    : {}", if info.dir.is_empty() { "(空)" } else { info.dir.as_str() });
    if info.dir.is_empty() {
        println!("结果    : 尚未选择目录");
        return;
    }
    if info.valid {
        println!(
            "目录结构: [OK] Agent17.exe / game/{}",
            if info.has_archive {
                " / archive.rpa"
            } else {
                "（未找到 archive.rpa）"
            }
        );
    } else {
        let missing: Vec<&str> = [
            (!info.has_exe).then_some("Agent17.exe"),
            (!info.has_game_dir).then_some("game/ 目录"),
        ]
        .into_iter()
        .flatten()
        .collect();
        println!("目录结构: [X] 缺少 {}", missing.join("、"));
        return;
    }
    let vt = if info.version_ok { "[OK]" } else { "[X]" };
    println!("游戏版本: {} {}", vt, info.version_message());
    if let Some(v) = &info.dir_name_hint {
        println!("目录名提示: {}", v);
    }
    match &info.engine {
        Some(e) if info.engine_ok => println!("脚本引擎: [OK] Ren'Py {}", e),
        Some(e) => println!("脚本引擎: [!] Ren'Py {}（MOD 打包环境为 {}）", e, core::TARGET_ENGINE_VERSION),
        None => println!("脚本引擎: [!] 未找到 game/script_version.txt"),
    }
    match info.mod_state {
        core::ModState::NotInstalled => println!("MOD 状态: 未安装"),
        core::ModState::InstalledCurrent => println!(
            "MOD 状态: [OK] 已安装 MOD v{}（{}/{} 个文件与当前负载一致）",
            info.installed_version.as_deref().unwrap_or(core::MOD_VERSION),
            info.mod_files_matching,
            core::PAYLOAD_FILES.len()
        ),
        core::ModState::InstalledOther => {
            if let Some(v) = &info.installed_version {
                println!("MOD 状态: [!] 已安装 MOD v{}（文件或备份与当前负载不一致，可覆盖安装 / 卸载还原）", v);
            } else {
                println!("MOD 状态: [!] 检测到旧版或手动安装的修改器文件（安装前会备份，可卸载还原）");
            }
        }
    }
    println!(
        "安装备份: {}",
        if info.backup_present {
            "有（.agent17_mod/manifest.txt）"
        } else {
            "无"
        }
    );
    for n in &info.notes {
        println!("注意    : {}", n);
    }
    println!(
        "游戏进程: {}",
        if core::is_game_running() {
            "运行中（安装 / 卸载后需重启游戏生效）"
        } else {
            "未运行"
        }
    );
    match info.install_blocker() {
        None => println!("安装条件: [OK] 可安装"),
        Some(reason) => println!("安装条件: [X] {}", reason),
    }
}

fn print_check(check: &update::UpdateCheck) {
    println!("更新源  : {}", update::base_url());
    println!("安装器  : 本地 v{}", update::INSTALLER_VERSION);
    match &check.manifest.installer {
        Some(a) => println!("          远端 v{}（{}，{} 字节）", a.version, a.asset, a.size),
        None => println!("          远端清单未提供安装器"),
    }
    match &check.installer_update {
        Some(a) => println!("          [有更新] 注入器 v{} → v{}", update::INSTALLER_VERSION, a.version),
        None => println!("          [已是最新]"),
    }
    println!("MOD     : 本地 v{}（内嵌负载）", core::MOD_VERSION);
    match &check.manifest.mod_asset {
        Some(a) => println!("          远端 v{}（{}，{} 字节）", a.version, a.asset, a.size),
        None => println!("          远端清单未提供 MOD"),
    }
    match &check.mod_update {
        Some(a) => println!("          [有更新] MOD v{} → v{}", core::MOD_VERSION, a.version),
        None => println!("          [已是最新]"),
    }
    if !check.manifest.notes.is_empty() {
        println!("更新说明: {}", check.manifest.notes);
    }
}

fn main() -> ExitCode {
    update::cleanup_old_installer();
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.is_empty() || args[0] == "-h" || args[0] == "--help" || args[0] == "help" {
        usage();
        return ExitCode::SUCCESS;
    }

    let cmd = args[0].as_str();
    if cmd == "payload" {
        let (n, b) = core::payload_summary();
        println!("内置负载：{} 个文件，共 {} 字节（MOD v{}）", n, b, core::MOD_VERSION);
        for f in core::PAYLOAD_FILES {
            println!("  {:>8}  {}", f.data.len(), f.path);
        }
        for d in core::MANAGED_DIRS {
            println!("  [整目录管理] {}/", d);
        }
        return ExitCode::SUCCESS;
    }

    if cmd == "check-update" {
        match update::check_for_updates(core::MOD_VERSION) {
            Ok(check) => {
                print_check(&check);
                if check.has_any() {
                    println!("结果    : [有更新] 可执行 update-mod <游戏目录> 或 self-update（GUI 会自动提示）");
                } else {
                    println!("结果    : [OK] 已是最新");
                }
                return ExitCode::SUCCESS;
            }
            Err(e) => {
                eprintln!("[检查更新失败] {}", e);
                return ExitCode::from(1);
            }
        }
    }

    if cmd == "download-installer" {
        let out = match args.get(1) {
            Some(p) => PathBuf::from(p.trim().trim_matches('"')),
            None => {
                eprintln!("缺少参数：<输出路径>");
                return ExitCode::from(2);
            }
        };
        match update::check_for_updates(core::MOD_VERSION) {
            Ok(check) => match &check.installer_update {
                Some(asset) => match update::download_installer_to(asset, &out) {
                    Ok(()) => {
                        println!("[OK] 已下载新版安装器 v{} → {}（SHA-256 校验通过）", asset.version, out.display());
                        ExitCode::SUCCESS
                    }
                    Err(e) => {
                        eprintln!("[下载失败] {}", e);
                        ExitCode::from(1)
                    }
                },
                None => {
                    println!("安装器已是最新（v{}），无需下载", update::INSTALLER_VERSION);
                    ExitCode::SUCCESS
                }
            },
            Err(e) => {
                eprintln!("[检查更新失败] {}", e);
                ExitCode::from(1)
            }
        }
    } else if cmd == "self-update" {
        match update::check_for_updates(core::MOD_VERSION) {
            Ok(check) => match &check.installer_update {
                Some(asset) => match update::installer_self_update(asset) {
                    Ok(()) => {
                        println!("[OK] 安装器已更新到 v{} 并启动新版本，当前进程退出。", asset.version);
                        ExitCode::SUCCESS
                    }
                    Err(e) => {
                        eprintln!("[自更新失败] {}", e);
                        ExitCode::from(1)
                    }
                },
                None => {
                    println!("安装器已是最新（v{}）", update::INSTALLER_VERSION);
                    ExitCode::SUCCESS
                }
            },
            Err(e) => {
                eprintln!("[检查更新失败] {}", e);
                ExitCode::from(1)
            }
        }
    } else if !matches!(cmd, "check" | "install" | "uninstall" | "update-mod") {
        eprintln!("未知命令：{}", cmd);
        usage();
        ExitCode::from(2)
    } else {
        let dir = match args.get(1) {
            Some(d) => PathBuf::from(d.trim().trim_matches('"')),
            None => {
                eprintln!("缺少参数：<游戏目录>");
                usage();
                return ExitCode::from(2);
            }
        };

        if cmd == "update-mod" {
            match update::check_for_updates(core::MOD_VERSION) {
                Ok(check) => match &check.mod_update {
                    Some(asset) => {
                        println!("发现 MOD 新版本 v{}（当前 v{}），开始下载并更新…", asset.version, core::MOD_VERSION);
                        match update::update_mod(&dir, asset) {
                            Ok(res) => {
                                println!("== {} ==", res.report.title);
                                for l in &res.report.lines {
                                    println!("  {}", l);
                                }
                                println!("[OK] MOD 已更新到 v{}（{} 个文件，{} 字节）", res.version, res.report.files_written, res.report.bytes_written);
                                ExitCode::SUCCESS
                            }
                            Err(e) => {
                                eprintln!("[更新 MOD 失败] {}", e);
                                ExitCode::from(1)
                            }
                        }
                    }
                    None => {
                        println!("MOD 已是最新（v{}，远端 v{}），无需更新", core::MOD_VERSION, check.manifest.mod_asset.as_ref().map(|a| a.version.as_str()).unwrap_or("?"));
                        ExitCode::SUCCESS
                    }
                },
                Err(e) => {
                    eprintln!("[检查更新失败] {}", e);
                    ExitCode::from(1)
                }
            }
        } else {
            let info = core::detect(&dir);
            print_info(&info);

            if cmd == "check" {
                return if info.can_install() {
                    println!("结果    : [OK] 目录有效，版本匹配，可安装");
                    ExitCode::SUCCESS
                } else {
                    println!("结果    : [X] 不满足安装条件");
                    ExitCode::from(1)
                };
            }

            println!();
            if cmd == "install" {
                match core::install(&dir) {
                    Ok(rep) => {
                        println!("== {} ==", rep.title);
                        for l in &rep.lines {
                            println!("  {}", l);
                        }
                        ExitCode::SUCCESS
                    }
                    Err(e) => {
                        eprintln!("[安装失败] {}", e);
                        ExitCode::from(1)
                    }
                }
            } else {
                match core::uninstall(&dir) {
                    Ok(rep) => {
                        println!("== {} ==", rep.title);
                        for l in &rep.lines {
                            println!("  {}", l);
                        }
                        ExitCode::SUCCESS
                    }
                    Err(e) => {
                        eprintln!("[卸载失败] {}", e);
                        ExitCode::from(1)
                    }
                }
            }
        }
    }
}
