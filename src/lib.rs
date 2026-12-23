//! Agent17 MOD 安装器核心库（GUI 与 CLI 共用）。
//!
//! MOD 源码位于仓库的 `mod/game/` 目录（镜像游戏目录结构），编译期由 `build.rs` 嵌入可执行文件：
//!   - game/script/ActorScript/cheat_menu.rpy        （修改器主源码）
//!   - game/script/ActorScript/cheat_assets/*.png    （UI 素材，整目录由 MOD 管理）
//!   - game/script/Menu/homemenu.rpy                 （主界面入口：移除旧版内联 use）
//!
//! 安装 / 卸载只动上述文件、同名 `.rpyc` 与 `<游戏目录>/.agent17_mod/`，不碰存档与 archive.rpa。
//! 自动更新（GitHub Release 清单、MOD 包下载校验、安装器自替换）见 [`update`] 模块。

use std::fs;
use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};

pub mod update;

/// MOD 版本号（写入安装清单；自动更新时与 GitHub 清单里的 `mod.version` 比较）。
pub const MOD_VERSION: &str = "7.0";
/// 支持的游戏版本。
pub const TARGET_GAME_VERSION: &str = "0.26.10";
/// 打包该 MOD 时使用的 Ren'Py 脚本版本（仅作提示，不阻断安装）。
pub const TARGET_ENGINE_VERSION: &str = "(8, 5, 2)";

pub const MOD_DIR_NAME: &str = ".agent17_mod";
pub const MANIFEST_NAME: &str = "manifest.txt";
pub const BACKUP_DIR_NAME: &str = "backup";
pub const MANIFEST_HEADER: &str = "agent17_mod_manifest=1";

/// 安装 / 卸载后需要清理的旧编译产物（游戏下次启动会自动重编译）。
pub const STALE_RPYC: &[&str] = &[
    "game/script/ActorScript/cheat_menu.rpyc",
    "game/script/Menu/homemenu.rpyc",
];

/// 编译期嵌入的负载文件。
pub struct PayloadFile {
    pub path: &'static str,
    pub data: &'static [u8],
}

include!(concat!(env!("OUT_DIR"), "/payload_gen.rs"));

/// 由 MOD 整目录管理的目录（安装时先清空再写入，卸载时整目录还原 / 删除）。
pub const MANAGED_DIRS: &[&str] = &["game/script/ActorScript/cheat_assets"];

/// 运行期持有的 MOD 文件：来自内嵌负载，或来自 GitHub Release 下载的新版 MOD。
#[derive(Clone, Debug)]
pub struct OwnedFile {
    pub path: String,
    pub data: Vec<u8>,
}

/// 内嵌负载（编译进可执行文件的 30 个文件）。
pub fn embedded_files() -> Vec<OwnedFile> {
    PAYLOAD_FILES
        .iter()
        .map(|f| OwnedFile {
            path: f.path.to_string(),
            data: f.data.to_vec(),
        })
        .collect()
}

/// 校验运行期 / 远端负载：路径必须落在 MOD 允许的范围内，且包含 cheat_menu.rpy。
pub fn validate_payload(files: &[OwnedFile]) -> Result<(), String> {
    if files.is_empty() {
        return Err("MOD 负载为空".to_string());
    }
    if files.len() > 400 {
        return Err(format!("MOD 负载文件数异常：{}", files.len()));
    }
    let mut has_menu = false;
    for f in files {
        let rel = safe_rel(&f.path).ok_or_else(|| format!("负载路径非法：{}", f.path))?;
        let norm = f.path.replace('\\', "/");
        if norm == "game/script/ActorScript/cheat_menu.rpy" {
            has_menu = true;
        } else if norm == "game/script/Menu/homemenu.rpy" {
            // 允许
        } else if norm.starts_with("game/script/ActorScript/cheat_assets/") {
            // 允许
        } else {
            return Err(format!("负载包含未知路径：{}", rel.display()));
        }
        if f.data.is_empty() {
            return Err(format!("负载文件为空：{}", f.path));
        }
    }
    if !has_menu {
        return Err("MOD 负载缺少 game/script/ActorScript/cheat_menu.rpy".to_string());
    }
    Ok(())
}

// ============================================================
// 基础工具
// ============================================================

/// 把负载里的相对路径（`a/b/c`）转换为安全的相对 PathBuf；拒绝 `..`、绝对路径、盘符。
pub fn safe_rel(rel: &str) -> Option<PathBuf> {
    let norm = rel.replace('\\', "/");
    if norm.is_empty() || norm.starts_with('/') {
        return None;
    }
    let mut out = PathBuf::new();
    for seg in norm.split('/') {
        if seg.is_empty() || seg == "." || seg == ".." {
            return None;
        }
        if seg.contains(':') || seg.contains('\0') {
            return None;
        }
        out.push(seg);
    }
    if out.as_os_str().is_empty() {
        None
    } else {
        Some(out)
    }
}

