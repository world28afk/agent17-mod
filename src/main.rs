#![windows_subsystem = "windows"]

use std::path::{Path, PathBuf};
use std::sync::mpsc;
use std::sync::Arc;
use std::time::Instant;

use eframe::egui::{self, Color32, FontData, FontDefinitions, FontFamily, RichText, Stroke};

use agent17_mod_installer as core;
use agent17_mod_installer::update;

const BG: Color32 = Color32::from_rgb(11, 15, 24);
const CARD: Color32 = Color32::from_rgb(18, 24, 38);
const CARD_BORDER: Color32 = Color32::from_rgb(38, 48, 72);
const ACCENT: Color32 = Color32::from_rgb(242, 184, 75);
const ACCENT_DARK: Color32 = Color32::from_rgb(32, 25, 10);
const TEXT: Color32 = Color32::from_rgb(226, 233, 246);
const MUTED: Color32 = Color32::from_rgb(139, 152, 176);
const OK: Color32 = Color32::from_rgb(111, 207, 151);
const WARN: Color32 = Color32::from_rgb(242, 184, 75);
const BAD: Color32 = Color32::from_rgb(242, 121, 131);

#[derive(Clone, Copy)]
enum LogKind {
    Info,
    Ok,
    Err,
}

enum UpdateMsg {
    ModDone(Result<update::ModUpdateResult, String>),
    SelfDone(Result<(), String>),
    Finished,
}

struct InstallerApp {
    dir_input: String,
    detected_input: String,
    info: core::DetectInfo,
    logs: Vec<(LogKind, String)>,
    confirm_uninstall: bool,
    // ---- 自动更新 / 运行时负载 ----
    payload: Vec<core::OwnedFile>,
    mod_version: String,
    check_rx: Option<mpsc::Receiver<Result<update::UpdateCheck, String>>>,
    update_rx: Option<mpsc::Receiver<UpdateMsg>>,
    checking: bool,
    updating: bool,
    update_check: Option<update::UpdateCheck>,
    update_error: Option<String>,
    show_update_dialog: bool,
    last_update_checked: Option<Instant>,
}

impl InstallerApp {
    fn new(cc: &eframe::CreationContext<'_>) -> Self {
        let font_loaded = setup_fonts(&cc.egui_ctx);
        setup_style(&cc.egui_ctx);

        let initial = core::auto_locate()
            .map(|p| p.display().to_string())
            .unwrap_or_default();
        let payload = core::embedded_files();
        let mod_version = core::MOD_VERSION.to_string();
        let info = if initial.is_empty() {
            core::DetectInfo::default()
        } else {
            core::detect_files(Path::new(&initial), &payload)
        };

        let (n, b) = payload_summary(&payload);
        let mut logs: Vec<(LogKind, String)> = vec![(
            LogKind::Info,
            format!(
                "安装器 v{} 已启动：内置 MOD v{}（{} 个文件，{} KB），目标游戏 Agent17 {}。",
                update::INSTALLER_VERSION,
                mod_version,
                n,
                (b + 1023) / 1024,
                core::TARGET_GAME_VERSION
            ),
        )];
        if initial.is_empty() {
            logs.push((
                LogKind::Info,
                "未自动找到游戏目录，请点击「浏览…」手动选择 Agent17 根目录（含 Agent17.exe 的文件夹）。"
                    .to_string(),
            ));
        } else {
            logs.push((LogKind::Info, format!("自动定位到候选目录：{}", initial)));
            if info.can_install() {
                logs.push((
                    LogKind::Ok,
                    format!("版本校验通过：Agent17 {}。", core::TARGET_GAME_VERSION),
                ));
            } else if let Some(reason) = info.install_blocker() {
                logs.push((LogKind::Err, reason));
            }
        }
        if !font_loaded {
            logs.push((
                LogKind::Err,
                "未找到系统中文字体（msyh.ttc / Deng.ttf / simhei.ttf），界面中文可能显示为方块。"
                    .to_string(),
            ));
        }
        if core::is_game_running() {
            logs.push((
                LogKind::Info,
                "检测到 Agent17 正在运行：安装 / 卸载 / MOD 更新会在下次启动游戏时生效。".to_string(),
            ));
        }

        let mut app = Self {
            detected_input: initial.clone(),
            dir_input: initial,
            info,
            logs,
            confirm_uninstall: false,
            payload,
            mod_version,
            check_rx: None,
            update_rx: None,
            checking: false,
            updating: false,
            update_check: None,
            update_error: None,
            show_update_dialog: false,
            last_update_checked: None,
        };
        // 启动后自动在后台检查 GitHub 更新（失败只写日志，不打扰使用）
        app.push_log(LogKind::Info, "正在后台检查 GitHub 更新…");
        app.start_check(&cc.egui_ctx);
        app
    }

