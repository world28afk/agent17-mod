//! 自动更新：GitHub Release 清单、MOD 包下载校验、安装器自替换。
//!
//! 更新源：`<base>/manifest.json`，其中 `<base>` 默认是
//! `https://github.com/world28afk/agent17-mod/releases/latest/download`
//! （可用环境变量 `AGENT17_UPDATE_BASE_URL` 覆盖，便于本地测试）。
//!
//! 清单格式（schema 1）：
//! ```json
//! {
//!   "schema": 1,
//!   "notes": "更新说明",
//!   "installer": {"version": "1.2.0", "asset": "agent17-mod-installer.exe", "sha256": "...", "size": 123},
//!   "mod": {"version": "8.0", "asset": "mod-payload.zip", "sha256": "...", "size": 456}
//! }
//! ```

use std::cmp::Ordering;
use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};
use std::time::Duration;

use sha2::{Digest, Sha256};

use crate::{install_payload, validate_payload, OpReport, OwnedFile};

/// 默认更新源：GitHub Release「latest」的直接下载前缀（不走 API，无速率限制）。
pub const DEFAULT_BASE_URL: &str =
    "https://github.com/world28afk/agent17-mod/releases/latest/download";
pub const MANIFEST_ASSET: &str = "manifest.json";
pub const USER_AGENT: &str = concat!("agent17-mod-installer/", env!("CARGO_PKG_VERSION"));
/// 当前安装器版本（来自 Cargo.toml）。
pub const INSTALLER_VERSION: &str = env!("CARGO_PKG_VERSION");

const MAX_MANIFEST_BYTES: u64 = 512 * 1024;
const MAX_MOD_ZIP_BYTES: u64 = 64 * 1024 * 1024;
const MAX_INSTALLER_BYTES: u64 = 128 * 1024 * 1024;
const MIN_INSTALLER_BYTES: usize = 100_000;

/// 更新源前缀（`AGENT17_UPDATE_BASE_URL` 可覆盖为本地目录服务）。
pub fn base_url() -> String {
    match std::env::var("AGENT17_UPDATE_BASE_URL") {
        Ok(v) if !v.trim().is_empty() => v.trim().trim_end_matches('/').to_string(),
        _ => DEFAULT_BASE_URL.to_string(),
    }
}

#[derive(Clone, Debug)]
pub struct RemoteAsset {
    pub version: String,
    pub asset: String,
    pub sha256: String,
    pub size: u64,
}

#[derive(Clone, Debug)]
pub struct UpdateManifest {
    pub schema: u32,
    pub notes: String,
    pub installer: Option<RemoteAsset>,
    pub mod_asset: Option<RemoteAsset>,
}

#[derive(Clone, Debug)]
pub struct UpdateCheck {
    pub manifest: UpdateManifest,
    pub installer_update: Option<RemoteAsset>,
    pub mod_update: Option<RemoteAsset>,
}

impl UpdateCheck {
    pub fn has_any(&self) -> bool {
        self.installer_update.is_some() || self.mod_update.is_some()
    }
}

#[derive(Clone, Debug)]
pub struct ModUpdateResult {
    pub report: OpReport,
    pub files: Vec<OwnedFile>,
    pub version: String,
}

/// 版本号比较：按 `.` 分段取每段前导数字比较（`v` 前缀忽略，缺段按 0）。
pub fn compare_versions(a: &str, b: &str) -> Ordering {
    fn parts(s: &str) -> Vec<u64> {
        s.trim()
            .trim_start_matches(['v', 'V'])
            .split('.')
            .map(|seg| {
                let digits: String = seg.chars().take_while(|c| c.is_ascii_digit()).collect();
                digits.parse::<u64>().unwrap_or(0)
            })
            .collect()
    }
    let pa = parts(a);
    let pb = parts(b);
    let n = pa.len().max(pb.len());
    for i in 0..n {
        let x = pa.get(i).copied().unwrap_or(0);
        let y = pb.get(i).copied().unwrap_or(0);
        match x.cmp(&y) {
            Ordering::Equal => continue,
            other => return other,
        }
    }
    Ordering::Equal
}

pub fn sha256_hex(data: &[u8]) -> String {
    let mut h = Sha256::new();
    h.update(data);
    let out = h.finalize();
    let mut s = String::with_capacity(64);
    for b in out.iter() {
        s.push_str(&format!("{:02x}", b));
    }
    s
}

fn http_get(url: &str, max_bytes: u64) -> Result<Vec<u8>, String> {
    let resp = ureq::get(url)
        .set("User-Agent", USER_AGENT)
        .timeout(Duration::from_secs(30))
        .call()
        .map_err(|e| format!("请求失败：{}（{}）", url, e))?;
    let mut reader = resp.into_reader().take(max_bytes + 1);
    let mut buf = Vec::new();
    reader
        .read_to_end(&mut buf)
        .map_err(|e| format!("下载失败：{}（{}）", url, e))?;
    if buf.len() as u64 > max_bytes {
        return Err(format!("下载内容超过大小上限（{} 字节）：{}", max_bytes, url));
    }
    Ok(buf)
}