fn io_err(action: &str, path: &Path, err: std::io::Error) -> String {
    format!("{} 失败：{}（{}）", action, path.display(), err)
}

fn remove_path(path: &Path) -> Result<bool, String> {
    match fs::symlink_metadata(path) {
        Ok(meta) => {
            if meta.is_dir() {
                fs::remove_dir_all(path).map_err(|e| io_err("删除目录", path, e))?;
            } else {
                fs::remove_file(path).map_err(|e| io_err("删除文件", path, e))?;
            }
            Ok(true)
        }
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(false),
        Err(e) => Err(io_err("读取", path, e)),
    }
}

fn copy_file(src: &Path, dst: &Path) -> Result<(), String> {
    if let Some(parent) = dst.parent() {
        fs::create_dir_all(parent).map_err(|e| io_err("创建目录", parent, e))?;
    }
    fs::copy(src, dst).map_err(|e| io_err("复制文件", src, e))?;
    Ok(())
}

fn copy_dir_all(src: &Path, dst: &Path) -> Result<(), String> {
    fs::create_dir_all(dst).map_err(|e| io_err("创建目录", dst, e))?;
    let rd = fs::read_dir(src).map_err(|e| io_err("读取目录", src, e))?;
    for entry in rd {
        let entry = entry.map_err(|e| io_err("读取目录项", src, e))?;
        let from = entry.path();
        let to = dst.join(entry.file_name());
        let ft = entry.file_type().map_err(|e| io_err("读取文件类型", &from, e))?;
        if ft.is_dir() {
            copy_dir_all(&from, &to)?;
        } else {
            copy_file(&from, &to)?;
        }
    }
    Ok(())
}

fn dir_is_empty(path: &Path) -> bool {
    fs::read_dir(path)
        .map(|mut it| it.next().is_none())
        .unwrap_or(false)
}

fn unix_secs() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0)
}

// ============================================================
// 版本识别
// ============================================================

/// 从一段 JSON 文本中读取顶层或嵌套的字符串字段（仅支持普通字符串转义）。
pub fn extract_json_string(text: &str, key: &str) -> Option<String> {
    let needle = format!("\"{}\"", key);
    let mut from = 0usize;
    while let Some(found) = text[from..].find(&needle) {
        let start = from + found;
        let rest = &text[start + needle.len()..];
        let after = rest.trim_start();
        if let Some(tail) = after.strip_prefix(':') {
            let val = tail.trim_start();
            if let Some(lit) = val.strip_prefix('"') {
                let mut out = String::new();
                let mut chars = lit.chars();
                while let Some(c) = chars.next() {
                    match c {
                        '\\' => {
                            if let Some(esc) = chars.next() {
                                match esc {
                                    'n' => out.push('\n'),
                                    't' => out.push('\t'),
                                    'r' => out.push('\r'),
                                    'u' => {
                                        for _ in 0..4 {
                                            let _ = chars.next();
                                        }
                                        out.push('?');
                                    }
                                    other => out.push(other),
                                }
                            }
                        }
                        '"' => return Some(out),
                        other => out.push(other),
                    }
                }
            }
        }
        from = start + needle.len();
    }
    None
}

/// 判断是否为 `x.y` / `x.y.z` 形式的版本号。
pub fn is_version_token(s: &str) -> bool {
    let parts: Vec<&str> = s.split('.').collect();
    if parts.len() < 2 || parts.len() > 4 {
        return false;
    }
    parts
        .iter()
        .all(|p| !p.is_empty() && p.len() <= 5 && p.chars().all(|c| c.is_ascii_digit()))
}

/// 从任意文本里抓取第一个版本号片段。
pub fn extract_version_token(s: &str) -> Option<String> {
    for tok in s.split(|c: char| !(c.is_ascii_digit() || c == '.')) {
        let t = tok.trim_matches('.');
        if is_version_token(t) {
            return Some(t.to_string());
        }
    }
    None
}