    fn current_path(&self) -> PathBuf {
        PathBuf::from(self.dir_input.trim().trim_matches('"').to_string())
    }

    fn push_log(&mut self, kind: LogKind, text: impl Into<String>) {
        self.logs.push((kind, text.into()));
        if self.logs.len() > 400 {
            let drop = self.logs.len() - 400;
            self.logs.drain(0..drop);
        }
    }

    fn refresh(&mut self) {
        self.detected_input = self.dir_input.clone();
        self.confirm_uninstall = false;
        let path = self.current_path();
        let s = path.display().to_string();
        self.info = if s.trim().is_empty() {
            core::DetectInfo::default()
        } else {
            core::detect_files(Path::new(&s), &self.payload)
        };
    }

    // ---------------- 自动更新 ----------------

    fn start_check(&mut self, ctx: &egui::Context) {
        if self.checking {
            return;
        }
        self.checking = true;
        let (tx, rx) = mpsc::channel();
        self.check_rx = Some(rx);
        let cur_mod = self.mod_version.clone();
        let ctx2 = ctx.clone();
        std::thread::spawn(move || {
            let res = update::check_for_updates(&cur_mod);
            let _ = tx.send(res);
            ctx2.request_repaint();
        });
    }

    fn spawn_update_job(
        &mut self,
        ctx: &egui::Context,
        check: &update::UpdateCheck,
        do_mod: bool,
        do_installer: bool,
    ) {
        if self.updating {
            return;
        }
        let (tx, rx) = mpsc::channel();
        self.update_rx = Some(rx);
        self.updating = true;
        let ctx2 = ctx.clone();
        let dir = self.current_path();
        let can_mod = self.info.can_install();
        let mod_asset = check.mod_update.clone();
        let ins_asset = check.installer_update.clone();
        let mut what: Vec<&str> = Vec::new();
        if do_mod {
            what.push("MOD");
        }
        if do_installer {
            what.push("注入器");
        }
        self.push_log(
            LogKind::Info,
            format!("开始下载并更新：{}（校验 SHA-256 后应用）", what.join(" + ")),
        );
        std::thread::spawn(move || {
            if do_mod {
                if let Some(asset) = mod_asset {
                    if !can_mod {
                        let _ = tx.send(UpdateMsg::ModDone(Err(
                            "未选择有效的 Agent17 0.26.10 游戏目录，已跳过 MOD 更新".to_string(),
                        )));
                    } else {
                        let res = update::update_mod(&dir, &asset);
                        let _ = tx.send(UpdateMsg::ModDone(res));
                    }
                    ctx2.request_repaint();
                }
            }
            if do_installer {
                if let Some(asset) = ins_asset {
                    let res = update::installer_self_update(&asset);
                    let _ = tx.send(UpdateMsg::SelfDone(res));
                    ctx2.request_repaint();
                }
            }
            let _ = tx.send(UpdateMsg::Finished);
            ctx2.request_repaint();
        });
    }

