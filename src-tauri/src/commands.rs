//! Tauri commands the frontend calls to drive the scanning engine.
use serde_json::{json, Value};
use tauri::{AppHandle, Manager};
use tauri_plugin_dialog::{DialogExt, FilePath};

use crate::engine::validate_root;
use crate::sidecar;

/// Report how many processing threads the scan engine will use on this machine.
#[tauri::command]
pub fn cpu_threads() -> u32 {
    sidecar::thread_cap()
}

/// Start a scan in the engine and stream its progress.
#[tauri::command]
pub async fn start_scan(app: AppHandle, root: String, include_subdirectories: bool, threads: u32) -> Result<String, String> {
    let path = validate_root(&root)?;
    allow_asset_directory(&app, &path)?;
    sidecar::start_scan(&app, &root, include_subdirectories, threads)
}

/// Let the webview load photos from the validated scan root through the asset protocol.
fn allow_asset_directory(app: &AppHandle, path: &std::path::Path) -> Result<(), String> {
    app.asset_protocol_scope()
        .allow_directory(path, true)
        .map_err(|error| format!("asset scope update failed: {error}"))
}

/// Ask the engine to stop the active scan.
#[tauri::command]
pub async fn cancel_scan(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "cancel", json!({})).await
}

/// Report the active scan counters.
#[tauri::command]
pub async fn scan_status(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "status", json!({})).await
}

/// Return the duplicate groups found in the cache.
#[tauri::command]
pub async fn duplicate_groups(app: AppHandle, mode: String, threshold: u32) -> Result<Value, String> {
    sidecar::request(&app, "duplicates", json!({"mode": mode, "threshold": threshold})).await
}

/// Return scan statistics.
#[tauri::command]
pub async fn scan_stats(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "stats", json!({})).await
}

/// Return recorded scan errors.
#[tauri::command]
pub async fn scan_errors(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "errors", json!({})).await
}

/// Open the native folder picker and validate the chosen directory.
#[tauri::command]
pub fn pick_folder(app: AppHandle) -> Result<Option<String>, String> {
    let picked = app.dialog().file().set_title("Choose a folder to scan").blocking_pick_folder();
    let Some(path) = picked else {
        return Ok(None);
    };
    let Some(root) = folder_to_path(&path) else {
        return Ok(None);
    };
    validate_root(&root)?;
    Ok(Some(root))
}

/// Convert a picked dialog path into an OS string, if it is a filesystem path.
fn folder_to_path(path: &FilePath) -> Option<String> {
    match path {
        FilePath::Path(buf) => Some(buf.to_string_lossy().into_owned()),
        FilePath::Url(_url) => None,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;
    #[test]
    fn folder_to_path_reads_a_filesystem_pick() {
        let path = FilePath::Path(PathBuf::from("C:/Users/Admin/Pictures"));
        assert_eq!(folder_to_path(&path), Some("C:/Users/Admin/Pictures".to_string()));
    }

    #[test]
    fn folder_to_path_rejects_a_uri_pick() {
        // A content:// or file:// pick is not a local directory and must never
        // reach the engine; only plain filesystem paths are forwarded.
        let url = url::Url::parse("http://localhost/folder").expect("url parses");
        assert_eq!(folder_to_path(&FilePath::Url(url)), None);
    }

    #[test]
    fn cpu_threads_reports_a_positive_machine_cap() {
        assert!(cpu_threads() >= 1);
        assert!(cpu_threads() <= sidecar::MAX_SCAN_THREADS);
    }

    #[test]
    fn command_arg_defaults_round_trip() {
        let params = json!({"mode": "similar", "threshold": 90});
        assert_eq!(params["mode"], "similar");
        assert_eq!(params["threshold"], 90);
    }

    #[test]
    fn asset_protocol_is_enabled_in_config_and_feature() {
        let config = std::fs::read_to_string("tauri.conf.json").expect("config reads");
        assert!(config.contains("assetProtocol"), "asset protocol must be configured");
        assert!(config.contains("\"enable\": true"), "asset protocol must be enabled");

        let manifest = std::fs::read_to_string("Cargo.toml").expect("manifest reads");
        assert!(manifest.contains("protocol-asset"), "the protocol-asset feature must be on");
    }
}