/// 读取游戏版本：优先 `game/cache/build_info.json`，其次 `log.txt` 中的 `Agent17 x.y.z`。
/// 返回 `(版本号, 来源说明)`。
pub fn detect_version(dir: &Path) -> (Option<String>, Option<String>) {
    let build_info = dir.join("game").join("cache").join("build_info.json");
    if let Ok(text) = fs::read_to_string(&build_info) {
        if let Some(v) = extract_json_string(&text, "version") {
            let v = v.trim().to_string();
            if is_version_token(&v) {
                return (Some(v), Some("game/cache/build_info.json".to_string()));
            }
        }
    }

    let log_path = dir.join("log.txt");
    if let Ok(bytes) = fs::read(&log_path) {
        let text = String::from_utf8_lossy(&bytes);
        for line in text.lines().take(400) {
            let line = line.trim();
            if let Some(rest) = line.strip_prefix("Agent17 ") {
                if let Some(v) = extract_version_token(rest) {
                    return (Some(v), Some("log.txt".to_string()));
                }
            }
        }
        // 兜底：日志前几十行里单独一行的版本号（Ren'Py 启动日志会写一行 config.version）。
        for line in text.lines().take(40) {
            let line = line.trim();
            if is_version_token(line) {
                return (Some(line.to_string()), Some("log.txt".to_string()));
            }
        }
    }

    (None, None)
}

/// 游戏目录的判定：存在 `Agent17.exe` 文件与 `game/` 目录。
pub fn is_game_dir(dir: &Path) -> bool {
    dir.join("Agent17.exe").is_file() && dir.join("game").is_dir()
}

/// 自动猜测游戏目录：安装器所在目录、当前目录、下载/桌面里名字含 agent17 的文件夹、常见安装路径。
pub fn auto_locate() -> Option<PathBuf> {
    let mut candidates: Vec<PathBuf> = Vec::new();

    if let Ok(exe) = std::env::current_exe() {
        if let Some(d) = exe.parent() {
            candidates.push(d.to_path_buf());
            candidates.push(d.join("Agent17"));
            if let Some(p) = d.parent() {
                candidates.push(p.to_path_buf());
            }
        }
    }
    if let Ok(cwd) = std::env::current_dir() {
        candidates.push(cwd.clone());
        candidates.push(cwd.join("Agent17"));
        if let Some(p) = cwd.parent() {
            candidates.push(p.to_path_buf());
        }
    }

    let home = std::env::var("USERPROFILE").map(PathBuf::from).ok();
    if let Some(home) = &home {
        for base in [
            home.join("Downloads"),
            home.join("Desktop"),
            home.join("Documents"),
            home.join("Games"),
        ] {
            candidates.push(base.clone());
            candidates.push(base.join("Agent17"));
            if let Ok(rd) = fs::read_dir(&base) {
                let mut subs: Vec<PathBuf> = rd
                    .filter_map(|e| e.ok().map(|e| e.path()))
                    .filter(|p| {
                        p.is_dir()
                            && p.file_name()
                                .map(|n| n.to_string_lossy().to_lowercase().contains("agent17"))
                                .unwrap_or(false)
                    })
                    .collect();
                subs.sort();
                for s in subs {
                    // 优先看一级子目录里的 Agent17 目录
                    candidates.push(s.join("Agent17"));
                    candidates.push(s);
                }
            }
        }
    }

    for drive in ["C:\\", "D:\\", "E:\\", "F:\\"] {
        for sub in [
            "Agent17",
            "Games\\Agent17",
            "Program Files\\Agent17",
            "Program Files (x86)\\Agent17",
            "Steam\\steamapps\\common\\Agent17",
            "SteamLibrary\\steamapps\\common\\Agent17",
            "Program Files (x86)\\Steam\\steamapps\\common\\Agent17",
            "Games\\Steam\\steamapps\\common\\Agent17",
        ] {
            candidates.push(PathBuf::from(format!("{}{}", drive, sub)));
        }
    }

    candidates.into_iter().find(|p| is_game_dir(p))
}

// ============================================================
// 检测结果
// ============================================================

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum ModState {
    /// 没有本 MOD 的文件，也没有安装备份。
    NotInstalled,
    /// 负载文件全部与当前 MOD 一致。
    InstalledCurrent,
    /// 存在旧版本 / 其他版本的 cheat 文件，或存在上次安装的备份（可还原）。
    InstalledOther,
}

#[derive(Clone, Debug)]
pub struct DetectInfo {
    pub dir: String,
    /// 目录结构有效（Agent17.exe + game/）。
    pub valid: bool,
    pub has_exe: bool,
    pub has_game_dir: bool,
    pub has_archive: bool,
    /// 检测到的游戏版本号。
    pub version: Option<String>,
    /// 版本信息来源（build_info.json / log.txt）。
    pub version_source: Option<String>,
    pub version_ok: bool,
    /// `game/script_version.txt` 里的 Ren'Py 脚本版本。
    pub engine: Option<String>,
    pub engine_ok: bool,
    /// 目录名里的版本号（仅作提示）。
    pub dir_name_hint: Option<String>,
    pub mod_state: ModState,
    /// 内容与当前负载一致的文件数。
    pub mod_files_matching: usize,
    /// 是否存在安装备份清单。
    pub backup_present: bool,
    /// 备份清单里记录的已安装 MOD 版本。
    pub installed_version: Option<String>,
    pub notes: Vec<String>,
}