    fn poll_background(&mut self, ctx: &egui::Context) {
        // 1. 检查更新结果
        let mut got_check: Option<Result<update::UpdateCheck, String>> = None;
        if let Some(rx) = &self.check_rx {
            match rx.try_recv() {
                Ok(res) => got_check = Some(res),
                Err(mpsc::TryRecvError::Empty) => {}
                Err(mpsc::TryRecvError::Disconnected) => {
                    self.check_rx = None;
                    self.checking = false;
                }
            }
        }
        if let Some(res) = got_check {
            self.check_rx = None;
            self.checking = false;
            self.last_update_checked = Some(Instant::now());
            match res {
                Ok(check) => {
                    self.update_error = None;
                    if check.has_any() {
                        let mut parts: Vec<String> = Vec::new();
                        if let Some(a) = &check.installer_update {
                            parts.push(format!("注入器 v{} → v{}", update::INSTALLER_VERSION, a.version));
                        }
                        if let Some(a) = &check.mod_update {
                            parts.push(format!("MOD v{} → v{}", self.mod_version, a.version));
                        }
                        self.push_log(LogKind::Ok, format!("发现 GitHub 新版本：{}", parts.join("；")));
                        self.update_check = Some(check);
                        self.show_update_dialog = true;
                    } else {
                        self.push_log(
                            LogKind::Ok,
                            format!(
                                "检查更新完成：已是最新（注入器 v{}，MOD v{}）",
                                update::INSTALLER_VERSION,
                                self.mod_version
                            ),
                        );
                        self.update_check = Some(check);
                        self.show_update_dialog = false;
                    }
                }
                Err(e) => {
                    self.update_error = Some(e.clone());
                    self.push_log(LogKind::Info, format!("检查更新失败（不影响安装 / 卸载）：{}", e));
                }
            }
        }

        // 2. 更新任务消息
        let mut msgs: Vec<UpdateMsg> = Vec::new();
        let mut disconnected = false;
        if let Some(rx) = &self.update_rx {
            loop {
                match rx.try_recv() {
                    Ok(m) => msgs.push(m),
                    Err(mpsc::TryRecvError::Empty) => break,
                    Err(mpsc::TryRecvError::Disconnected) => {
                        disconnected = true;
                        break;
                    }
                }
            }
        }
        if disconnected {
            self.update_rx = None;
            self.updating = false;
        }
        let mut close_now = false;
        for m in msgs {
            match m {
                UpdateMsg::ModDone(Ok(res)) => {
                    for l in &res.report.lines {
                        self.push_log(LogKind::Ok, l.clone());
                    }
                    self.push_log(
                        LogKind::Ok,
                        format!(
                            "{}：{} 个文件，{} 字节（来自 GitHub Release）",
                            res.report.title, res.report.files_written, res.report.bytes_written
                        ),
                    );
                    self.payload = res.files;
                    self.mod_version = res.version.clone();
                    self.push_log(
                        LogKind::Ok,
                        format!("MOD 已更新到 v{}（重启 Agent17 后生效）", self.mod_version),
                    );
                    if let Some(check) = &mut self.update_check {
                        let still = check
                            .mod_update
                            .as_ref()
                            .map(|a| update::compare_versions(&a.version, &self.mod_version) == std::cmp::Ordering::Greater)
                            .unwrap_or(false);
                        if !still {
                            check.mod_update = None;
                            if check.installer_update.is_none() {
                                check.mod_update = None;
                            }
                        }
                    }
                    self.refresh();
                }
                UpdateMsg::ModDone(Err(e)) => {
                    self.push_log(LogKind::Err, format!("MOD 更新失败：{}", e));
                }
                UpdateMsg::SelfDone(Ok(())) => {
                    self.push_log(LogKind::Ok, "注入器已更新并启动新版本，当前窗口即将关闭…");
                    if let Some(check) = &mut self.update_check {
                        check.installer_update = None;
                    }
                    close_now = true;
                }
                UpdateMsg::SelfDone(Err(e)) => {
                    self.push_log(LogKind::Err, format!("注入器自更新失败：{}", e));
                }
                UpdateMsg::Finished => {
                    self.updating = false;
                    self.update_rx = None;
                }
            }
        }
        if close_now {
            self.show_update_dialog = false;
            ctx.send_viewport_cmd(egui::ViewportCommand::Close);
        }
    }