fn json_version(v: &serde_json::Value) -> Option<String> {
    match v {
        serde_json::Value::String(s) => Some(s.trim().to_string()),
        serde_json::Value::Number(n) => Some(n.to_string()),
        _ => None,
    }
}

fn parse_asset(root: &serde_json::Value, key: &str) -> Option<RemoteAsset> {
    let obj = root.get(key)?;
    if obj.is_null() {
        return None;
    }
    let version = json_version(obj.get("version")?)?;
    let asset = obj.get("asset")?.as_str()?.to_string();
    let sha256 = obj
        .get("sha256")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_ascii_lowercase();
    let size = obj.get("size").and_then(|v| v.as_u64()).unwrap_or(0);
    Some(RemoteAsset {
        version,
        asset,
        sha256,
        size,
    })
}

pub fn parse_manifest(text: &str) -> Result<UpdateManifest, String> {
    let root: serde_json::Value =
        serde_json::from_str(text).map_err(|e| format!("更新清单 JSON 解析失败：{}", e))?;
    let schema = root.get("schema").and_then(|v| v.as_u64()).unwrap_or(1) as u32;
    if schema != 1 {
        return Err(format!("不支持的更新清单版本：{}", schema));
    }
    let notes = root
        .get("notes")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let installer = parse_asset(&root, "installer");
    let mod_asset = parse_asset(&root, "mod");
    if installer.is_none() && mod_asset.is_none() {
        return Err("更新清单里既没有 installer 也没有 mod".to_string());
    }
    Ok(UpdateManifest {
        schema,
        notes,
        installer,
        mod_asset,
    })
}

/// 拉取 `manifest.json`（从 GitHub Release 或 `AGENT17_UPDATE_BASE_URL`）。
pub fn fetch_manifest() -> Result<UpdateManifest, String> {
    let url = format!("{}/{}", base_url(), MANIFEST_ASSET);
    let bytes = http_get(&url, MAX_MANIFEST_BYTES)?;
    let text = String::from_utf8(bytes).map_err(|_| "更新清单不是有效的 UTF-8".to_string())?;
    parse_manifest(&text)
}

/// 检查更新：与本机安装器版本及 `current_mod_version` 比较，仅返回更高的版本。
pub fn check_for_updates(current_mod_version: &str) -> Result<UpdateCheck, String> {
    let manifest = fetch_manifest()?;
    let installer_update = match &manifest.installer {
        Some(a) if compare_versions(&a.version, INSTALLER_VERSION) == Ordering::Greater => {
            Some(a.clone())
        }
        _ => None,
    };
    let mod_update = match &manifest.mod_asset {
        Some(a) if compare_versions(&a.version, current_mod_version) == Ordering::Greater => {
            Some(a.clone())
        }
        _ => None,
    };
    Ok(UpdateCheck {
        manifest,
        installer_update,
        mod_update,
    })
}

/// 下载并校验一个远端资产（大小 + SHA-256）。
pub fn download_asset(asset: &RemoteAsset, max_bytes: u64) -> Result<Vec<u8>, String> {
    if asset.sha256.len() != 64 || !asset.sha256.chars().all(|c| c.is_ascii_hexdigit()) {
        return Err(format!("更新清单缺少有效的 SHA-256：{}", asset.asset));
    }
    let url = format!("{}/{}", base_url(), asset.asset.trim_start_matches('/'));
    let bytes = http_get(&url, max_bytes)?;
    if asset.size > 0 && bytes.len() as u64 != asset.size {
        return Err(format!(
            "下载大小不一致：期望 {} 字节，实际 {} 字节（{}）",
            asset.size,
            bytes.len(),
            asset.asset
        ));
    }
    let got = sha256_hex(&bytes);
    if got != asset.sha256 {
        return Err(format!(
            "SHA-256 校验失败：{}（期望 {}，实际 {}）",
            asset.asset, asset.sha256, got
        ));
    }
    Ok(bytes)
}