impl Default for DetectInfo {
    fn default() -> Self {
        DetectInfo {
            dir: String::new(),
            valid: false,
            has_exe: false,
            has_game_dir: false,
            has_archive: false,
            version: None,
            version_source: None,
            version_ok: false,
            engine: None,
            engine_ok: false,
            dir_name_hint: None,
            mod_state: ModState::NotInstalled,
            mod_files_matching: 0,
            backup_present: false,
            installed_version: None,
            notes: Vec::new(),
        }
    }
}

impl DetectInfo {
    /// 版本检查通过、目录有效，才允许安装。
    pub fn can_install(&self) -> bool {
        self.valid && self.version_ok
    }

    /// 目录有效且存在 MOD 文件或安装备份时，才允许卸载。
    pub fn can_uninstall(&self) -> bool {
        self.valid && (self.mod_state != ModState::NotInstalled || self.backup_present)
    }

    /// 版本不匹配 / 未检测到时的中文说明。
    pub fn version_message(&self) -> String {
        match (&self.version, self.version_ok) {
            (Some(v), true) => format!(
                "{}（来源：{}）",
                v,
                self.version_source.as_deref().unwrap_or("未知")
            ),
            (Some(v), false) => format!(
                "检测到 {}，仅支持 {}（来源：{}）",
                v,
                TARGET_GAME_VERSION,
                self.version_source.as_deref().unwrap_or("未知")
            ),
            (None, _) => "未检测到版本信息（缺少 game/cache/build_info.json 与 log.txt）".to_string(),
        }
    }

    /// 不可安装的原因；可安装时为 None。
    pub fn install_blocker(&self) -> Option<String> {
        if !self.valid {
            let missing: Vec<&str> = [
                (!self.has_exe).then_some("Agent17.exe"),
                (!self.has_game_dir).then_some("game/ 目录"),
            ]
            .into_iter()
            .flatten()
            .collect();
            return Some(format!("目录无效：缺少 {}", missing.join("、")));
        }
        if !self.version_ok {
            return Some(match &self.version {
                Some(v) => format!(
                    "游戏版本为 {}，本 MOD 仅支持 Agent17 {}。",
                    v, TARGET_GAME_VERSION
                ),
                None => format!(
                    "未检测到游戏版本信息，请先启动一次游戏（生成 log.txt）后点击「重新检测」；本 MOD 仅支持 Agent17 {}。",
                    TARGET_GAME_VERSION
                ),
            });
        }
        None
    }
}

pub fn detect(dir: &Path) -> DetectInfo {
    let refs: Vec<(&str, &[u8])> = PAYLOAD_FILES.iter().map(|f| (f.path, f.data)).collect();
    detect_impl(dir, &refs)
}

/// 用运行期负载（例如从 GitHub 更新的新版 MOD）做同样的检测。
pub fn detect_files(dir: &Path, files: &[OwnedFile]) -> DetectInfo {
    let refs: Vec<(&str, &[u8])> = files.iter().map(|f| (f.path.as_str(), f.data.as_slice())).collect();
    detect_impl(dir, &refs)
}