    fn update_dialog(&mut self, ctx: &egui::Context) {
        if !self.show_update_dialog {
            return;
        }
        let check = match self.update_check.clone() {
            Some(c) => c,
            None => {
                self.show_update_dialog = false;
                return;
            }
        };
        let has_ins = check.installer_update.is_some();
        let has_mod = check.mod_update.is_some();
        if !has_ins && !has_mod {
            self.show_update_dialog = false;
            return;
        }
        let can_install = self.info.can_install();
        let busy = self.updating;
        let mut action: Option<(bool, bool)> = None;
        let mut close = false;

        egui::Window::new("发现新版本")
            .collapsible(false)
            .resizable(false)
            .anchor(egui::Align2::CENTER_CENTER, [0.0, 0.0])
            .min_width(540.0)
            .max_width(580.0)
            .show(ctx, |ui| {
                ui.label(RichText::new("发现 GitHub 新版本").size(18.0).strong().color(ACCENT));
                ui.add_space(4.0);
                if let Some(a) = &check.installer_update {
                    ui.label(
                        RichText::new(format!(
                            "● 注入器：v{}  →  v{}（{:.1} MB）",
                            update::INSTALLER_VERSION,
                            a.version,
                            a.size as f64 / 1_048_576.0
                        ))
                        .size(14.0)
                        .color(TEXT),
                    );
                }
                if let Some(a) = &check.mod_update {
                    ui.label(
                        RichText::new(format!(
                            "● MOD：v{}  →  v{}（{} KB）",
                            self.mod_version,
                            a.version,
                            (a.size + 1023) / 1024
                        ))
                        .size(14.0)
                        .color(TEXT),
                    );
                }
                if !check.manifest.notes.is_empty() {
                    ui.add_space(4.0);
                    ui.label(
                        RichText::new(format!("更新说明：{}", check.manifest.notes))
                            .size(12.5)
                            .color(MUTED),
                    );
                }
                ui.add_space(6.0);
                ui.label(
                    RichText::new("更新 MOD：先从 GitHub 下载 mod-payload.zip 并校验 SHA-256，再按备份 / 清单逻辑写入游戏目录（重启游戏后生效）。")
                        .size(12.5)
                        .color(MUTED),
                );
                ui.label(
                    RichText::new("更新注入器：下载新版 exe 并校验 SHA-256，自动替换当前安装器并重新启动。")
                        .size(12.5)
                        .color(MUTED),
                );
                if has_mod && !can_install {
                    ui.label(
                        RichText::new(format!(
                            "当前游戏目录无效或版本不是 {}，暂时只能更新注入器；请先选择有效的游戏目录。",
                            core::TARGET_GAME_VERSION
                        ))
                        .size(12.5)
                        .color(WARN),
                    );
                }
                ui.add_space(8.0);
                ui.horizontal(|ui| {
                    if has_ins && has_mod && can_install {
                        let b = ui.add_enabled(
                            !busy,
                            egui::Button::new(RichText::new("全部更新").strong().color(ACCENT_DARK)).fill(ACCENT),
                        );
                        if b.clicked() {
                            action = Some((true, true));
                        }
                    }
                    if has_ins {
                        let label = if has_mod && can_install {
                            "仅更新注入器"
                        } else {
                            "更新注入器"
                        };
                        let b = ui.add_enabled(
                            !busy,
                            egui::Button::new(RichText::new(label).strong().color(ACCENT_DARK)).fill(ACCENT),
                        );
                        if b.clicked() {
                            action = Some((false, true));
                        }
                    }
                    if has_mod {
                        let label = if has_ins { "仅更新 MOD" } else { "更新 MOD" };
                        let b = ui.add_enabled(
                            !busy && can_install,
                            egui::Button::new(RichText::new(label).strong().color(ACCENT_DARK)).fill(ACCENT),
                        );
                        if b.clicked() {
                            action = Some((true, false));
                        }
                    }
                    if ui.add_enabled(!busy, egui::Button::new("稍后")).clicked() {
                        close = true;
                    }
                    if busy {
                        ui.spinner();
                        ui.label(RichText::new("正在下载并校验…").size(12.5).color(MUTED));
                    }
                });
            });

        if close {
            self.show_update_dialog = false;
        }
        if let Some((do_mod, do_ins)) = action {
            self.show_update_dialog = false;
            self.spawn_update_job(ctx, &check, do_mod, do_ins);
        }
    }

    // ---------------- 界面 ----------------