/// 解压 MOD 压缩包（条目路径为 `game/...`）并校验路径 / 必需文件。
pub fn extract_zip_payload(bytes: &[u8]) -> Result<Vec<OwnedFile>, String> {
    let reader = std::io::Cursor::new(bytes);
    let mut archive = zip::ZipArchive::new(reader).map_err(|e| format!("MOD 压缩包无法打开：{}", e))?;
    if archive.len() > 400 {
        return Err(format!("MOD 压缩包条目过多：{}", archive.len()));
    }
    let mut files: Vec<OwnedFile> = Vec::new();
    let mut total: u64 = 0;
    for i in 0..archive.len() {
        let mut entry = archive
            .by_index(i)
            .map_err(|e| format!("读取压缩包条目失败：{}", e))?;
        if entry.is_dir() {
            continue;
        }
        let raw_name = entry.name().replace('\\', "/");
        let name = raw_name.trim_start_matches("./").to_string();
        if name.starts_with("__MACOSX/") || name.ends_with(".DS_Store") {
            continue;
        }
        let mut data = Vec::new();
        entry
            .read_to_end(&mut data)
            .map_err(|e| format!("解压 {} 失败：{}", name, e))?;
        total += data.len() as u64;
        if total > MAX_MOD_ZIP_BYTES {
            return Err("MOD 压缩包解压后体积超过上限".to_string());
        }
        files.push(OwnedFile { path: name, data });
    }
    files.sort_by(|a, b| a.path.cmp(&b.path));
    validate_payload(&files)?;
    Ok(files)
}

/// 从 GitHub 更新 MOD：下载 → 校验 → 解压 → 安装到游戏目录（走原有备份 / 清单逻辑）。
pub fn update_mod(game_dir: &Path, asset: &RemoteAsset) -> Result<ModUpdateResult, String> {
    if compare_versions(&asset.version, crate::MOD_VERSION) == Ordering::Less {
        // 允许安装比内嵌版本旧或相同的远端包（用户手动指定时），只做提示性说明
    }
    let bytes = download_asset(asset, MAX_MOD_ZIP_BYTES)?;
    let files = extract_zip_payload(&bytes)?;
    if files.len() > 400 {
        return Err("MOD 负载文件数异常".to_string());
    }
    let report = install_payload(game_dir, &files, &asset.version)?;
    Ok(ModUpdateResult {
        report,
        files,
        version: asset.version.clone(),
    })
}

pub fn current_exe_path() -> Result<PathBuf, String> {
    std::env::current_exe().map_err(|e| format!("无法获取当前程序路径：{}", e))
}

fn sibling_with_suffix(exe: &Path, suffix: &str) -> PathBuf {
    let name = exe
        .file_name()
        .map(|n| n.to_string_lossy().to_string())
        .unwrap_or_else(|| "agent17-mod-installer.exe".to_string());
    exe.with_file_name(format!("{}{}", name, suffix))
}

/// 启动时清理上次自更新留下的 `.old` 文件（失败忽略）。
pub fn cleanup_old_installer() {
    if let Ok(exe) = std::env::current_exe() {
        let old = sibling_with_suffix(&exe, ".old");
        let _ = fs::remove_file(old);
    }
}

/// 下载新版安装器到同目录的 `.new` 文件（同卷，方便后续替换），返回暂存路径。
pub fn stage_installer_update(asset: &RemoteAsset) -> Result<PathBuf, String> {
    let bytes = download_asset(asset, MAX_INSTALLER_BYTES)?;
    if bytes.len() < MIN_INSTALLER_BYTES || bytes.get(0..2) != Some(b"MZ".as_slice()) {
        return Err("下载的安装器不是有效的 Windows 可执行文件".to_string());
    }
    let exe = current_exe_path()?;
    let staged = sibling_with_suffix(&exe, ".new");
    fs::write(&staged, &bytes).map_err(|e| format!("写入新安装器失败：{}（{}）", staged.display(), e))?;
    Ok(staged)
}

/// 用暂存文件替换当前安装器并启动新版本（调用方随后应退出当前进程）。
///
/// 优先直接重命名正在运行的 exe（Windows 允许重命名运行中的 exe）再复制新文件；
/// 失败时退回 cmd 脚本：等当前进程退出后替换并启动。
pub fn apply_staged_update(staged: &Path) -> Result<(), String> {
    let exe = current_exe_path()?;
    let old = sibling_with_suffix(&exe, ".old");
    let _ = fs::remove_file(&old);
    match fs::rename(&exe, &old) {
        Ok(()) => {
            if let Err(e) = fs::copy(staged, &exe) {
                let _ = fs::rename(&old, &exe);
                return Err(format!("替换安装器失败：{}", e));
            }
            let _ = fs::remove_file(staged);
            std::process::Command::new(&exe)
                .spawn()
                .map_err(|e| format!("启动新安装器失败：{}", e))?;
            Ok(())
        }
        Err(_) => {
            let helper = std::env::temp_dir().join(format!("agent17_selfupdate_{}.cmd", std::process::id()));
            let script = format!(
                "@echo off\r\nping -n 4 127.0.0.1 >nul\r\nmove /y \"{}\" \"{}\" >nul\r\nstart \"\" \"{}\"\r\ndel \"%~f0\" >nul 2>nul\r\n",
                staged.display(),
                exe.display(),
                exe.display()
            );
            fs::write(&helper, script).map_err(|e| format!("写入更新脚本失败：{}", e))?;
            use std::os::windows::process::CommandExt;
            std::process::Command::new("cmd")
                .arg("/C")
                .arg(&helper)
                .creation_flags(0x0800_0000)
                .spawn()
                .map_err(|e| format!("启动更新脚本失败：{}", e))?;
            Ok(())
        }
    }
}