fn detect_impl(dir: &Path, files: &[(&str, &[u8])]) -> DetectInfo {
    let mut info = DetectInfo::default();
    info.dir = dir.display().to_string();
    info.has_exe = dir.join("Agent17.exe").is_file();
    info.has_game_dir = dir.join("game").is_dir();
    if info.has_game_dir {
        let game = dir.join("game");
        info.has_archive = game.join("archive.rpa").is_file()
            || fs::read_dir(&game)
                .map(|rd| {
                    rd.filter_map(|e| e.ok()).any(|e| {
                        let n = e.file_name().to_string_lossy().to_lowercase();
                        n.starts_with("archive") && n.ends_with(".rpa")
                    })
                })
                .unwrap_or(false);
    }
    info.valid = info.has_exe && info.has_game_dir;

    if info.valid {
        let (version, source) = detect_version(dir);
        info.version = version;
        info.version_source = source;
        info.version_ok = info.version.as_deref() == Some(TARGET_GAME_VERSION);

        info.engine = fs::read_to_string(dir.join("game").join("script_version.txt"))
            .ok()
            .map(|s| s.trim().to_string())
            .filter(|s| !s.is_empty());
        info.engine_ok = info.engine.as_deref() == Some(TARGET_ENGINE_VERSION);

        info.dir_name_hint = dir
            .file_name()
            .map(|n| n.to_string_lossy().to_string())
            .and_then(|n| extract_version_token(&n));

        let mut any_present = false;
        let mut matching = 0usize;
        for (path, data) in files {
            let rel = match safe_rel(path) {
                Some(r) => r,
                None => continue,
            };
            let target = dir.join(&rel);
            if target.is_file() {
                any_present = true;
                if fs::read(&target).map(|b| b == *data).unwrap_or(false) {
                    matching += 1;
                }
            }
        }
        info.mod_files_matching = matching;

        let manifest_path = dir.join(MOD_DIR_NAME).join(MANIFEST_NAME);
        let manifest = Manifest::load(&manifest_path);
        info.backup_present = manifest.is_some();
        info.installed_version = manifest.as_ref().map(|m| m.mod_version.clone());

        info.mod_state = if matching == files.len() && !files.is_empty() {
            ModState::InstalledCurrent
        } else if any_present || info.backup_present {
            ModState::InstalledOther
        } else {
            ModState::NotInstalled
        };

        if !info.has_archive {
            info.notes.push(
                "未找到 game/archive.rpa（可能不是完整安装，或脚本为散装版本）".to_string(),
            );
        }
        if info.version.is_none() {
            info.notes.push(
                "未检测到版本信息：缺少 game/cache/build_info.json 与 log.txt，请先启动一次游戏。"
                    .to_string(),
            );
        }
        if let (Some(engine), false) = (&info.engine, info.engine_ok) {
            info.notes.push(format!(
                "脚本引擎版本为 {}，MOD 打包环境为 Ren'Py {}，通常仍可运行。",
                engine, TARGET_ENGINE_VERSION
            ));
        }
        if let (Some(hint), None) = (&info.dir_name_hint, &info.version) {
            info.notes.push(format!(
                "目录名看起来像 {} 版本，但缺少可验证的版本文件，暂不能安装。",
                hint
            ));
        }
    }

    info
}

// ============================================================
// 安装清单（首次安装前的备份索引）
// ============================================================

#[derive(Clone, Debug, Default)]
pub struct Manifest {
    pub mod_version: String,
    /// (相对路径, 安装前是否存在)
    pub files: Vec<(String, bool)>,
    /// (相对目录, 安装前是否存在)
    pub dirs: Vec<(String, bool)>,
}

impl Manifest {
    pub fn load(path: &Path) -> Option<Manifest> {
        let text = fs::read_to_string(path).ok()?;
        let mut lines = text.lines();
        let header = lines.next()?.trim();
        if header != MANIFEST_HEADER {
            return None;
        }
        let mut m = Manifest::default();
        for line in lines {
            let line = line.trim_end_matches(&['\r', '\n'][..]);
            if let Some(v) = line.strip_prefix("mod_version=") {
                m.mod_version = v.trim().to_string();
            } else if let Some(v) = line.strip_prefix("file=") {
                if let Some((p, e)) = v.rsplit_once('|') {
                    if safe_rel(p).is_some() {
                        m.files.push((p.to_string(), e == "1"));
                    }
                }
            } else if let Some(v) = line.strip_prefix("dir=") {
                if let Some((p, e)) = v.rsplit_once('|') {
                    if safe_rel(p).is_some() {
                        m.dirs.push((p.to_string(), e == "1"));
                    }
                }
            }
        }
        Some(m)
    }

    pub fn save(&self, path: &Path) -> Result<(), String> {
        if let Some(parent) = path.parent() {
            fs::create_dir_all(parent).map_err(|e| io_err("创建目录", parent, e))?;
        }
        let mut out = String::new();
        out.push_str(MANIFEST_HEADER);
        out.push('\n');
        out.push_str(&format!("mod_version={}\n", self.mod_version));
        for (p, e) in &self.files {
            out.push_str(&format!("file={}|{}\n", p, if *e { 1 } else { 0 }));
        }
        for (p, e) in &self.dirs {
            out.push_str(&format!("dir={}|{}\n", p, if *e { 1 } else { 0 }));
        }
        fs::write(path, out).map_err(|e| io_err("写入安装清单", path, e))
    }
}

// ============================================================
// 安装 / 卸载
// ============================================================

#[derive(Clone, Debug, Default)]
pub struct OpReport {
    pub title: String,
    pub lines: Vec<String>,
    pub files_written: usize,
    pub bytes_written: u64,
}

fn backup_root(dir: &Path) -> PathBuf {
    dir.join(MOD_DIR_NAME).join(BACKUP_DIR_NAME)
}

fn manifest_path(dir: &Path) -> PathBuf {
    dir.join(MOD_DIR_NAME).join(MANIFEST_NAME)
}

/// 安装 / 更新内嵌的 MOD。
pub fn install(dir: &Path) -> Result<OpReport, String> {
    install_payload(dir, &embedded_files(), MOD_VERSION)
}