    fn header(&mut self, ui: &mut egui::Ui, ctx: &egui::Context) {
        let has_update = self.update_check.as_ref().map(|c| c.has_any()).unwrap_or(false);
        let mut start_check = false;
        let mut reopen = false;
        ui.horizontal(|ui| {
            ui.vertical(|ui| {
                ui.label(RichText::new("Agent17 MOD 安装器").size(26.0).strong().color(ACCENT));
                ui.label(
                    RichText::new(format!(
                        "安装器 v{} · 内置修改器 MOD v{}（酒局 / 摄像机）· 支持 GitHub 自动更新",
                        update::INSTALLER_VERSION,
                        self.mod_version
                    ))
                    .size(13.0)
                    .color(MUTED),
                );
            });
            ui.with_layout(egui::Layout::right_to_left(egui::Align::TOP), |ui| {
                egui::Frame::new()
                    .fill(Color32::from_rgb(30, 24, 12))
                    .stroke(Stroke::new(1.0_f32, ACCENT))
                    .corner_radius(6.0)
                    .inner_margin(egui::Margin::symmetric(10, 5))
                    .show(ui, |ui| {
                        ui.label(
                            RichText::new(format!("目标版本 {}", core::TARGET_GAME_VERSION))
                                .size(13.0)
                                .color(ACCENT),
                        );
                    });
                ui.add_space(6.0);
                if has_update {
                    let b = ui.add(
                        egui::Button::new(RichText::new("查看更新").strong().color(ACCENT_DARK)).fill(ACCENT),
                    );
                    if b.clicked() {
                        reopen = true;
                    }
                }
                let check_label = if self.checking { "检查中…" } else { "检查更新" };
                if ui
                    .add_enabled(!self.checking && !self.updating, egui::Button::new(check_label))
                    .clicked()
                {
                    start_check = true;
                }
                if has_update {
                    ui.label(RichText::new("有可用更新").size(12.5).color(WARN));
                } else if self.checking {
                    ui.label(RichText::new("检查更新中").size(12.5).color(MUTED));
                } else if self.update_error.is_some() {
                    ui.label(RichText::new("更新检查失败").size(12.5).color(MUTED))
                        .on_hover_text(self.update_error.clone().unwrap_or_default());
                } else if self.last_update_checked.is_some() {
                    ui.label(RichText::new("已是最新").size(12.5).color(OK));
                }
            });
        });
        if reopen {
            self.show_update_dialog = true;
        }
        if start_check {
            self.push_log(LogKind::Info, "正在检查 GitHub 更新…");
            self.start_check(ctx);
        }
    }

    fn dir_card(&mut self, ui: &mut egui::Ui) {
        card(ui, "游戏目录", |ui| {
            ui.add(
                egui::TextEdit::singleline(&mut self.dir_input)
                    .desired_width(f32::INFINITY)
                    .hint_text("例如 C:\\Games\\Agent17-0.26.10-pc（含 Agent17.exe 的文件夹）"),
            );
            ui.add_space(2.0);
            ui.horizontal(|ui| {
                let browse = ui.add(
                    egui::Button::new(RichText::new("浏览…").strong().color(ACCENT_DARK)).fill(ACCENT),
                );
                if browse.clicked() {
                    let start = self.current_path();
                    let mut dlg = rfd::FileDialog::new().set_title("选择 Agent17 游戏根目录");
                    if start.is_dir() {
                        dlg = dlg.set_directory(&start);
                    }
                    if let Some(p) = dlg.pick_folder() {
                        self.dir_input = p.display().to_string();
                        self.refresh();
                        self.push_log(LogKind::Info, format!("已选择目录：{}", self.dir_input));
                    }
                }
                if ui.button("自动检测").clicked() {
                    match core::auto_locate() {
                        Some(p) => {
                            self.dir_input = p.display().to_string();
                            self.refresh();
                            self.push_log(LogKind::Info, format!("自动定位到：{}", self.dir_input));
                        }
                        None => self.push_log(
                            LogKind::Err,
                            "未自动找到 Agent17 目录，请手动点击「浏览…」选择。",
                        ),
                    }
                }
                if ui.button("重新检测").clicked() {
                    self.refresh();
                    self.push_log(LogKind::Info, "已重新检测目录与版本。");
                }
                let cur = self.current_path();
                if ui
                    .add_enabled(cur.is_dir(), egui::Button::new("打开目录"))
                    .clicked()
                {
                    let _ = std::process::Command::new("explorer").arg(&cur).spawn();
                }
            });
            ui.add_space(4.0);

            if self.dir_input.trim().is_empty() {
                ui.label(
                    RichText::new("尚未选择目录。点击「浏览…」选择 Agent17 根目录（含 Agent17.exe）。")
                        .color(MUTED),
                );
                return;
            }
            let info = &self.info;
            if !info.valid {
                let missing: Vec<&str> = [
                    (!info.has_exe).then_some("Agent17.exe"),
                    (!info.has_game_dir).then_some("game/ 目录"),
                ]
                .into_iter()
                .flatten()
                .collect();
                status_row(ui, Some(false), "目录结构", &format!("无效：缺少 {}", missing.join("、")));
                ui.label(
                    RichText::new("请选择 Agent17 的游戏根目录（里面应能直接看到 Agent17.exe 和 game 文件夹）。")
                        .size(12.5)
                        .color(MUTED),
                );
                return;
            }

            status_row(ui, Some(true), "目录结构", "有效（已找到 Agent17.exe 与 game/）");

            let vt = if info.version_ok {
                format!("{} · 匹配目标版本", info.version_message())
            } else {
                info.version_message()
            };
            status_row(ui, Some(info.version_ok), "游戏版本", &vt);
            if !info.version_ok {
                if let Some(hint) = &info.dir_name_hint {
                    if info.version.is_none() {
                        ui.label(
                            RichText::new(format!(
                                "目录名提示为 {}，但缺少可验证的版本文件；请先启动一次游戏生成 log.txt 后点「重新检测」。",
                                hint
                            ))
                            .size(12.5)
                            .color(WARN),
                        );
                    }
                }
            }

            match &info.engine {
                Some(e) if info.engine_ok => {
                    status_row(ui, Some(true), "脚本引擎", &format!("Ren'Py {}", e))
                }
                Some(e) => status_row(
                    ui,
                    None,
                    "脚本引擎",
                    &format!("Ren'Py {}（MOD 打包环境为 {}，通常仍可运行）", e, core::TARGET_ENGINE_VERSION),
                ),
                None => status_row(ui, None, "脚本引擎", "未找到 game/script_version.txt"),
            }

            let payload_n = self.payload.len();
            match info.mod_state {
                core::ModState::InstalledCurrent => status_row(
                    ui,
                    Some(true),
                    "MOD 状态",
                    &format!(
                        "已安装 MOD v{}（{}/{} 个文件与当前负载一致）",
                        info.installed_version
                            .as_deref()
                            .unwrap_or(self.mod_version.as_str()),
                        info.mod_files_matching,
                        payload_n
                    ),
                ),
                core::ModState::InstalledOther => {
                    let text = match &info.installed_version {
                        Some(v) => format!(
                            "已安装 MOD v{}，但文件或备份与当前负载不一致（可覆盖安装 / 卸载还原；当前匹配 {}/{}）",
                            v, info.mod_files_matching, payload_n
                        ),
                        None => "检测到旧版或手动安装的修改器文件（安装前会自动备份，可卸载还原）"
                            .to_string(),
                    };
                    status_row(ui, None, "MOD 状态", &text);
                }
                core::ModState::NotInstalled => {
                    status_row(ui, None, "MOD 状态", "未安装（可安装）")
                }
            }
            if info.backup_present {
                status_row(
                    ui,
                    None,
                    "安装备份",
                    "已有 .agent17_mod 备份清单（卸载时按清单还原首次安装前的文件）",
                );
            }
            for n in &info.notes {
                ui.label(RichText::new(format!("· {}", n)).size(12.5).color(WARN));
            }
        });
    }