/// 下载 + 校验 + 暂存 + 替换并启动新安装器（GUI 后台线程 / CLI 使用）。
pub fn installer_self_update(asset: &RemoteAsset) -> Result<(), String> {
    let staged = stage_installer_update(asset)?;
    apply_staged_update(&staged)
}

/// 仅下载新版安装器到指定路径（CLI 测试 / 手动更新用）。
pub fn download_installer_to(asset: &RemoteAsset, out: &Path) -> Result<(), String> {
    let bytes = download_asset(asset, MAX_INSTALLER_BYTES)?;
    if bytes.len() < MIN_INSTALLER_BYTES || bytes.get(0..2) != Some(b"MZ".as_slice()) {
        return Err("下载的安装器不是有效的 Windows 可执行文件".to_string());
    }
    if let Some(parent) = out.parent() {
        let _ = fs::create_dir_all(parent);
    }
    fs::write(out, &bytes).map_err(|e| format!("写入 {} 失败：{}", out.display(), e))?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn version_ordering() {
        assert_eq!(compare_versions("1.2.0", "1.10.0"), Ordering::Less);
        assert_eq!(compare_versions("v7.0", "7.0.0"), Ordering::Equal);
        assert_eq!(compare_versions("8.0", "7.9"), Ordering::Greater);
        assert_eq!(compare_versions("1.1.0", "1.1.0"), Ordering::Equal);
        assert_eq!(compare_versions("2", "1.9.9"), Ordering::Greater);
    }

    #[test]
    fn sha256_known_value() {
        assert_eq!(
            sha256_hex(b"abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
    }

    #[test]
    fn manifest_parse_and_compare() {
        let text = r#"{
            "schema": 1, "notes": "test notes",
            "installer": {"version": "9.9.9", "asset": "agent17-mod-installer.exe", "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "size": 100001},
            "mod": {"version": "8.0", "asset": "mod-payload.zip", "sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb", "size": 200}
        }"#;
        let m = parse_manifest(text).expect("manifest parse");
        assert_eq!(m.schema, 1);
        assert_eq!(m.notes, "test notes");
        let ins = m.installer.as_ref().unwrap();
        assert_eq!(ins.version, "9.9.9");
        assert_eq!(ins.size, 100001);
        let md = m.mod_asset.as_ref().unwrap();
        assert_eq!(md.version, "8.0");
        assert!(compare_versions(&md.version, crate::MOD_VERSION) == Ordering::Greater);
        assert!(compare_versions(&ins.version, INSTALLER_VERSION) == Ordering::Greater);
        assert!(parse_manifest("not json").is_err());
        assert!(parse_manifest(r#"{"schema": 2, "installer": null, "mod": null}"#).is_err());
    }

    fn make_zip(entries: &[(&str, &[u8])]) -> Vec<u8> {
        use std::io::Write;
        let mut cursor = std::io::Cursor::new(Vec::new());
        {
            let mut w = zip::ZipWriter::new(&mut cursor);
            let opts = zip::write::SimpleFileOptions::default()
                .compression_method(zip::CompressionMethod::Deflated);
            for (name, data) in entries {
                w.start_file(*name, opts).unwrap();
                w.write_all(data).unwrap();
            }
            w.finish().unwrap();
        }
        cursor.into_inner()
    }

    #[test]
    fn zip_payload_rules() {
        let ok = make_zip(&[
            ("game/script/ActorScript/cheat_menu.rpy", b"menu"),
            ("game/script/Menu/homemenu.rpy", b"home"),
            ("game/script/ActorScript/cheat_assets/card.png", b"png"),
        ]);
        let files = extract_zip_payload(&ok).expect("valid zip");
        assert_eq!(files.len(), 3);
        assert!(files.iter().any(|f| f.path.ends_with("cheat_menu.rpy")));

        let bad = make_zip(&[("game/script/../../evil.txt", b"x")]);
        assert!(extract_zip_payload(&bad).is_err());

        let unknown = make_zip(&[
            ("game/script/ActorScript/cheat_menu.rpy", b"menu"),
            ("game/script/Setting/options.rpy", b"evil"),
        ]);
        assert!(extract_zip_payload(&unknown).is_err());

        let missing = make_zip(&[("game/script/Menu/homemenu.rpy", b"home")]);
        assert!(extract_zip_payload(&missing).is_err());
    }
}