/// 用指定负载（内嵌负载，或从 GitHub 下载并校验过的新版 MOD）安装 / 更新。
///
/// 首次安装会把游戏里已有的同名文件与 `cheat_assets` 目录备份到
/// `<游戏目录>/.agent17_mod/backup/`，并写入清单；之后重复安装只更新文件，不覆盖首次备份。
pub fn install_payload(dir: &Path, files: &[OwnedFile], version: &str) -> Result<OpReport, String> {
    validate_payload(files)?;
    let info = detect_files(dir, files);
    if let Some(reason) = info.install_blocker() {
        return Err(reason);
    }

    let mod_root = dir.join(MOD_DIR_NAME);
    let bak_root = backup_root(dir);
    let mpath = manifest_path(dir);
    let mut lines: Vec<String> = Vec::new();

    // 1. 首次安装 / 增量登记：备份将被覆盖或删除的原始内容
    if !mpath.is_file() {
        fs::create_dir_all(&bak_root).map_err(|e| io_err("创建备份目录", &bak_root, e))?;
        let mut m = Manifest {
            mod_version: version.to_string(),
            files: Vec::new(),
            dirs: Vec::new(),
        };

        for f in files {
            let rel = safe_rel(&f.path).ok_or_else(|| format!("负载路径非法：{}", f.path))?;
            let target = dir.join(&rel);
            let existed = target.is_file();
            if existed {
                copy_file(&target, &bak_root.join(&rel))?;
                lines.push(format!("备份原文件 {}", f.path));
            }
            m.files.push((f.path.clone(), existed));
        }
        for d in MANAGED_DIRS {
            let rel = safe_rel(d).ok_or_else(|| format!("负载目录非法：{}", d))?;
            let target = dir.join(&rel);
            let existed = target.is_dir();
            if existed {
                copy_dir_all(&target, &bak_root.join(&rel))?;
                lines.push(format!("备份原目录 {}/", d));
            }
            m.dirs.push((d.to_string(), existed));
        }
        m.save(&mpath)?;
        lines.push(format!("已记录安装前备份（清单 {}）", mpath.display()));
    } else {
        // 已有安装记录：保留首次备份，只为新增负载条目补登记
        let mut m = Manifest::load(&mpath).ok_or_else(|| {
            format!(
                "安装清单损坏：{}（请先卸载或手动删除 {} 后重试）",
                mpath.display(),
                mod_root.display()
            )
        })?;
        let mut changed = false;
        for f in files {
            if !m.files.iter().any(|(p, _)| p == &f.path) {
                let rel = safe_rel(&f.path).ok_or_else(|| format!("负载路径非法：{}", f.path))?;
                let target = dir.join(&rel);
                let existed = target.is_file();
                if existed {
                    copy_file(&target, &bak_root.join(&rel))?;
                    lines.push(format!("补登记并备份原文件 {}", f.path));
                }
                m.files.push((f.path.clone(), existed));
                changed = true;
            }
        }
        for d in MANAGED_DIRS {
            if !m.dirs.iter().any(|(p, _)| p == d) {
                let rel = safe_rel(d).ok_or_else(|| format!("负载目录非法：{}", d))?;
                let target = dir.join(&rel);
                let existed = target.is_dir();
                if existed {
                    copy_dir_all(&target, &bak_root.join(&rel))?;
                    lines.push(format!("补登记并备份原目录 {}/", d));
                }
                m.dirs.push((d.to_string(), existed));
                changed = true;
            }
        }
        if m.mod_version != version {
            m.mod_version = version.to_string();
            changed = true;
        }
        if changed {
            m.save(&mpath)?;
        }
        lines.push("检测到已有安装记录：保留首次安装前的备份，直接更新 MOD 文件。".to_string());
    }

    // 2. 重建由 MOD 管理的目录，避免旧版本素材残留
    for d in MANAGED_DIRS {
        if let Some(rel) = safe_rel(d) {
            let target = dir.join(&rel);
            if remove_path(&target)? {
                lines.push(format!("清空目录 {}/（旧素材）", d));
            }
        }
    }

    // 3. 写入负载
    let mut bytes: u64 = 0;
    for f in files {
        let rel = safe_rel(&f.path).ok_or_else(|| format!("负载路径非法：{}", f.path))?;
        let target = dir.join(&rel);
        if let Some(parent) = target.parent() {
            fs::create_dir_all(parent).map_err(|e| io_err("创建目录", parent, e))?;
        }
        fs::write(&target, &f.data).map_err(|e| io_err("写入文件", &target, e))?;
        bytes += f.data.len() as u64;
    }

    // 4. 清理旧 .rpyc，让游戏启动时重新编译
    for rpyc in STALE_RPYC {
        if let Some(rel) = safe_rel(rpyc) {
            let target = dir.join(rel);
            if remove_path(&target)? {
                lines.push(format!("删除旧编译产物 {}", rpyc));
            }
        }
    }

    lines.push(format!(
        "写入 {} 个文件，共 {} 字节（MOD v{}）",
        files.len(),
        bytes,
        version
    ));
    lines.push("安装完成。请重启 Agent17，在主界面或游戏中按 F9 打开修改器。".to_string());

    Ok(OpReport {
        title: format!("安装完成（MOD v{}）", version),
        lines,
        files_written: files.len(),
        bytes_written: bytes,
    })
}