    fn action_card(&mut self, ui: &mut egui::Ui) {
        card(ui, "操作", |ui| {
            let can_install = self.info.can_install();
            let can_uninstall = self.info.can_uninstall();

            ui.horizontal(|ui| {
                let install_btn = egui::Button::new(
                    RichText::new("安装 / 更新 MOD")
                        .size(15.0)
                        .strong()
                        .color(ACCENT_DARK),
                )
                .fill(ACCENT)
                .min_size(egui::vec2(170.0, 38.0));
                let resp = ui
                    .add_enabled(can_install && !self.updating, install_btn)
                    .on_hover_text("把当前 MOD 负载（内嵌或从 GitHub 更新的版本）写入游戏目录；首次安装会先备份原文件");
                if resp.clicked() {
                    let p = self.current_path();
                    let payload = self.payload.clone();
                    let version = self.mod_version.clone();
                    self.push_log(
                        LogKind::Info,
                        format!("开始安装 MOD v{} 到：{}", version, p.display()),
                    );
                    match core::install_payload(&p, &payload, &version) {
                        Ok(rep) => {
                            for l in rep.lines {
                                self.push_log(LogKind::Ok, l);
                            }
                            self.push_log(
                                LogKind::Ok,
                                format!("{}：{} 个文件，{} 字节", rep.title, rep.files_written, rep.bytes_written),
                            );
                            if core::is_game_running() {
                                self.push_log(LogKind::Info, "Agent17 正在运行：请重启游戏后生效。");
                            }
                        }
                        Err(e) => self.push_log(LogKind::Err, format!("安装失败：{}", e)),
                    }
                    self.refresh();
                }

                let ulabel = if self.confirm_uninstall {
                    "再次点击确认卸载"
                } else {
                    "卸载 MOD"
                };
                let ufill = if self.confirm_uninstall {
                    Color32::from_rgb(140, 44, 54)
                } else {
                    Color32::from_rgb(56, 34, 44)
                };
                let uninstall_btn = egui::Button::new(RichText::new(ulabel).size(15.0).color(Color32::WHITE))
                    .fill(ufill)
                    .min_size(egui::vec2(160.0, 38.0));
                let resp = ui
                    .add_enabled(can_uninstall && !self.updating, uninstall_btn)
                    .on_hover_text("按安装备份还原到安装前的状态；不影响存档与 archive.rpa");
                if resp.clicked() {
                    if !self.confirm_uninstall {
                        self.confirm_uninstall = true;
                        self.push_log(
                            LogKind::Info,
                            "卸载会按备份还原 / 删除 MOD 文件（不影响存档与 archive.rpa）。再点一次「再次点击确认卸载」执行。",
                        );
                    } else {
                        self.confirm_uninstall = false;
                        let p = self.current_path();
                        self.push_log(LogKind::Info, format!("开始卸载：{}", p.display()));
                        match core::uninstall(&p) {
                            Ok(rep) => {
                                for l in rep.lines {
                                    self.push_log(LogKind::Ok, l);
                                }
                                self.push_log(LogKind::Ok, rep.title);
                                if core::is_game_running() {
                                    self.push_log(LogKind::Info, "Agent17 正在运行：请重启游戏后生效。");
                                }
                            }
                            Err(e) => self.push_log(LogKind::Err, format!("卸载失败：{}", e)),
                        }
                        self.refresh();
                    }
                }

                let (n, b) = payload_summary(&self.payload);
                ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                    ui.label(
                        RichText::new(format!("当前负载：{} 个文件 / {} KB", n, (b + 1023) / 1024))
                            .size(12.5)
                            .color(MUTED),
                    );
                });
            });

            if !can_install {
                if let Some(reason) = self.info.install_blocker() {
                    ui.label(RichText::new(format!("× 暂不能安装：{}", reason)).size(13.0).color(BAD));
                }
            }
            ui.label(
                RichText::new("只改 game/script 下的 MOD 文件及同名 .rpyc，不碰存档与 archive.rpa；安装或卸载后需重启游戏生效，游戏中按 F9 打开修改器。启动时与点「检查更新」时会从 GitHub Release 检查 MOD / 注入器更新，确认后自动下载校验并应用。")
                    .size(12.5)
                    .color(MUTED),
            );
        });
    }

    fn log_card(&mut self, ui: &mut egui::Ui) {
        card(ui, "日志", |ui| {
            egui::ScrollArea::vertical()
                .max_height(176.0)
                .auto_shrink([false, false])
                .stick_to_bottom(true)
                .show(ui, |ui| {
                    for (kind, line) in &self.logs {
                        let color = match kind {
                            LogKind::Info => MUTED,
                            LogKind::Ok => OK,
                            LogKind::Err => BAD,
                        };
                        ui.label(RichText::new(format!("· {}", line)).size(12.5).monospace().color(color));
                    }
                });
        });
    }
}

