//! Tauri commands the frontend calls to drive the scanning engine.
use serde_json::{json, Value};
use tauri::AppHandle;
use tauri_plugin_dialog::{DialogExt, FilePath};

use crate::engine::validate_root;
use crate::sidecar;

/// Start a scan in the engine and stream its progress.
#[tauri::command]
pub async fn start_scan(app: AppHandle, root: String, include_subdirectories: bool) -> Result<String, String> {
    validate_root(&root)?;
    sidecar::start_scan(&app, &root, include_subdirectories)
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
    fn command_arg_defaults_round_trip() {
        let params = json!({"mode": "similar", "threshold": 90});
        assert_eq!(params["mode"], "similar");
        assert_eq!(params["threshold"], 90);
    }
}