/// 卸载 MOD：按安装清单还原首次安装前的文件 / 目录，并删除安装记录与旧 `.rpyc`。
/// 若没有安装清单（例如 MOD 是手动复制的），只删除内容与当前负载一致的文件。
pub fn uninstall(dir: &Path) -> Result<OpReport, String> {
    let info = detect(dir);
    if !info.valid {
        return Err(info
            .install_blocker()
            .unwrap_or_else(|| "目录无效".to_string()));
    }

    let mod_root = dir.join(MOD_DIR_NAME);
    let bak_root = backup_root(dir);
    let mpath = manifest_path(dir);
    let mut lines: Vec<String> = Vec::new();

    if let Some(v) = &info.version {
        if !info.version_ok {
            lines.push(format!(
                "提示：当前游戏版本 {} 与 MOD 目标版本 {} 不同，仍按备份还原。",
                v, TARGET_GAME_VERSION
            ));
        }
    }

    if mpath.is_file() {
        let m = Manifest::load(&mpath).ok_or_else(|| {
            format!(
                "安装清单损坏：{}（未做任何改动；可手动删除 {} 并还原备份目录）",
                mpath.display(),
                mod_root.display()
            )
        })?;

        // 1. 先处理由 MOD 管理的目录
        for (d, existed) in &m.dirs {
            let rel = match safe_rel(d) {
                Some(r) => r,
                None => {
                    lines.push(format!("跳过非法路径：{}", d));
                    continue;
                }
            };
            let target = dir.join(&rel);
            let bak = bak_root.join(&rel);
            remove_path(&target)?;
            if *existed && bak.is_dir() {
                copy_dir_all(&bak, &target)?;
                lines.push(format!("还原原目录 {}/", d));
            } else if *existed {
                lines.push(format!("警告：备份中缺少目录 {}/，已删除当前目录", d));
            } else {
                lines.push(format!("删除目录 {}/", d));
            }
        }

        // 2. 逐文件还原或删除
        for (f, existed) in &m.files {
            let rel = match safe_rel(f) {
                Some(r) => r,
                None => {
                    lines.push(format!("跳过非法路径：{}", f));
                    continue;
                }
            };
            let target = dir.join(&rel);
            let bak = bak_root.join(&rel);
            if *existed {
                if bak.is_file() {
                    copy_file(&bak, &target)?;
                    lines.push(format!("还原原文件 {}", f));
                } else {
                    lines.push(format!("警告：备份中缺少 {}，保持现状", f));
                }
            } else {
                remove_path(&target)?;
                lines.push(format!("删除 {}", f));
            }
        }

        // 3. 清理旧 .rpyc（恢复出的 .rpy 会在下次启动时重新编译）
        for rpyc in STALE_RPYC {
            if let Some(rel) = safe_rel(rpyc) {
                let target = dir.join(rel);
                if remove_path(&target)? {
                    lines.push(format!("删除旧编译产物 {}", rpyc));
                }
            }
        }

        // 4. 移除安装记录与备份
        if mod_root.exists() {
            remove_path(&mod_root)?;
            lines.push(format!("移除安装记录与备份目录 {}/", MOD_DIR_NAME));
        }
        lines.push("卸载完成。已还原到安装 MOD 之前的状态，重启游戏生效。".to_string());

        Ok(OpReport {
            title: "卸载完成（已还原备份）".to_string(),
            lines,
            files_written: 0,
            bytes_written: 0,
        })
    } else {
        // 无安装清单：按内容匹配删除，避免误删其他版本的文件
        let mut removed = 0usize;
        let mut kept = 0usize;
        for f in PAYLOAD_FILES {
            let rel = match safe_rel(f.path) {
                Some(r) => r,
                None => continue,
            };
            let target = dir.join(&rel);
            if target.is_file() {
                let same = fs::read(&target).map(|b| b == f.data).unwrap_or(false);
                if same {
                    remove_path(&target)?;
                    removed += 1;
                } else {
                    kept += 1;
                    lines.push(format!("保留 {}（内容与本 MOD 不同）", f.path));
                }
            }
        }
        for d in MANAGED_DIRS {
            if let Some(rel) = safe_rel(d) {
                let target = dir.join(&rel);
                if target.is_dir() && dir_is_empty(&target) {
                    remove_path(&target)?;
                    lines.push(format!("删除空目录 {}/", d));
                }
            }
        }
        for rpyc in STALE_RPYC {
            if let Some(rel) = safe_rel(rpyc) {
                let target = dir.join(rel);
                if remove_path(&target)? {
                    lines.push(format!("删除旧编译产物 {}", rpyc));
                }
            }
        }
        if mod_root.exists() {
            lines.push(format!(
                "注意：{} 目录存在但缺少有效清单，未删除该目录，请手动检查。",
                MOD_DIR_NAME
            ));
        }
        lines.push(format!(
            "未找到安装备份（{}）：已删除 {} 个与本 MOD 内容一致的文件，保留 {} 个内容不同的文件。",
            MOD_DIR_NAME, removed, kept
        ));
        lines.push("卸载完成。重启游戏生效。".to_string());

        Ok(OpReport {
            title: "卸载完成（无备份，按内容清理）".to_string(),
            lines,
            files_written: 0,
            bytes_written: 0,
        })
    }
}