impl eframe::App for InstallerApp {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        self.poll_background(ctx);
        let path = self.current_path();
        let s = path.display().to_string();
        if self.dir_input != self.detected_input && s.trim() != self.detected_input.trim() {
            // 输入框内容变化（手动编辑）：实时重新检测
            self.refresh();
        }

        egui::CentralPanel::default()
            .frame(egui::Frame::new().fill(BG).inner_margin(egui::Margin::same(22)))
            .show(ctx, |ui| {
                self.header(ui, ctx);
                ui.add_space(8.0);
                self.dir_card(ui);
                ui.add_space(10.0);
                self.action_card(ui);
                ui.add_space(10.0);
                self.log_card(ui);
            });

        self.update_dialog(ctx);
    }
}

fn payload_summary(files: &[core::OwnedFile]) -> (usize, u64) {
    let bytes: u64 = files.iter().map(|f| f.data.len() as u64).sum();
    (files.len(), bytes)
}

fn card<R>(ui: &mut egui::Ui, title: &str, add: impl FnOnce(&mut egui::Ui) -> R) -> R {
    egui::Frame::new()
        .fill(CARD)
        .stroke(Stroke::new(1.0_f32, CARD_BORDER))
        .corner_radius(10.0)
        .inner_margin(egui::Margin::same(16))
        .show(ui, |ui| {
            ui.set_width(ui.available_width());
            ui.label(RichText::new(title).size(15.0).strong().color(ACCENT));
            ui.add_space(4.0);
            add(ui)
        })
        .inner
}

fn status_row(ui: &mut egui::Ui, state: Option<bool>, label: &str, text: &str) {
    let (mark, color) = match state {
        Some(true) => ("✔", OK),
        Some(false) => ("×", BAD),
        None => ("●", WARN),
    };
    let text_color = if state == Some(false) { BAD } else { TEXT };
    ui.horizontal(|ui| {
        ui.add_sized(
            [76.0, 20.0],
            egui::Label::new(RichText::new(label).color(MUTED).size(14.0)),
        );
        ui.label(RichText::new(mark).color(color).size(14.0).strong());
        ui.label(RichText::new(text).color(text_color).size(14.0));
    });
}

fn setup_fonts(ctx: &egui::Context) -> bool {
    const CANDIDATES: &[&str] = &[
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\Deng.ttf",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\simsun.ttc",
        r"C:\Windows\Fonts\msjh.ttc",
    ];
    for p in CANDIDATES {
        if let Ok(bytes) = std::fs::read(p) {
            let mut fonts = FontDefinitions::default();
            fonts
                .font_data
                .insert("cjk".to_owned(), Arc::new(FontData::from_owned(bytes)));
            for fam in [FontFamily::Proportional, FontFamily::Monospace] {
                fonts
                    .families
                    .entry(fam)
                    .or_default()
                    .push("cjk".to_owned());
            }
            ctx.set_fonts(fonts);
            return true;
        }
    }
    false
}

fn setup_style(ctx: &egui::Context) {
    let mut v = egui::Visuals::dark();
    v.override_text_color = Some(TEXT);
    v.panel_fill = BG;
    v.window_fill = CARD;
    v.extreme_bg_color = Color32::from_rgb(9, 12, 20);
    v.faint_bg_color = Color32::from_rgb(22, 29, 46);
    v.selection.bg_fill = Color32::from_rgb(120, 92, 34);
    v.selection.stroke = Stroke::new(1.0_f32, ACCENT);

    v.widgets.noninteractive.bg_fill = CARD;
    v.widgets.noninteractive.weak_bg_fill = CARD;
    v.widgets.noninteractive.bg_stroke = Stroke::new(1.0_f32, CARD_BORDER);
    v.widgets.noninteractive.fg_stroke = Stroke::new(1.0_f32, TEXT);

    v.widgets.inactive.bg_fill = Color32::from_rgb(27, 34, 51);
    v.widgets.inactive.weak_bg_fill = Color32::from_rgb(27, 34, 51);
    v.widgets.inactive.bg_stroke = Stroke::new(1.0_f32, CARD_BORDER);
    v.widgets.inactive.fg_stroke = Stroke::new(1.0_f32, TEXT);

    v.widgets.hovered.bg_fill = Color32::from_rgb(40, 51, 76);
    v.widgets.hovered.weak_bg_fill = Color32::from_rgb(40, 51, 76);
    v.widgets.hovered.bg_stroke = Stroke::new(1.0_f32, ACCENT);
    v.widgets.hovered.fg_stroke = Stroke::new(1.0_f32, Color32::WHITE);

    v.widgets.active.bg_fill = Color32::from_rgb(60, 76, 110);
    v.widgets.active.weak_bg_fill = Color32::from_rgb(60, 76, 110);
    v.widgets.active.bg_stroke = Stroke::new(1.0_f32, ACCENT);
    v.widgets.active.fg_stroke = Stroke::new(1.0_f32, Color32::WHITE);

    ctx.set_visuals(v);

    let mut style = (*ctx.style()).clone();
    style.spacing.item_spacing = egui::vec2(8.0, 8.0);
    style.spacing.button_padding = egui::vec2(12.0, 7.0);
    ctx.set_style(style);
}

fn main() -> eframe::Result<()> {
    update::cleanup_old_installer();
    let options = eframe::NativeOptions {
        viewport: egui::ViewportBuilder::default()
            .with_inner_size([920.0, 680.0])
            .with_min_inner_size([740.0, 580.0])
            .with_title("Agent17 MOD 安装器"),
        ..Default::default()
    };
    eframe::run_native(
        "Agent17 MOD 安装器",
        options,
        Box::new(|cc| Ok(Box::new(InstallerApp::new(cc)))),
    )
}