/// 是否有 Agent17.exe 进程正在运行（只读检测）。
#[cfg(windows)]
pub fn is_game_running() -> bool {
    use std::os::windows::process::CommandExt;
    const CREATE_NO_WINDOW: u32 = 0x0800_0000;
    match std::process::Command::new("tasklist")
        .args(["/FI", "IMAGENAME eq Agent17.exe", "/NH"])
        .creation_flags(CREATE_NO_WINDOW)
        .output()
    {
        Ok(o) => String::from_utf8_lossy(&o.stdout)
            .to_lowercase()
            .contains("agent17.exe"),
        Err(_) => false,
    }
}

#[cfg(not(windows))]
pub fn is_game_running() -> bool {
    false
}

/// 负载概况：文件数 / 字节数，用于界面展示。
pub fn payload_summary() -> (usize, u64) {
    let bytes: u64 = PAYLOAD_FILES.iter().map(|f| f.data.len() as u64).sum();
    (PAYLOAD_FILES.len(), bytes)
}

/// 当前时间戳（仅用于 CLI 日志行）。
pub fn now_secs() -> u64 {
    unix_secs()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rel_paths_are_sandboxed() {
        assert!(safe_rel("game/script/a.rpy").is_some());
        assert!(safe_rel("game\\script\\a.rpy").is_some());
        assert!(safe_rel("../evil.txt").is_none());
        assert!(safe_rel("game/../../evil.txt").is_none());
        assert!(safe_rel("C:/Windows/system32/x.dll").is_none());
        assert!(safe_rel("/etc/passwd").is_none());
        assert!(safe_rel("").is_none());
    }

    #[test]
    fn version_tokens() {
        assert_eq!(
            extract_version_token("Agent17 0.26.10"),
            Some("0.26.10".to_string())
        );
        assert_eq!(extract_version_token("0.26.10"), Some("0.26.10".to_string()));
        assert_eq!(
            extract_version_token("Agent17-0.26.10-pc"),
            Some("0.26.10".to_string())
        );
        assert_eq!(extract_version_token("no version here"), None);
        assert!(!is_version_token("1"));
        assert!(is_version_token("0.26"));
        assert!(is_version_token("0.26.10"));
    }

    #[test]
    fn json_version_field() {
        let text = r#"{"info": {}, "time": 1772126170.7, "name": "Agent17 0.26.10", "version": "0.26.10"}"#;
        assert_eq!(extract_json_string(text, "version"), Some("0.26.10".to_string()));
        assert_eq!(
            extract_json_string(text, "name"),
            Some("Agent17 0.26.10".to_string())
        );
        assert_eq!(extract_json_string(r#"{"version":"0.25.0"}"#, "version"), Some("0.25.0".to_string()));
        assert_eq!(extract_json_string(r#"{"other": 1}"#, "version"), None);
    }

    #[test]
    fn payload_is_embedded() {
        let (count, bytes) = payload_summary();
        assert_eq!(count, 30, "负载应为 30 个文件");
        assert!(bytes > 200_000, "负载字节数异常: {}", bytes);
        assert!(PAYLOAD_FILES.iter().any(|f| f.path.ends_with("cheat_menu.rpy")));
        assert!(PAYLOAD_FILES.iter().any(|f| f.path.ends_with("homemenu.rpy")));
        assert_eq!(MANAGED_DIRS, &["game/script/ActorScript/cheat_assets"]);
    }
}
